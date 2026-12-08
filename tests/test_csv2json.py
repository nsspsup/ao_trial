import json
import os

import pytest

from csv2json import main

ROWS = [{"name": "Zoë", "city": "Łódź, PL"}, {"name": "Bob", "city": ""}]


@pytest.fixture
def people(tmp_path):
    path = tmp_path / "people.csv"
    path.write_text('name,city\nZoë,"Łódź, PL"\nBob,\n', encoding="utf-8")
    return path


def test_writes_json_to_stdout(people, capsys):
    assert main([str(people)]) == 0
    out = capsys.readouterr().out
    assert json.loads(out) == ROWS
    assert out.count("\n") == 1


def test_indent(people, capsys):
    assert main([str(people), "--indent", "2"]) == 0
    out = capsys.readouterr().out
    assert out == json.dumps(ROWS, indent=2, ensure_ascii=False) + "\n"


@pytest.mark.parametrize("value", ["-1", "abc"])
def test_invalid_indent(people, value):
    with pytest.raises(SystemExit) as exc:
        main([str(people), f"--indent={value}"])
    assert exc.value.code == 2


def test_output_file(people, tmp_path, capsys):
    target = tmp_path / "out.json"
    assert main([str(people), "--output", str(target)]) == 0
    assert json.loads(target.read_text(encoding="utf-8")) == ROWS
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize("content", ["", "name,city\n"])
def test_no_rows_gives_empty_array(tmp_path, capsys, content):
    path = tmp_path / "empty.csv"
    path.write_text(content)
    assert main([str(path)]) == 0
    assert capsys.readouterr().out == "[]\n"


def test_missing_file(tmp_path, capsys):
    target = tmp_path / "out.json"
    assert main([str(tmp_path / "nope.csv"), "--output", str(target)]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "nope.csv: No such file or directory" in captured.err
    assert not target.exists()


def test_bom_is_stripped(tmp_path, capsys):
    path = tmp_path / "bom.csv"
    path.write_text("a\n1\n", encoding="utf-8-sig")
    assert main([str(path)]) == 0
    assert json.loads(capsys.readouterr().out) == [{"a": "1"}]


def test_short_row_is_filled_with_null(tmp_path, capsys):
    path = tmp_path / "short.csv"
    path.write_text("a,b\n1\n")
    assert main([str(path)]) == 0
    assert json.loads(capsys.readouterr().out) == [{"a": "1", "b": None}]


def test_row_longer_than_header_is_an_error(tmp_path, capsys):
    path = tmp_path / "long.csv"
    path.write_text("a,b\n1,2,3\n")
    assert main([str(path)]) == 1
    assert "line 2: more fields than the header" in capsys.readouterr().err


def test_unterminated_quote_is_an_error(tmp_path, capsys):
    path = tmp_path / "quote.csv"
    path.write_text('id,name\n1,"Alice\n2,Bob\n')
    target = tmp_path / "out.json"
    assert main([str(path), "--output", str(target)]) == 1
    assert "quote.csv: unexpected end of data" in capsys.readouterr().err
    assert not target.exists()


@pytest.mark.parametrize("link", [None, os.symlink, os.link])
def test_output_must_not_be_the_input(people, tmp_path, capsys, link):
    before = people.read_bytes()
    if link:
        target = tmp_path / "link.json"
        link(people, target)
    else:
        target = f"{tmp_path}/./people.csv"
    assert main([str(people), "--output", str(target)]) == 1
    assert "output is the same file as the input" in capsys.readouterr().err
    assert people.read_bytes() == before


def test_existing_output_is_overwritten(people, tmp_path):
    target = tmp_path / "out.json"
    target.write_text("old")
    assert main([str(people), "--output", str(target)]) == 0
    assert json.loads(target.read_text(encoding="utf-8")) == ROWS
