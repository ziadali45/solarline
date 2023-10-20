"""Design and telemetry services: quote building and CSV import."""

from __future__ import annotations

from solarline import audit, permissions
from solarline.engine import Engine
from solarline.errors import DomainError, RefusalError, not_found
from solarline.finance_math import quote_total_cents
from solarline.store import Row
from solarline.validation import format_cents, parse_date, parse_int


def build_quote(
    engine: Engine,
    quote_id: str,
    customer_id: str,
    site_id: str,
    panel_model_id: str,
    panel_count: int,
    inverter_model_id: str,
    battery_model_id: str | None,
    labour_cents: int,
    discount_bp: int,
    tax_bp: int,
    valid_until: str,
    actor: str,
) -> Row:
    """Price a system from catalogue equipment into a draft quote.

    Lines are created from catalogue unit prices, capacity derives
    from panel count and watt-peak, and totals use the same discount
    then tax arithmetic printed on the proposal.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "commercial.manage")
    if panel_count < 1:
        raise RefusalError("bad_value", "panel_count must be positive")
    if labour_cents < 0:
        raise RefusalError("bad_value", "labour_cents must not be negative")
    with engine.store.transaction():
        panel = engine.store.fetch("panel_model", panel_model_id)
        if panel is None:
            raise not_found("panel_model", panel_model_id)
        inverter = engine.store.fetch("inverter_model", inverter_model_id)
        if inverter is None:
            raise not_found("inverter_model", inverter_model_id)
        battery = None
        if battery_model_id is not None:
            battery = engine.store.fetch("battery_model", battery_model_id)
            if battery is None:
                raise not_found("battery_model", battery_model_id)
        capacity_w = panel_count * int(panel["watt_peak"])
        lines: list[tuple[str, str, int, int]] = [
            (
                "panel",
                f"{panel['manufacturer']} {panel['model_code']}",
                panel_count,
                int(panel["unit_price_cents"]),
            ),
            (
                "inverter",
                f"{inverter['manufacturer']} {inverter['model_code']}",
                1,
                int(inverter["unit_price_cents"]),
            ),
        ]
        if battery is not None:
            lines.append(
                (
                    "battery",
                    f"{battery['manufacturer']} {battery['model_code']}",
                    1,
                    int(battery["unit_price_cents"]),
                )
            )
        lines.append(("labour", "Installation labour", 1, labour_cents))
        subtotal = sum(quantity * unit for _, _, quantity, unit in lines)
        total = quote_total_cents(subtotal, discount_bp, tax_bp)
        quote = engine.create(
            "quote",
            quote_id,
            {
                "customer_id": customer_id,
                "site_id": site_id,
                "capacity_w": str(capacity_w),
                "subtotal_cents": format_cents(subtotal),
                "discount_bp": str(discount_bp),
                "tax_bp": str(tax_bp),
                "total_cents": format_cents(total),
                "valid_until": valid_until,
                "finance": "cash",
            },
            actor,
        )
        for index, (kind, description, quantity, unit) in enumerate(lines):
            engine.create(
                "quote_line",
                f"{quote_id}-line{index + 1}",
                {
                    "quote_id": quote_id,
                    "kind": kind,
                    "description": description,
                    "quantity": str(quantity),
                    "unit_price_cents": format_cents(unit),
                    "line_total_cents": format_cents(quantity * unit),
                },
                actor,
            )
    return quote


def import_telemetry_csv(
    engine: Engine, site_id: str, import_id: str, text: str, actor: str
) -> dict[str, object]:
    """Import daily generation rows: ``date,energy_wh`` per line.

    Malformed rows are counted and reported, never silently skipped;
    accepted rows land as meter readings in one transaction.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "engineering.manage")
    rows: list[tuple[str, int]] = []
    failures: list[dict[str, object]] = []
    for index, line in enumerate(text.strip().splitlines()):
        if not line.strip() or line.startswith("date,"):
            continue
        parts = [part.strip() for part in line.split(",")]
        if len(parts) != 2:
            failures.append({"line": index + 1, "code": "bad_row"})
            continue
        day_text, energy_text = parts
        try:
            day = parse_date("reading_on", day_text)
            energy = parse_int("energy_wh", energy_text)
            if energy < 0:
                raise RefusalError("bad_value", "energy_wh negative")
        except DomainError as error:
            code = error.code
            failures.append({"line": index + 1, "code": code})
            continue
        rows.append((day, energy))
    if not rows:
        # No period can be stated honestly; refuse rather than
        # fabricate one. Failures stay visible in the message.
        raise RefusalError(
            "no_valid_rows",
            f"telemetry import has no valid rows ({len(failures)} failed)",
        )
    with engine.store.transaction():
        if engine.store.fetch("site", site_id) is None:
            raise not_found("site", site_id)
        first = rows[0][0]
        last = rows[-1][0]
        engine.create(
            "telemetry_import",
            import_id,
            {
                "site_id": site_id,
                "source": "meter_csv",
                "period_start": first,
                "period_end": last,
                "rows_received": str(len(rows) + len(failures)),
                "rows_accepted": str(len(rows)),
            },
            actor,
        )
        for day, energy in rows:
            engine.create(
                "meter_reading",
                f"{import_id}-{day}",
                {
                    "site_id": site_id,
                    "channel": "generation",
                    "reading_on": day,
                    "energy_wh": str(energy),
                    "quality": "measured",
                },
                actor,
            )
        engine.transition("telemetry_import", import_id, "validated", actor)
        engine.transition("telemetry_import", import_id, "applied", actor)
    return {
        "import_id": import_id,
        "accepted": len(rows),
        "failures": failures,
    }
