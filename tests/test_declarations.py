"""Declaration helpers: field kinds, linear lifecycles, seats."""

from solarline import declarations as d


def test_field_helpers() -> None:
    assert d.text("name").kind == "text"
    assert d.text("name", required=False).required is False
    assert d.integer("n", minimum=0).minimum == 0
    assert d.cents("amount").kind == "cents"
    assert d.bp("rate").kind == "bp"
    assert d.day("due_on").kind == "date"
    assert d.ref("site_id", "site").ref == "site"
    assert d.enum("kind", ("a", "b")).choices == ("a", "b")
    assert d.boolean("flag").kind == "bool"


def test_linear_lifecycle() -> None:
    entity = d.linear("thing", ("draft", "sent", "done"), (d.text("name"),))
    assert entity.initial_state == "draft"
    assert entity.states == ("draft", "sent", "done", "cancelled")
    assert entity.allowed_from("draft") == ("sent", "cancelled")
    assert entity.allowed_from("done") == ()
    assert entity.allowed_from("cancelled") == ()
    assert entity.allowed_from("bogus") == ()


def test_entity_columns_and_lookup() -> None:
    entity = d.linear("thing", ("draft",), (d.text("name"), d.cents("amount")))
    assert entity.columns() == (
        "id",
        "state",
        "name",
        "amount",
        "created_by",
        "created_at",
        "updated_at",
    )
    assert entity.field_named("amount") is not None
    assert entity.field_named("nope") is None
    assert entity.table == "thing"


def test_seated_presets() -> None:
    for seat, (write, manage) in d.SEATS.items():
        entity = d.seated(seat, "thing", (d.text("name"),), ("draft",))
        assert entity.create_permission == write
        assert entity.update_permission == write
        assert entity.manage_permission == manage


def test_seated_linear_combines() -> None:
    entity = d.seated_linear("finance", "thing", ("draft", "paid"), (d.text("name"),))
    assert entity.create_permission == "finance.write"
    assert entity.manage_permission == "finance.manage"
    assert entity.allowed_from("draft") == ("paid", "cancelled")


def test_site_chain_derives_record_shape() -> None:
    entity = d.site_chain(
        "engineering",
        "panel_inspection_record",
        ("int:panels_checked", "int:panels_failed", "day:checked_on", "text:inspector"),
        ("planned", "passed", "closed"),
    )
    assert [field.name for field in entity.fields] == [
        "site_id",
        "panels_checked",
        "panels_failed",
        "checked_on",
        "inspector",
    ]
    assert entity.fields[0].ref == "site"
    assert entity.readonly_fields == ("site_id", "panels_checked")
    assert entity.summary_fields == (
        "site_id",
        "panels_checked",
        "panels_failed",
        "checked_on",
    )
    assert entity.unique_fields == ("site_id", "checked_on")
    assert entity.allowed_from("planned") == ("passed",)
    assert entity.allowed_from("closed") == ()
    assert entity.create_permission == "engineering.write"
