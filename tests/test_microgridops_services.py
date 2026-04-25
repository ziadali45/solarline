"""Microgrid operations workflow gates assert outcomes."""

from solarline import services_microgridops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_islanding_test_record = _conftest.make_islanding_test_record
make_microgrid_dispatch_schedule = _conftest.make_microgrid_dispatch_schedule
make_community_load_metering = _conftest.make_community_load_metering
make_grid_resynchronisation_test = _conftest.make_grid_resynchronisation_test
make_diesel_displacement_account = _conftest.make_diesel_displacement_account


def test_pass_islanding_test_record_gate(seeded_engine: Engine) -> None:
    make_islanding_test_record(seeded_engine, "r9microgridops1bad", island_load_kw="520")
    with assert_refusal("island_load_over_capacity"):
        services_microgridops.pass_islanding_test_record(
            seeded_engine, "r9microgridops1bad", "boss"
        )
    make_islanding_test_record(seeded_engine, "r9microgridops1", tested_on="2027-11-03")
    done = services_microgridops.pass_islanding_test_record(
        seeded_engine, "r9microgridops1", "boss"
    )
    assert done["state"] == "passed"


def test_dispatch_microgrid_dispatch_schedule_gate(seeded_engine: Engine) -> None:
    make_microgrid_dispatch_schedule(seeded_engine, "r9microgridops2bad", genset_kw_scheduled="410")
    with assert_refusal("genset_dispatch_over_available"):
        services_microgridops.dispatch_microgrid_dispatch_schedule(
            seeded_engine, "r9microgridops2bad", "boss"
        )
    make_microgrid_dispatch_schedule(seeded_engine, "r9microgridops2", scheduled_on="2027-11-04")
    done = services_microgridops.dispatch_microgrid_dispatch_schedule(
        seeded_engine, "r9microgridops2", "boss"
    )
    assert done["state"] == "dispatched"


def test_reconcile_community_load_metering_gate(seeded_engine: Engine) -> None:
    make_community_load_metering(seeded_engine, "r9microgridops3bad", households_metered="890")
    with assert_refusal("households_unmetered"):
        services_microgridops.reconcile_community_load_metering(
            seeded_engine, "r9microgridops3bad", "boss"
        )
    make_community_load_metering(seeded_engine, "r9microgridops3", metered_on="2027-11-05")
    done = services_microgridops.reconcile_community_load_metering(
        seeded_engine, "r9microgridops3", "boss"
    )
    assert done["state"] == "reconciled"


def test_synchronise_grid_resynchronisation_test_gate(seeded_engine: Engine) -> None:
    make_grid_resynchronisation_test(seeded_engine, "r9microgridops4bad", resync_seconds="140")
    with assert_refusal("resync_too_slow"):
        services_microgridops.synchronise_grid_resynchronisation_test(
            seeded_engine, "r9microgridops4bad", "boss"
        )
    make_grid_resynchronisation_test(seeded_engine, "r9microgridops4", due_on="2027-11-23")
    done = services_microgridops.synchronise_grid_resynchronisation_test(
        seeded_engine, "r9microgridops4", "boss"
    )
    assert done["state"] == "synchronised"


def test_certify_diesel_displacement_account_gate(seeded_engine: Engine) -> None:
    make_diesel_displacement_account(
        seeded_engine, "r9microgridops5bad", diesel_litres_displaced="26500"
    )
    with assert_refusal("diesel_displaced_over_baseline"):
        services_microgridops.certify_diesel_displacement_account(
            seeded_engine, "r9microgridops5bad", "boss"
        )
    make_diesel_displacement_account(seeded_engine, "r9microgridops5", accounted_on="2027-11-06")
    done = services_microgridops.certify_diesel_displacement_account(
        seeded_engine, "r9microgridops5", "boss"
    )
    assert done["state"] == "certified"
