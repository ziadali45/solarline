"""Document, task and safety-permit records."""

from solarline.engine import Engine
from tests.conftest import create, make_project


def test_document_and_task_flow(seeded_engine: Engine) -> None:
    engine = seeded_engine
    create(
        engine,
        "document",
        "doc1",
        site_id="site1",
        kind="certificate",
        title="Commissioning certificate",
        storage_ref="files/cert.pdf",
    )
    assert engine.transition("document", "doc1", "archived", "boss")["state"] == "archived"
    create(
        engine,
        "task",
        "t1",
        title="Chase grid offer",
        site_id="site1",
        assignee_id="boss",
        due_on="2027-01-15",
        priority="high",
    )
    engine.transition("task", "t1", "doing", "boss")
    assert engine.transition("task", "t1", "done", "boss")["state"] == "done"


def test_safety_permit_boolean(seeded_engine: Engine) -> None:
    engine = seeded_engine
    make_project(engine)
    row = create(
        engine,
        "safety_permit",
        "sp1",
        project_id="pr1",
        kind="working_at_height",
        issued_by_id="boss",
        valid_from="2027-02-01",
        valid_until="2027-02-12",
        risk_assessment_done="true",
    )
    assert row["risk_assessment_done"] == 1
    assert engine.transition("safety_permit", "sp1", "active", "boss")["state"] == "active"
