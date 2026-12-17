"""Tests for file_reader.py. The PDF files are created in memory."""

import io
import unicodedata
import unittest
from unittest.mock import patch

from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from file_reader import MAX_FILE_SIZE_MB, FileReadError, extract_text

TURKISH_TEXT = "Işık, çiçek, ağaç, gölge, şeker, üzüm, İstanbul"


def make_pdf(text="", pages=1, password="", empty_pages=()):
    """Return a PDF as bytes. Pages without text are empty, like a scan."""
    writer = PdfWriter()
    for number in range(1, pages + 1):
        page = writer.add_blank_page(width=600, height=200)
        if text and number not in empty_pages:
            add_text(writer, page, text)
    if password:
        writer.encrypt(password)
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def add_text(writer, page, text):
    """Write text on a PDF page with a font that supports any character."""
    # Each different character gets a number, and the map links it to Unicode.
    codes = {char: number for number, char in enumerate(sorted(set(text)), start=1)}
    lines = "\n".join(f"<{code:02X}> <{ord(char):04X}>" for char, code in codes.items())
    unicode_map = DecodedStreamObject()
    unicode_map.set_data(
        f"1 begincodespacerange\n<00> <FF>\nendcodespacerange\n"
        f"{len(codes)} beginbfchar\n{lines}\nendbfchar".encode("ascii")
    )
    font = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
            NameObject("/ToUnicode"): writer._add_object(unicode_map),
        }
    )
    page[NameObject("/Resources")] = DictionaryObject(
        {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})}
    )
    encoded_text = "".join(f"{codes[char]:02X}" for char in text)
    drawing = DecodedStreamObject()
    drawing.set_data(f"BT /F1 12 Tf 20 100 Td <{encoded_text}> Tj ET".encode("ascii"))
    page[NameObject("/Contents")] = writer._add_object(drawing)


class TxtTest(unittest.TestCase):
    def test_turkish_text_in_common_encodings(self):
        for encoding in ["utf-8", "utf-8-sig", "utf-16", "cp1254"]:
            with self.subTest(encoding=encoding):
                data = TURKISH_TEXT.encode(encoding)
                self.assertEqual(extract_text("notes.TXT", data), (TURKISH_TEXT, []))

    def test_separate_accents_are_joined(self):
        data = unicodedata.normalize("NFD", TURKISH_TEXT).encode("utf-8")
        self.assertEqual(extract_text("notes.txt", data), (TURKISH_TEXT, []))

    def test_empty_and_binary_files(self):
        for data, message in [(b" \n", "empty"), (b"\x00\x01\x02", "could not be read")]:
            with self.subTest(data=data), self.assertRaisesRegex(FileReadError, message):
                extract_text("notes.txt", data)


class PdfTest(unittest.TestCase):
    def test_turkish_text_from_all_pages(self):
        text, empty = extract_text("notes.pdf", make_pdf(TURKISH_TEXT, pages=2))
        self.assertEqual(text.count(TURKISH_TEXT), 2)
        self.assertEqual(empty, [])

    def test_pages_without_text_are_reported(self):
        data = make_pdf(TURKISH_TEXT, pages=4, empty_pages=(2, 4))
        text, empty = extract_text("notes.pdf", data)
        self.assertEqual(text.count(TURKISH_TEXT), 2)
        self.assertEqual(empty, [2, 4])

    def test_pdf_without_text(self):
        with self.assertRaisesRegex(FileReadError, "scanned"):
            extract_text("scan.pdf", make_pdf())

    def test_password_protected_pdf(self):
        with self.assertRaisesRegex(FileReadError, "password"):
            extract_text("notes.pdf", make_pdf("Text", password="secret"))

    def test_damaged_pdf(self):
        with self.assertRaisesRegex(FileReadError, "damaged"):
            extract_text("notes.pdf", b"This is not a PDF")

    def test_too_many_pages(self):
        with patch("file_reader.MAX_PDF_PAGES", 2):
            with self.assertRaisesRegex(FileReadError, "more than 2 pages"):
                extract_text("notes.pdf", make_pdf("Text", pages=3))


class FileLimitTest(unittest.TestCase):
    def test_large_file(self):
        data = b"a" * (MAX_FILE_SIZE_MB * 1024 * 1024 + 1)
        with self.assertRaisesRegex(FileReadError, "larger than"):
            extract_text("notes.txt", data)

    def test_unsupported_file_type(self):
        with self.assertRaisesRegex(FileReadError, "Only PDF and TXT"):
            extract_text("notes.docx", b"data")


if __name__ == "__main__":
    unittest.main()
