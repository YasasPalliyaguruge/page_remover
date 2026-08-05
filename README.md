# PDF Page Remover

![PDF Page Remover project cover](assets/recruiter/cover.png)

A focused desktop utility for removing selected pages from a PDF while preserving the original file through a save-as workflow. It is built with Python, Tkinter, and `pypdf`, with the parsing and PDF-processing behaviour covered by automated tests.

## What it does

- Opens a PDF and displays its page count and file size.
- Accepts individual pages, comma-separated selections, and page ranges.
- Normalises reversed ranges and removes duplicate page numbers.
- Reports malformed and out-of-range input before processing.
- Prevents an operation that would remove every page.
- Writes the result to a user-selected output path rather than overwriting the source automatically.
- Clears invalid staged operations so a previous selection cannot be applied accidentally.

## Supported page input

| Input | Pages selected |
|---|---|
| `1, 2, 3` | 1, 2, and 3 |
| `5-10` | 5 through 10 |
| `1, 3, 5-7` | 1, 3, 5, 6, and 7 |
| `5-3` | 3, 4, and 5 |
| `1-3, 3-5` | 1 through 5; duplicates are removed |

Page numbers in the interface are one-based, matching the page numbers people normally use when reading a document.

## Requirements

- Python 3.10 or newer
- Tkinter support in the local Python installation
- `pypdf >= 4.0.0`

The automated checks run on Python 3.10, 3.11, and 3.12.

## Run locally

```bash
git clone https://github.com/YasasPalliyaguruge/page_remover.git
cd page_remover
python -m venv .venv
```

Activate the environment using the command for your operating system, then install the dependency:

```bash
python -m pip install -r requirements.txt
python main.py
```

### Typical workflow

1. Select **Open PDF** and choose a document.
2. Enter the pages to remove, such as `1, 3, 5-7`.
3. Select **Remove Pages** and review the confirmation.
4. Select **Save As** and choose a new output file.
5. Use **Reset** to clear the current document and selection.

## Validation

Run the complete test suite with:

```bash
python -m unittest discover -s tests -v
```

The tests cover:

- individual pages and ranges;
- reversed ranges and duplicate removal;
- malformed and empty selections;
- page-number validation against a document's page count;
- zero-page input rejection;
- prevention of zero-page output;
- creation of a new PDF containing the expected retained pages.

GitHub Actions repeats the test suite across the supported Python versions.

## Project structure

```text
page_remover/
├── main.py
├── requirements.txt
├── ARCHITECTURE.md
├── core/
│   └── pdf_handler.py
├── gui/
│   └── main_window.py
├── utils/
│   └── page_parser.py
├── tests/
│   ├── test_page_parser.py
│   └── test_pdf_handler.py
└── .github/workflows/
    └── quality.yml
```

The parser is separated from the PDF handler so input rules can be tested without opening the graphical interface. The GUI coordinates file selection, validation, confirmation, processing, and save-as behaviour.

## Current boundaries

- This is a local desktop application; it does not upload documents to a server.
- It removes whole pages and does not edit text, images, annotations, or page content.
- It does not provide a password-entry workflow for encrypted PDFs.
- Output quality depends on what `pypdf` can read and write from the source document.
- No installer or signed desktop package is included; the application currently runs from Python source.

## Dependencies

- [`pypdf`](https://pypdf.readthedocs.io/) for PDF reading and writing
- [Tkinter](https://docs.python.org/3/library/tkinter.html) for the desktop interface

## Licence

No licence file is currently included. All rights remain with the repository owner unless a licence is added.