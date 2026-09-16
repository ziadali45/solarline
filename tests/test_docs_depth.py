"""Documentation depth: guide and reference cover the surface."""

import pathlib
import re

from solarline import cli_services, reports

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_guide_sections_numbered_in_order() -> None:
    guide = (ROOT / "docs" / "guide.md").read_text()
    numbers = [int(n) for n in re.findall(r"^## (\d+)\. ", guide, re.M)]
    assert numbers == list(range(1, len(numbers) + 1))
    assert len(numbers) >= 49


def test_every_report_named_in_docs() -> None:
    docs = (ROOT / "docs" / "guide.md").read_text() + (
        ROOT / "docs" / "command-reference.md"
    ).read_text()
    for name in reports.REPORTS:
        assert name in docs, name


def test_every_service_command_documented() -> None:
    reference = (ROOT / "docs" / "command-reference.md").read_text()
    for command in cli_services.SERVICE_CALLS:
        assert command in reference, command


def test_changelog_has_current_release() -> None:
    changelog = (ROOT / "CHANGELOG.md").read_text()
    assert "## 1.0.3" in changelog
