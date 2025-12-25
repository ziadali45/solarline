"""Quality books: calibration currency, lab verdicts, structures."""

from __future__ import annotations

from solarline import store, validation
from solarline.reports_common import Book


def calibration_book(store: store.Store, as_of: str) -> Book:
    """Tools by category with calibration lapsed while available."""
    rows = store.query(
        """
        SELECT category, COUNT(*) AS tools,
               SUM(CASE WHEN state = 'available' THEN 1 ELSE 0 END) AS available,
               SUM(CASE WHEN state = 'checked_out' THEN 1 ELSE 0 END) AS checked_out
        FROM tool_asset WHERE state != 'retired'
        GROUP BY category ORDER BY category
        """
    )
    lapsed = store.query(
        "SELECT id, name, serial, category, state, calibration_due_on "
        "FROM tool_asset WHERE state IN ('available', 'checked_out') "
        "AND calibration_due_on < ? ORDER BY calibration_due_on",
        (validation.parse_date("as_of", as_of),),
    )
    certificates = store.aggregate(
        "SELECT COUNT(*) AS certificates, "
        "SUM(CASE WHEN state = 'issued' THEN 1 ELSE 0 END) AS issued, "
        "SUM(CASE WHEN result = 'fail' THEN 1 ELSE 0 END) AS failed "
        "FROM calibration_certificate"
    )
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "by_category": rows,
        "calibration_lapsed": lapsed,
        "certificates": validation.int_or_zero(certificates, "certificates"),
        "certificates_issued": validation.int_or_zero(certificates, "issued"),
        "certificates_failed": validation.int_or_zero(certificates, "failed"),
    }


def quality_book(store: store.Store, as_of: str) -> Book:
    """Lab verdicts and structural assessments by outcome."""
    lab = store.query(
        """
        SELECT test_kind, COUNT(*) AS tests,
               SUM(CASE WHEN verdict = 'pass' THEN 1 ELSE 0 END) AS passed,
               SUM(CASE WHEN verdict = 'fail' THEN 1 ELSE 0 END) AS failed
        FROM lab_test WHERE state = 'reported'
        GROUP BY test_kind ORDER BY test_kind
        """
    )
    structures = store.query(
        """
        SELECT structure_kind, COUNT(*) AS assessments,
               SUM(CASE WHEN state = 'issued' THEN 1 ELSE 0 END) AS issued,
               MIN(reserve_bp) AS thinnest_reserve_bp
        FROM structural_assessment
        GROUP BY structure_kind ORDER BY structure_kind
        """
    )
    pending = store.query(
        "SELECT id, site_id, sample_ref, test_kind, state FROM lab_test "
        "WHERE state IN ('requested', 'received') ORDER BY tested_on"
    )
    totals = store.aggregate(
        "SELECT COUNT(*) AS reported, "
        "SUM(CASE WHEN verdict = 'pass' THEN 1 ELSE 0 END) AS passed "
        "FROM lab_test WHERE state = 'reported'"
    )
    reported = validation.int_or_zero(totals, "reported")
    passed = validation.int_or_zero(totals, "passed")
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "lab_by_kind": lab,
        "structures": structures,
        "pending_lab_tests": pending,
        "lab_pass_bp": validation.ratio_bp("passed", passed, "reported", reported),
    }
