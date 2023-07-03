"""Document, task and safety-permit records."""

from solarline.engine import Engine
from tests.conftest import create, make_project


def test_document_and_task_flow(seeded_engine: Engine) -> None:
    create(
        seeded_engine,
        "document",
        "doc1",
        site_id="site1",
        kind="certificate",
        title="Commissioning certificate",
        storage_ref="files/cert.pdf",
    )
    assert seeded_engine.transition("document", "doc1", "archived", "boss")["state"] == "archived"
    create(
        seeded_engine,
        "task",
        "t1",
        title="Chase grid offer",
        site_id="site1",
        assignee_id="boss",
        due_on="2027-01-15",
        priority="high",
    )
    seeded_engine.transition("task", "t1", "doing", "boss")
    assert seeded_engine.transition("task", "t1", "done", "boss")["state"] == "done"


def test_safety_permit_boolean(seeded_engine: Engine) -> None:
    make_project(seeded_engine)
    row = create(
        seeded_engine,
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
    assert seeded_engine.transition("safety_permit", "sp1", "active", "boss")["state"] == "active"
