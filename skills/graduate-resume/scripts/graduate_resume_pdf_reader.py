"""Minimal, fail-closed PDF reading backend for the graduate-resume gates.

The delivery gates only need four physical facts from a rendered PDF:

* page count and page size in points,
* per-page plain text (``get_text("text")``),
* per-page text-line boxes in top-left-origin points (PyMuPDF ``bbox`` order),
* per-page observed font base names.

PyMuPDF (``fitz``) remains the preferred backend because it is the reference
implementation.  On runtimes where PyMuPDF cannot be installed, pypdfium2
provides the same facts through ``PdfTextPage``:

* text comes from ``get_text_range()`` (line endings normalised to ``\\n``),
* line boxes are grouped from ``get_charBox()`` and converted from PDFium's
  bottom-left origin to PyMuPDF's top-left origin,
* font names come from ``PdfTextObject.get_font().get_base_name()``.

These are approximations, not fabricated facts: when neither backend exists the
module raises the existing ``CliError(LAYOUT_RENDER_MISMATCH)`` instead of
returning empty pages, text, or fonts.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterator

LAYOUT_RENDER_MISMATCH = "LAYOUT_RENDER_MISMATCH"

try:  # Preferred reference backend.
    import fitz as _fitz
except Exception:  # pragma: no cover - depends on the host runtime.
    _fitz = None

try:  # Fallback backend with the same minimum facts.
    import pypdfium2 as _pdfium
except Exception:  # pragma: no cover - depends on the host runtime.
    _pdfium = None


def _unavailable() -> None:
    """Raise the established CLI failure instead of pretending a PDF passed."""
    from graduate_resume_cli import CliError

    raise CliError(
        LAYOUT_RENDER_MISMATCH,
        "缺少 PDF 读取后端：PyMuPDF(fitz) 与 pypdfium2 均不可用，无法验证受控 PDF。",
    )


def backend_name() -> str:
    """Return the active backend name, or ``"unavailable"``."""
    if _fitz is not None:
        return "pymupdf"
    if _pdfium is not None:
        return "pypdfium2"
    return "unavailable"


def backend_available() -> bool:
    return backend_name() != "unavailable"


class _Box:
    """Minimal page-size holder mirroring PyMuPDF's ``page.rect``."""

    __slots__ = ("width", "height")

    def __init__(self, width: float, height: float) -> None:
        self.width = float(width)
        self.height = float(height)


class PdfPage:
    """Backend-neutral page wrapper exposing only the gate's needs."""

    def __init__(self, page: Any, backend: str) -> None:
        self._page = page
        self._backend = backend
        self._textpage: Any | None = None
        self._text: str | None = None
        self._line_boxes: list[tuple[float, float, float, float]] | None = None
        self._font_names: list[str] | None = None

    @property
    def rect(self) -> _Box:
        if self._backend == "pymupdf":
            return _Box(self._page.rect.width, self._page.rect.height)
        width, height = self._page.get_size()
        return _Box(width, height)

    # -- text ---------------------------------------------------------------
    def _pdfium_textpage(self) -> Any:
        if self._textpage is None:
            self._textpage = self._page.get_textpage()
        return self._textpage

    def get_text(self, option: str = "text") -> Any:
        if self._backend == "pymupdf":
            return self._page.get_text(option)
        if option == "text":
            return self._plain_text()
        if option == "dict":
            return {
                "blocks": [
                    {"type": 0, "lines": [{"bbox": list(box)} for box in self._pdfium_line_boxes()]},
                ]
            }
        raise ValueError(f"unsupported pdfium text option: {option!r}")

    def _plain_text(self) -> str:
        if self._text is None:
            raw = self._pdfium_textpage().get_text_range() or ""
            text = raw.replace("\r\n", "\n").replace("\r", "\n")
            # PyMuPDF terminates a page's plain text with a newline; keep that
            # shape so evidence recorded on either backend stays comparable.
            if text and not text.endswith("\n"):
                text += "\n"
            self._text = text
        return self._text

    def _pdfium_line_boxes(self) -> list[tuple[float, float, float, float]]:
        if self._line_boxes is not None:
            return self._line_boxes
        textpage = self._pdfium_textpage()
        text = textpage.get_text_range() or ""
        total = textpage.count_chars()
        page_height = self.rect.height
        lines: list[tuple[float, float, float, float]] = []
        current: list[float] | None = None  # left, bottom, right, top, baseline, height

        def flush() -> None:
            nonlocal current
            if current is None:
                return
            left, bottom, right, top, _, _ = current
            # PDFium uses a bottom-left origin; PyMuPDF uses top-left.
            lines.append((left, page_height - top, right, page_height - bottom))
            current = None

        for index in range(total):
            char = text[index] if index < len(text) else ""
            if char in ("\r", "\n"):
                flush()
                continue
            box = textpage.get_charbox(index)
            if not box:
                continue
            left, bottom, right, top = (float(value) for value in box)
            if right < left:
                left, right = right, left
            if top < bottom:
                bottom, top = top, bottom
            height = top - bottom
            baseline = bottom
            if current is not None:
                tolerance = max(0.6, 0.25 * max(height, current[5]))
                same_line = abs(baseline - current[4]) <= tolerance
                gap_ok = left <= current[2] + 2.5 * max(height, current[5], 1.0)
                if not (same_line and gap_ok):
                    flush()
            if current is None:
                current = [left, bottom, right, top, baseline, height]
            else:
                current[0] = min(current[0], left)
                current[1] = min(current[1], bottom)
                current[2] = max(current[2], right)
                current[3] = max(current[3], top)
                current[5] = max(current[5], height)
        flush()
        self._line_boxes = lines
        return lines

    # -- fonts --------------------------------------------------------------
    def font_names(self) -> list[str]:
        """Return sorted observed font base names (PyMuPDF ``item[3]`` parity)."""
        if self._font_names is not None:
            return self._font_names
        if self._backend == "pymupdf":
            names = {
                str(item[3]) for item in self._page.get_fonts(full=True)
                if len(item) > 3 and item[3]
            }
        else:
            names = set()
            for _raw, _bounds, name in self._pdfium_text_objects():
                if name:
                    names.add(str(name))
        self._font_names = sorted(names)
        return self._font_names

    def font_details(self) -> list[tuple[str, bool | None]]:
        """Return ``(base_name, embedded)`` pairs; ``None`` means unknown."""
        if self._backend == "pymupdf":
            details: dict[str, bool | None] = {}
            for item in self._page.get_fonts(full=True):
                if len(item) < 5 or not item[3]:
                    continue
                ext = str(item[1]) if item[1] is not None else ""
                details[str(item[3])] = ext not in ("", "n/a")
            return sorted(details.items())
        details = {}
        textpage = self._pdfium_textpage()
        total = textpage.count_chars()
        index = 0
        while index < total:
            obj = textpage.get_textobj(index)
            if obj is None:
                index += 1
                continue
            raw = ""
            font = None
            try:
                raw = obj.extract() or ""
                font = obj.get_font()
                if font is not None:
                    name = font.get_base_name()
                    if name:
                        value = font.is_embedded
                        details[str(name)] = bool(value() if callable(value) else value)
            except Exception:
                pass
            finally:
                if font is not None:
                    try:
                        font.close()
                    except Exception:
                        pass
                obj.close()
            index += max(1, len(raw))
        return sorted(details.items())

    def _pdfium_text_objects(self) -> Iterator[tuple[str, tuple[float, ...], str | None]]:
        """Yield ``(text, bounds, font_base_name)`` once per text object."""
        textpage = self._pdfium_textpage()
        total = textpage.count_chars()
        index = 0
        while index < total:
            obj = textpage.get_textobj(index)
            if obj is None:
                index += 1
                continue
            try:
                raw = obj.extract() or ""
                bounds = tuple(float(value) for value in obj.get_bounds())
                font = None
                try:
                    font = obj.get_font()
                    name = font.get_base_name() if font is not None else None
                except Exception:
                    name = None
                finally:
                    if font is not None:
                        try:
                            font.close()
                        except Exception:
                            pass
            finally:
                obj.close()
            yield raw, bounds, name
            index += max(1, len(raw))

    def close(self) -> None:
        if self._textpage is not None:
            try:
                self._textpage.close()
            except Exception:
                pass
            self._textpage = None
        if self._backend == "pdfium":
            try:
                self._page.close()
            except Exception:
                pass


