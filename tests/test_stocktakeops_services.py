"""Stocktake operations workflow gates assert outcomes."""

from solarline import services_stocktakeops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_cycle_count_record = _conftest.make_cycle_count_record
make_variance_review_record = _conftest.make_variance_review_record
make_obsolescence_check_record = _conftest.make_obsolescence_check_record
make_bin_location_audit = _conftest.make_bin_location_audit
make_stock_adjustment_record = _conftest.make_stock_adjustment_record


def test_complete_cycle_count_record_gate(seeded_engine: Engine) -> None:
    make_cycle_count_record(seeded_engine, "r10stocktakeops1bad", lines_counted="140")
    with assert_refusal("cycle_count_short"):
        services_stocktakeops.complete_cycle_count_record(
            seeded_engine, "r10stocktakeops1bad", "boss"
        )
    make_cycle_count_record(seeded_engine, "r10stocktakeops1", counted_on="2028-01-09")
    done = services_stocktakeops.complete_cycle_count_record(
        seeded_engine, "r10stocktakeops1", "boss"
    )
    assert done["state"] == "completed"


def test_accept_variance_review_record_gate(seeded_engine: Engine) -> None:
    make_variance_review_record(seeded_engine, "r10stocktakeops2bad", variance_units="37")
    with assert_refusal("variance_over_limit"):
        services_stocktakeops.accept_variance_review_record(
            seeded_engine, "r10stocktakeops2bad", "boss"
        )
    make_variance_review_record(seeded_engine, "r10stocktakeops2", reviewed_on="2028-01-11")
    done = services_stocktakeops.accept_variance_review_record(
        seeded_engine, "r10stocktakeops2", "boss"
    )
    assert done["state"] == "accepted"


def test_verify_obsolescence_check_record_gate(seeded_engine: Engine) -> None:
    make_obsolescence_check_record(seeded_engine, "r10stocktakeops3bad", lines_obsolete="280")
    with assert_refusal("obsolete_lines_over"):
        services_stocktakeops.verify_obsolescence_check_record(
            seeded_engine, "r10stocktakeops3bad", "boss"
        )
    make_obsolescence_check_record(seeded_engine, "r10stocktakeops3", checked_on="2028-01-13")
    done = services_stocktakeops.verify_obsolescence_check_record(
        seeded_engine, "r10stocktakeops3", "boss"
    )
    assert done["state"] == "verified"


def test_review_bin_location_audit_gate(seeded_engine: Engine) -> None:
    make_bin_location_audit(seeded_engine, "r10stocktakeops4bad", bins_wrong="240")
    with assert_refusal("wrong_bins_over"):
        services_stocktakeops.review_bin_location_audit(
            seeded_engine, "r10stocktakeops4bad", "boss"
        )
    make_bin_location_audit(seeded_engine, "r10stocktakeops4", audited_on="2028-01-15")
    done = services_stocktakeops.review_bin_location_audit(
        seeded_engine, "r10stocktakeops4", "boss"
    )
    assert done["state"] == "reviewed"


def test_complete_stock_adjustment_record_gate(seeded_engine: Engine) -> None:
    make_stock_adjustment_record(seeded_engine, "r10stocktakeops5bad", adjustments_done="9")
    with assert_refusal("stock_adjustment_short"):
        services_stocktakeops.complete_stock_adjustment_record(
            seeded_engine, "r10stocktakeops5bad", "boss"
        )
    make_stock_adjustment_record(seeded_engine, "r10stocktakeops5", due_on="2028-01-27")
    done = services_stocktakeops.complete_stock_adjustment_record(
        seeded_engine, "r10stocktakeops5", "boss"
    )
    assert done["state"] == "completed"
