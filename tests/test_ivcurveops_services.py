"""IV curve operations workflow gates assert outcomes."""

from solarline import services_ivcurveops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_iv_curve_trace = _conftest.make_iv_curve_trace
make_string_current_comparison = _conftest.make_string_current_comparison
make_tracer_calibration_record = _conftest.make_tracer_calibration_record
make_bypass_diode_test = _conftest.make_bypass_diode_test
make_module_flash_test_batch = _conftest.make_module_flash_test_batch


def test_pass_iv_curve_trace_gate(seeded_engine: Engine) -> None:
    make_iv_curve_trace(seeded_engine, "r10ivcurveops1bad", strings_failed="130")
    with assert_refusal("iv_failures_over"):
        services_ivcurveops.pass_iv_curve_trace(seeded_engine, "r10ivcurveops1bad", "boss")
    make_iv_curve_trace(seeded_engine, "r10ivcurveops1", traced_on="2027-12-23")
    done = services_ivcurveops.pass_iv_curve_trace(seeded_engine, "r10ivcurveops1", "boss")
    assert done["state"] == "passed"


def test_review_string_current_comparison_gate(seeded_engine: Engine) -> None:
    make_string_current_comparison(seeded_engine, "r10ivcurveops2bad", deviation_bp="940")
    with assert_refusal("string_deviation_over"):
        services_ivcurveops.review_string_current_comparison(
            seeded_engine, "r10ivcurveops2bad", "boss"
        )
    make_string_current_comparison(seeded_engine, "r10ivcurveops2", compared_on="2027-12-25")
    done = services_ivcurveops.review_string_current_comparison(
        seeded_engine, "r10ivcurveops2", "boss"
    )
    assert done["state"] == "reviewed"


def test_pass_tracer_calibration_record_gate(seeded_engine: Engine) -> None:
    make_tracer_calibration_record(seeded_engine, "r10ivcurveops3bad", error_bp="380")
    with assert_refusal("tracer_error_over"):
        services_ivcurveops.pass_tracer_calibration_record(
            seeded_engine, "r10ivcurveops3bad", "boss"
        )
    make_tracer_calibration_record(seeded_engine, "r10ivcurveops3", calibrated_on="2027-12-27")
    done = services_ivcurveops.pass_tracer_calibration_record(
        seeded_engine, "r10ivcurveops3", "boss"
    )
    assert done["state"] == "passed"


def test_pass_bypass_diode_test_gate(seeded_engine: Engine) -> None:
    make_bypass_diode_test(seeded_engine, "r10ivcurveops4bad", diodes_failed="190")
    with assert_refusal("diode_failures_over"):
        services_ivcurveops.pass_bypass_diode_test(seeded_engine, "r10ivcurveops4bad", "boss")
    make_bypass_diode_test(seeded_engine, "r10ivcurveops4", tested_on="2027-12-29")
    done = services_ivcurveops.pass_bypass_diode_test(seeded_engine, "r10ivcurveops4", "boss")
    assert done["state"] == "passed"


def test_complete_module_flash_test_batch_gate(seeded_engine: Engine) -> None:
    make_module_flash_test_batch(seeded_engine, "r10ivcurveops5bad", modules_below="85")
    with assert_refusal("flash_below_over"):
        services_ivcurveops.complete_module_flash_test_batch(
            seeded_engine, "r10ivcurveops5bad", "boss"
        )
    make_module_flash_test_batch(seeded_engine, "r10ivcurveops5", due_on="2028-01-08")
    done = services_ivcurveops.complete_module_flash_test_batch(
        seeded_engine, "r10ivcurveops5", "boss"
    )
    assert done["state"] == "completed"
