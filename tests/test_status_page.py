from pathlib import Path
import importlib.util
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "tests" / "fixtures" / "functionare_sistem_termoficare.html"  # saved 2026-12-06
PARSER = ROOT / "custom_components" / "cmteb_termoficare" / "parser.py"
spec = importlib.util.spec_from_file_location("cmteb_parser_page", PARSER)
parser = importlib.util.module_from_spec(spec)
assert spec.loader is not None
sys.modules[spec.name] = parser
spec.loader.exec_module(parser)


def test_status_page_finds_an_affected_address():
    data = parser.parse_status_page(PAGE.read_text(encoding="utf-8"))

    assert len(data["avarii"]) == 20
    result = parser.parse_cmteb_status(data, "Col Stefan Stoika", "17A")
    assert result.state == "affected"
    assert result.sector == "1"
    assert result.cause == "Lipsa parametri livrati de CTE GROZAVESTI"
    assert result.eta == "2026-12-06T23:30:00"


def test_status_page_address_not_listed_is_normal():
    data = parser.parse_status_page(PAGE.read_text(encoding="utf-8"))

    assert parser.parse_cmteb_status(data, "Strada Inexistenta", "99").state != "affected"


def test_status_page_without_table_raises():
    with pytest.raises(ValueError):
        parser.parse_status_page("<html><body>maintenance</body></html>")
