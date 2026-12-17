"""Text extraction from uploaded TXT and PDF files."""

import io
import unicodedata

from pypdf import PdfReader

MAX_FILE_SIZE_MB = 5
MAX_PDF_PAGES = 100


class FileReadError(Exception):
    """A file problem, with a message that is safe to show to the user."""


def extract_text(file_name, data):
    """Return the text of a TXT or PDF file, and the PDF pages without text.

    The second value is a list of page numbers, which is empty for TXT files.

    file_name: used only to find the file type.
    data: the file content as bytes.

    Raises FileReadError if the file cannot be used.
    """
    if len(data) > MAX_FILE_SIZE_MB * 1024 * 1024:
        raise FileReadError(f"The file is larger than {MAX_FILE_SIZE_MB} MB.")

    pages_without_text = []
    lower_name = file_name.lower()
    if lower_name.endswith(".txt"):
        text = read_txt(data)
        empty_message = "The text file is empty."
    elif lower_name.endswith(".pdf"):
        pages = read_pdf(data)
        text = "\n\n".join(pages)
        pages_without_text = [
            number for number, page in enumerate(pages, start=1) if not page.strip()
        ]
        empty_message = (
            "No text was found in this PDF. It may be a scanned document, "
            "which is not supported. Use a PDF with selectable text."
        )
    else:
        raise FileReadError("Only PDF and TXT files are supported.")

    # Some PDFs store "ğ" as "g" plus a separate accent. NFC joins them.
    text = unicodedata.normalize("NFC", text)
    # Broken PDF fonts can produce characters that cannot be saved as UTF-8.
    text = text.encode("utf-8", errors="replace").decode("utf-8").strip()

    if not text:
        raise FileReadError(empty_message)
    return text, pages_without_text


def read_txt(data):
    """Decode a text file saved as UTF-8, UTF-16, or Turkish Windows text."""
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        encodings = ["utf-16"]
    else:
        encodings = ["utf-8-sig", "cp1254"]

    for encoding in encodings:
        try:
            text = data.decode(encoding)
        except UnicodeDecodeError:
            continue
        if "\x00" not in text:  # Text files do not contain null characters.
            return text
    raise FileReadError("The text file could not be read. Save it as UTF-8 and try again.")


def read_pdf(data):
    """Return a list with the text of each PDF page. Images and scans are not read."""
    try:
        reader = PdfReader(io.BytesIO(data))
        # Some PDFs are encrypted but open with an empty password.
        if reader.is_encrypted and not reader.decrypt(""):
            raise FileReadError("This PDF is password-protected. Remove the password first.")
        if len(reader.pages) > MAX_PDF_PAGES:
            raise FileReadError(f"The PDF has more than {MAX_PDF_PAGES} pages.")
        return [page.extract_text() for page in reader.pages]
    except FileReadError:
        raise
    except Exception as error:
        # Damaged PDFs can cause many different errors inside pypdf.
        raise FileReadError("The PDF could not be read. It may be damaged.") from error
