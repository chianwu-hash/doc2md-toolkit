from __future__ import annotations

from argparse import Namespace
from pathlib import Path

import pymupdf as fitz
import pytest

from doc2md_toolkit.cli import convert_one, main
from doc2md_toolkit.engines import markitdown_engine


def args() -> Namespace:
    return Namespace(engine="auto", vertical_text=False, format="md")


def test_existing_notes_are_preserved(tmp_path: Path) -> None:
    src = tmp_path / "教材.pdf"
    doc = fitz.open()
    doc.new_page().insert_text((72, 72), "New lesson")
    doc.save(src)
    notes = tmp_path / "教學筆記.txt"
    notes.write_bytes(b"original")
    assert main([str(src), "-o", str(notes)]) == 1
    with pytest.raises(FileExistsError):
        convert_one(src, notes, args())
    assert notes.read_bytes() == b"original"


def test_batch_conflict_stops_before_any_write(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    for name in ("A.pdf", "習作.docx", "習作.pdf"):
        (tmp_path / name).touch()
    out = tmp_path / "out"
    assert main([str(tmp_path), "-o", str(out)]) == 1
    assert "同一檔案" in capsys.readouterr().err
    assert not out.exists()


def test_new_directory_with_trailing_separator(tmp_path: Path) -> None:
    src = tmp_path / "教材.pdf"
    doc = fitz.open()
    doc.new_page().insert_text((72, 72), "Lesson")
    doc.save(src)
    out = tmp_path / "out"
    assert main([str(src), "-o", str(out) + "/"]) == 0
    assert "Lesson" in (out / "教材.md").read_text(encoding="utf-8")


def test_named_teaching_pdf_uses_pdf2txt(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    src = tmp_path / "國語教材.pdf"
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Lesson content")
    doc.save(src)

    dest = tmp_path / "out.md"
    convert_one(src, dest, args())

    assert "Lesson content" in dest.read_text(encoding="utf-8")
    assert "[完成] pdf2txt" in capsys.readouterr().out


def test_no_text_pdf_is_not_reported_as_success(tmp_path: Path) -> None:
    src = tmp_path / "blank.pdf"
    doc = fitz.open()
    doc.new_page()
    doc.save(src)

    dest = tmp_path / "out.md"
    with pytest.raises(RuntimeError, match="找不到可擷取文字"):
        convert_one(src, dest, args())
    assert not dest.exists()


def test_conversion_never_overwrites_source(tmp_path: Path) -> None:
    src = tmp_path / "same.pdf"
    src.write_bytes(b"unchanged")
    with pytest.raises(RuntimeError, match="覆蓋原始檔"):
        convert_one(src, src, args())
    assert src.read_bytes() == b"unchanged"


def test_partial_text_pdf_marks_missing_page(tmp_path: Path) -> None:
    src = tmp_path / "lesson.pdf"
    doc = fitz.open()
    doc.new_page().insert_text((72, 72), "Page one")
    doc.new_page()
    doc.save(src)

    dest = tmp_path / "out.md"
    convert_one(src, dest, args())
    output = dest.read_text(encoding="utf-8")
    assert "PDF 第 2 頁沒有可擷取文字" in output
    assert "Page one" in output


def test_auto_pdf_falls_back_when_markitdown_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    src = tmp_path / "general.pdf"
    doc = fitz.open()
    doc.new_page().insert_text((72, 72), "Fallback content")
    doc.save(src)

    def fail_markitdown(_: Path) -> str:
        raise RuntimeError("converter failed")

    monkeypatch.setattr(markitdown_engine, "convert", fail_markitdown)
    dest = tmp_path / "out.md"
    convert_one(src, dest, args())
    assert "Fallback content" in dest.read_text(encoding="utf-8")
