# PDF Page Remover

![PDF Page Remover project cover](assets/recruiter/cover.png)

> **Portfolio lens:** A small desktop utility that prioritises a clear editing task, forgiving page-range input, and a safe save-as workflow.

A simple desktop application for removing specific pages from PDF files. Built with Python and Tkinter.

## Features

- Open and view PDF file information (page count, file size)
- Remove specific pages using flexible input formats
- Save the modified PDF as a new file
- User-friendly graphical interface

## Requirements

- Python 3.8 or higher
- pypdf >= 4.0.0

## Installation

1. Clone or download this repository:
   ```bash
   git clone https://github.com/YasasPalliyaguruge/page_remover.git
   cd pageremover
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Run the application:
   ```bash
   python main.py
   ```

2. **Open a PDF**: Click the "Open PDF" button and select your PDF file.

3. **Specify pages to remove**: Enter page numbers in the text field using any of these formats:
   - Single pages: `1, 3, 5`
   - Page ranges: `1-5`
   - Combined: `1, 3, 5-7, 10`

4. **Remove pages**: Click "Remove Pages" to mark the specified pages for removal. A confirmation dialog will appear.

5. **Save the result**: Click "Save As..." to save the modified PDF to a new file.

6. **Reset**: Click "Reset" to clear the current file and start over.

## Page Number Format Examples

| Input | Pages to Remove |
|-------|-----------------|
| `1, 2, 3` | Pages 1, 2, and 3 |
| `5-10` | Pages 5 through 10 |
| `1, 3, 5-7` | Pages 1, 3, 5, 6, and 7 |
| `1-3, 3-5` | Pages 1, 2, 3, 4, and 5 (duplicates are handled) |

## Project Structure

```
pageremover/
├── main.py              # Application entry point
├── requirements.txt     # Python dependencies
├── README.md           # This file
├── ARCHITECTURE.md     # Architecture design document
├── gui/
│   ├── __init__.py
│   └── main_window.py  # Main application window
├── core/
│   ├── __init__.py
│   └── pdf_handler.py  # PDF manipulation logic
└── utils/
    ├── __init__.py
    └── page_parser.py  # Page number parsing utilities
```

## Error Handling

The application handles various error cases:

- **Invalid file type**: Shows an error if the selected file is not a PDF
- **Corrupted PDF**: Displays an error message if the PDF cannot be read
- **Invalid page numbers**: Shows inline feedback for invalid input formats
- **Out of range pages**: Warns when specified pages don't exist in the PDF
- **Save failures**: Displays error messages for permission or disk issues

## License

This project is provided as-is for educational and personal use.

## Dependencies

- [pypdf](https://pypdf.readthedocs.io/) - PDF manipulation library
- [Tkinter](https://docs.python.org/3/library/tkinter.html) - GUI framework (included with Python)
