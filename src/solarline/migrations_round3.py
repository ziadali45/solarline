"""Literal migration DDL, round-three era: returns onward.

New tables carry real foreign-key references: the store already
enables ``PRAGMA foreign_keys``, and round-three tables state their
parents in DDL so the database itself refuses orphan rows.  Earlier
eras keep engine-enforced references plus drift checks; rebuilding
forty-seven shipped tables to add REFERENCES would risk live data
for a guarantee the engine already proves on every write.
"""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_table

MIGRATIONS_ROUND3: list[Migration] = [
    (
        19,
        (
            entity_table(
                "rma_shipment",
                "rma_id TEXT NOT NULL REFERENCES rma(id),\n        "
                "direction TEXT NOT NULL,\n        "
                "carrier TEXT NOT NULL,\n        "
                "tracking_reference TEXT NOT NULL,\n        "
                "shipped_on TEXT NOT NULL,\n        "
                "expected_on TEXT NOT NULL,\n        "
                "freight_cents INTEGER NOT NULL,\n        "
                "units INTEGER NOT NULL,",
            ),
            entity_table(
                "claim_assessment",
                "warranty_id TEXT NOT NULL REFERENCES warranty(id),\n        "
                "rma_id TEXT REFERENCES rma(id),\n        "
                "assessor_id TEXT NOT NULL REFERENCES staff(id),\n        "
                "assessed_on TEXT NOT NULL,\n        "
                "decision TEXT NOT NULL,\n        "
                "assessed_value_cents INTEGER NOT NULL,\n        "
                "deductible_cents INTEGER NOT NULL,\n        "
                "rationale TEXT NOT NULL,",
            ),
        ),
    ),
]
