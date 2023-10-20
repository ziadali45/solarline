"""Metrics gauges: JSON shape, Prometheus text and seat gating."""

from solarline import observability
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import RunCli, as_json, bootstrap_cli, create, make_quote


def test_metrics_counts_seeded_records(seeded_engine: Engine, store: Store) -> None:
    make_quote(seeded_engine)
    values = observability.metrics(store, seeded_engine.catalog)
    assert values["records_by_entity"]["customer"] == 1
    assert values["records_by_entity"]["quote"] == 1
    assert values["records_total"] >= 4
    assert values["open_fault_tickets"] == 0
    assert values["schema_version"] == values["latest_schema_version"]


def test_metrics_open_faults_and_unpaid(seeded_engine: Engine, store: Store) -> None:
    create(
        seeded_engine,
        "fault_ticket",
        "ft1",
        site_id="site1",
        category="inverter",
        severity="major",
        summary="Inverter offline",
        reported_on="2027-02-01",
        due_on="2027-02-03",
        lost_yield_wh="42000",
    )
    create(
        seeded_engine,
        "invoice",
        "inv1",
        customer_id="acme",
        number="INV-1",
        issued_on="2027-02-01",
        due_on="2027-02-15",
        subtotal_cents="1000.00",
        tax_bp="2000",
        total_cents="1200.00",
    )
    seeded_engine.transition("invoice", "inv1", "issued", "boss")
    values = observability.metrics(store, seeded_engine.catalog)
    assert values["open_fault_tickets"] == 1
    assert values["unpaid_invoices"] == 1
    assert values["unpaid_invoice_cents"] == 120000


def test_render_prometheus_exposition(seeded_engine: Engine, store: Store) -> None:
    text = observability.render_prometheus(observability.metrics(store, seeded_engine.catalog))
    assert "# TYPE solarline_records_total gauge" in text
    assert 'solarline_records{entity="customer"} 1' in text
    assert text.endswith("\n")


def test_metrics_cli_text_and_json(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    code, out, _ = run_cli("metrics")
    assert code == 0
    assert "solarline_records_total" in out
    code, out, _ = run_cli("--json", "metrics")
    assert code == 0
    payload = as_json(out)
    assert isinstance(payload, dict)
    assert payload["records_by_entity"]["staff"] == 1


def test_metrics_viewer_read_allowed_ghost_refused(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    code, _, err = run_cli("metrics", actor="ghost")
    assert code == 1
    assert "permission_denied" in err