class PdfDocument:
    """Backend-neutral document wrapper: open, page access, close."""

    def __init__(self, document: Any, backend: str) -> None:
        self._document = document
        self._backend = backend
        self._pages: list[PdfPage] = []

    def __len__(self) -> int:
        return len(self._document)

    def __getitem__(self, index: int) -> PdfPage:
        while len(self._pages) <= index:
            if self._backend == "pymupdf":
                raw = self._document[len(self._pages)]
            else:
                raw = self._document[len(self._pages)]
            self._pages.append(PdfPage(raw, self._backend))
        return self._pages[index]

    def __iter__(self) -> Iterator[PdfPage]:
        for index in range(len(self)):
            yield self[index]

    def __enter__(self) -> "PdfDocument":
        return self

    def __exit__(self, exc_type: Any, exc: Any, traceback: Any) -> None:
        self.close()

    def close(self) -> None:
        for page in self._pages:
            page.close()
        self._pages.clear()
        if self._backend == "pymupdf":
            try:
                self._document.close()
            except Exception:
                pass
        else:
            try:
                self._document.close()
            except Exception:
                pass


def open_pdf(path: str | Path) -> PdfDocument:
    """Open a PDF with PyMuPDF when available, else pypdfium2.

    Raises ``CliError(LAYOUT_RENDER_MISMATCH)`` when no backend is importable.
    """
    if _fitz is not None:
        return PdfDocument(_fitz.open(str(path)), "pymupdf")
    if _pdfium is not None:
        return PdfDocument(_pdfium.PdfDocument(str(path)), "pdfium")
    _unavailable()
    raise AssertionError("unreachable")


def get_page_texts(document: PdfDocument) -> list[str]:
    return [page.get_text("text") for page in document]


def get_page_line_boxes(document: PdfDocument, index: int) -> list[tuple[float, float, float, float]]:
    page = document[index]
    if page._backend == "pymupdf":
        blocks = page.get_text("dict").get("blocks", [])
        return [
            tuple(float(value) for value in line["bbox"])
            for block in blocks
            for line in block.get("lines", [])
        ]
    return page._pdfium_line_boxes()


def get_page_fonts(document: PdfDocument, index: int) -> list[str]:
    return document[index].font_names()


def get_page_font_details(document: PdfDocument, index: int) -> list[tuple[str, bool | None]]:
    return document[index].font_details()


__all__ = [
    "LAYOUT_RENDER_MISMATCH",
    "PdfDocument",
    "PdfPage",
    "backend_available",
    "backend_name",
    "get_page_font_details",
    "get_page_fonts",
    "get_page_line_boxes",
    "get_page_texts",
    "open_pdf",
]
