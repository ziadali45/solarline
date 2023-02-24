"""Document, task and safety-permit records."""

from solarline.engine import Engine
from tests.conftest import make_project, seed_site


def test_document_and_task_flow(engine: Engine) -> None:
    seed_site(engine)
    engine.create(
        "document",
        "doc1",
        {
            "site_id": "site1",
            "kind": "certificate",
            "title": "Commissioning certificate",
            "storage_ref": "files/cert.pdf",
        },
        "boss",
    )
    assert engine.transition("document", "doc1", "archived", "boss")["state"] == "archived"
    engine.create(
        "task",
        "t1",
        {
            "title": "Chase grid offer",
            "site_id": "site1",
            "assignee_id": "boss",
            "due_on": "2027-01-15",
            "priority": "high",
        },
        "boss",
    )
    engine.transition("task", "t1", "doing", "boss")
    assert engine.transition("task", "t1", "done", "boss")["state"] == "done"


def test_safety_permit_boolean(engine: Engine) -> None:
    seed_site(engine)
    make_project(engine)
    row = engine.create(
        "safety_permit",
        "sp1",
        {
            "project_id": "pr1",
            "kind": "working_at_height",
            "issued_by_id": "boss",
            "valid_from": "2027-02-01",
            "valid_until": "2027-02-12",
            "risk_assessment_done": "true",
        },
        "boss",
    )
    assert row["risk_assessment_done"] == 1
    assert engine.transition("safety_permit", "sp1", "active", "boss")["state"] == "active"
