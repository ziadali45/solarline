"""Communications operations workflow gates assert outcomes."""

from solarline import services_commsops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_fibre_loss_test = _conftest.make_fibre_loss_test
make_radio_survey_record = _conftest.make_radio_survey_record
make_network_latency_review = _conftest.make_network_latency_review
make_antenna_alignment_check = _conftest.make_antenna_alignment_check
make_comms_cabinet_service = _conftest.make_comms_cabinet_service


def test_pass_fibre_loss_test_gate(seeded_engine: Engine) -> None:
    make_fibre_loss_test(seeded_engine, "r10commsops1bad", loss_mdb="4700")
    with assert_refusal("fibre_loss_over"):
        services_commsops.pass_fibre_loss_test(seeded_engine, "r10commsops1bad", "boss")
    make_fibre_loss_test(seeded_engine, "r10commsops1", tested_on="2027-12-15")
    done = services_commsops.pass_fibre_loss_test(seeded_engine, "r10commsops1", "boss")
    assert done["state"] == "passed"


def test_review_radio_survey_record_gate(seeded_engine: Engine) -> None:
    make_radio_survey_record(seeded_engine, "r10commsops2bad", signal_loss_db="97")
    with assert_refusal("radio_signal_low"):
        services_commsops.review_radio_survey_record(seeded_engine, "r10commsops2bad", "boss")
    make_radio_survey_record(seeded_engine, "r10commsops2", surveyed_on="2027-12-17")
    done = services_commsops.review_radio_survey_record(seeded_engine, "r10commsops2", "boss")
    assert done["state"] == "reviewed"


def test_accept_network_latency_review_gate(seeded_engine: Engine) -> None:
    make_network_latency_review(seeded_engine, "r10commsops3bad", latency_ms="210")
    with assert_refusal("latency_over_limit"):
        services_commsops.accept_network_latency_review(seeded_engine, "r10commsops3bad", "boss")
    make_network_latency_review(seeded_engine, "r10commsops3", reviewed_on="2027-12-19")
    done = services_commsops.accept_network_latency_review(seeded_engine, "r10commsops3", "boss")
    assert done["state"] == "accepted"


def test_pass_antenna_alignment_check_gate(seeded_engine: Engine) -> None:
    make_antenna_alignment_check(seeded_engine, "r10commsops4bad", antennas_misaligned="22")
    with assert_refusal("misaligned_antennas_over"):
        services_commsops.pass_antenna_alignment_check(seeded_engine, "r10commsops4bad", "boss")
    make_antenna_alignment_check(seeded_engine, "r10commsops4", checked_on="2027-12-21")
    done = services_commsops.pass_antenna_alignment_check(seeded_engine, "r10commsops4", "boss")
    assert done["state"] == "passed"


def test_complete_comms_cabinet_service_gate(seeded_engine: Engine) -> None:
    make_comms_cabinet_service(seeded_engine, "r10commsops5bad", cabinets_serviced="3")
    with assert_refusal("cabinet_service_short"):
        services_commsops.complete_comms_cabinet_service(seeded_engine, "r10commsops5bad", "boss")
    make_comms_cabinet_service(seeded_engine, "r10commsops5", due_on="2028-01-05")
    done = services_commsops.complete_comms_cabinet_service(seeded_engine, "r10commsops5", "boss")
    assert done["state"] == "completed"
