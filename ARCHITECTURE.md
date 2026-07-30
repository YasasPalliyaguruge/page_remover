# PDF Page Remover - Architecture Design

> **Project context:** Architecture notes for the [PDF Page Remover](README.md), a local desktop utility. The design prioritises transparent page selection, predictable file handling, and saving to a new output file.

## Overview

A desktop application for removing specific pages from PDF files. The application provides a graphical user interface for selecting PDF files, specifying pages to remove, and generating a new PDF without the selected pages.

---

## 1. Technology Stack

### 1.1 Programming Language
**Python 3.8+**

Rationale:
- Excellent PDF library ecosystem
- Cross-platform compatibility
- Easy distribution and packaging options
- Low learning curve for maintenance

### 1.2 PDF Manipulation Library
**PyPDF (pypdf)** - Modern successor to PyPDF2

| Feature | PyPDF | PyMuPDF | pikepdf |
|---------|-------|---------|---------|
| Installation | Pure Python, no dependencies | Requires compiled binaries | Requires QPDF |
| Page removal | ✅ Simple API | ✅ Fast | ✅ Robust |
| File size | Lightweight | Larger | Moderate |
| Learning curve | Low | Medium | Medium |
| License | BSD-3 | AGPL-3.0 | MPL-2.0 |

**Recommendation: PyPDF**
- Pure Python implementation (no system dependencies)
- Simple and intuitive API for page manipulation
- Active maintenance and good documentation
- Permissive BSD-3 license

### 1.3 GUI Framework
**Tkinter** (with ttk styling)

| Feature | Tkinter | PyQt6 | PySimpleGUI |
|---------|---------|-------|-------------|
| Installation | Built-in | Separate install | Separate install |
| Distribution size | Small | Large | Moderate |
| Native look | Good (with ttk) | Excellent | Good |
| Complexity | Low | High | Low |
| License | Python license | GPL/Commercial | Proprietary |

**Recommendation: Tkinter**
- Built into Python standard library (no additional dependencies)
- Sufficient for this utility application
- Cross-platform support
- Can be styled with ttk for modern appearance

---

## 2. Application Structure

### 2.1 Directory Structure

```
pageremover/
├── src/
│   ├── __init__.py
│   ├── main.py              # Application entry point
│   ├── gui/
│   │   ├── __init__.py
│   │   ├── app.py           # Main application window
│   │   ├── widgets.py       # Custom widgets
│   │   └── dialogs.py       # File dialogs and message boxes
│   ├── core/
│   │   ├── __init__.py
│   │   ├── pdf_handler.py   # PDF operations
│   │   └── validators.py    # Input validation
│   └── utils/
│       ├── __init__.py
│       └── helpers.py       # Utility functions
├── tests/
│   ├── __init__.py
│   ├── test_pdf_handler.py
│   └── test_validators.py
├── requirements.txt
├── README.md
└── ARCHITECTURE.md
```

### 2.2 Module Responsibilities

#### `main.py`
- Application entry point
- Initialize Tkinter root window
- Start the main event loop

#### `gui/app.py`
- Main application window class
- Layout management
- Event handling coordination

#### `gui/widgets.py`
- Reusable UI components
- Page selection widget
- PDF info display widget

#### `gui/dialogs.py`
- File open/save dialogs
- Error/warning message boxes
- Confirmation dialogs

#### `core/pdf_handler.py`
- PDF file loading
- Page extraction and removal
- PDF file saving
- Metadata handling

#### `core/validators.py`
- Page number validation
- File type validation
- Input sanitization

#### `utils/helpers.py`
- File path utilities
- Page range parsing (e.g., "1-3, 5, 7-9")
- Format converters

---

## 3. Data Flow

```mermaid
flowchart TD
    A[User Opens PDF File] --> B[PDF Handler Loads File]
    B --> C[Display PDF Info]
    C --> D[User Specifies Pages to Remove]
    D --> E[Validate Input]
    E -->|Invalid| F[Show Error Message]
    F --> D
    E -->|Valid| G[User Clicks Remove]
    G --> H[PDF Handler Creates New PDF]
    H --> I[User Selects Output Location]
    I --> J[Save New PDF]
    J --> K[Show Success Message]
```

### 3.1 Sequence Diagram

```mermaid
sequenceDiagram
    participant U as User
    participant GUI as GUI Layer
    participant V as Validators
    participant P as PDF Handler
    participant FS as File System

    U->>GUI: Click Open PDF
    GUI->>FS: Show file dialog
    FS-->>GUI: Selected file path
    GUI->>P: load_pdf path
    P->>FS: Read PDF file
    FS-->>P: PDF content
    P-->>GUI: PDF info and pages
    
    U->>GUI: Enter pages to remove
    GUI->>V: validate_page_numbers
    V-->>GUI: Validation result
    
    U->>GUI: Click Remove Pages
    GUI->>P: remove_pages page_numbers
    P-->>GUI: Modified PDF object
    
    U->>GUI: Click Save
    GUI->>FS: Show save dialog
    FS-->>GUI: Output path
    GUI->>P: save_pdf output_path
    P->>FS: Write PDF file
    P-->>GUI: Success
    GUI-->>U: Show success message
```

---

## 4. User Interface Design

### 4.1 Main Window Layout

```
+----------------------------------------------------------+
|  PDF Page Remover                              [_][□][X] |
+----------------------------------------------------------+
|                                                          |
|  [Open PDF]  filename.pdf                                |
|                                                          |
|  +----------------------------------------------------+  |
|  | PDF Information                                    |  |
|  | File: example.pdf                                  |  |
|  | Total Pages: 15                                    |  |
|  | Size: 2.3 MB                                       |  |
|  +----------------------------------------------------+  |
|                                                          |
|  Pages to Remove:                                        |
|  +----------------------------------------------------+  |
|  | Enter page numbers (e.g., 1, 3, 5-7, 10)          |  |
|  +----------------------------------------------------+  |
|                                                          |
|  [Preview Pages]  [Remove Pages]  [Save As...]          |
|                                                          |
|  +----------------------------------------------------+  |
|  | Status: Ready                                      |  |
|  +----------------------------------------------------+  |
|                                                          |
+----------------------------------------------------------+
```

### 4.2 UI Components

| Component | Type | Purpose |
|-----------|------|---------|
| Open PDF | Button | Open file dialog to select PDF |
| PDF Information | Frame | Display loaded PDF metadata |
| Pages to Remove | Entry | Text input for page numbers |
| Preview Pages | Button | Show preview of selected pages |
| Remove Pages | Button | Execute page removal |
| Save As | Button | Save the modified PDF |
| Status | Label | Show operation status |

### 4.3 User Interaction Flow

1. **File Selection**
   - User clicks "Open PDF" button
   - File dialog opens filtered for .pdf files
   - Selected file is loaded and validated
   - PDF information is displayed

2. **Page Specification**
   - User enters page numbers to remove
   - Multiple input formats supported:
     - Single pages: `1, 3, 5`
     - Page ranges: `1-5`
     - Combined: `1, 3, 5-7, 10`
   - Input is validated on each change

3. **Page Removal**
   - User clicks "Remove Pages"
   - Confirmation dialog shows pages to be removed
   - On confirmation, pages are removed from memory
   - Status updates to show remaining pages

4. **Saving Output**
   - User clicks "Save As"
   - Save dialog opens with suggested filename
   - Modified PDF is saved to selected location
   - Success message is displayed

### 4.4 Error Handling UI

| Error Type | User Feedback |
|------------|---------------|
| Invalid file type | Error dialog: "Please select a valid PDF file" |
| Corrupted PDF | Error dialog: "Unable to read PDF file. It may be corrupted." |
| Invalid page numbers | Inline error: "Invalid page numbers. Use format: 1, 3, 5-7" |
| Page out of range | Error dialog: "Page X does not exist. PDF has Y pages." |
| Save failure | Error dialog: "Unable to save file. Check permissions." |

---

## 5. Dependencies

### 5.1 Required Packages

```
# requirements.txt
pypdf>=4.0.0
```

### 5.2 Development Dependencies

```
# requirements-dev.txt
pytest>=7.0.0
pytest-cov>=4.0.0
black>=23.0.0
flake8>=6.0.0
mypy>=1.0.0
```

### 5.3 Dependency Rationale

| Package | Purpose | Notes |
|---------|---------|-------|
| pypdf | PDF manipulation | Core functionality |
| tkinter | GUI framework | Built-in, no installation needed |
| pytest | Testing framework | Unit tests |
| black | Code formatting | Development only |
| flake8 | Linting | Development only |
| mypy | Type checking | Development only |

---

## 6. Key Implementation Details

### 6.1 Page Number Parsing

The application should support flexible page number input:

```python
# Input examples and expected output:
# "1, 2, 3" -> [1, 2, 3]
# "1-5" -> [1, 2, 3, 4, 5]
# "1, 3-5, 8" -> [1, 3, 4, 5, 8]
# "1-3, 3-5" -> [1, 2, 3, 4, 5] (duplicates removed)
```

### 6.2 PDF Operations

```python
# Core operations pseudocode

def remove_pages(input_path, pages_to_remove, output_path):
    reader = PdfReader(input_path)
    writer = PdfWriter()
    
    total_pages = len(reader.pages)
    pages_to_keep = [i for i in range(total_pages) 
                     if i not in pages_to_remove]
    
    for page_num in pages_to_keep:
        writer.add_page(reader.pages[page_num])
    
    with open(output_path, 'wb') as output_file:
        writer.write(output_file)
```

### 6.3 Thread Safety

For large PDF files, consider running PDF operations in a separate thread to prevent UI freezing:

```mermaid
flowchart LR
    GUI[GUI Thread] -->|Start operation| Worker[Worker Thread]
    Worker -->|Progress updates| GUI
    Worker -->|Completion| GUI
```

---

## 7. Future Enhancements

The following features could be added in future versions:

1. **Page Preview** - Display thumbnail previews of pages before removal
2. **Batch Processing** - Process multiple PDF files at once
3. **Page Reordering** - Drag and drop to reorder pages
4. **PDF Merging** - Combine multiple PDFs
5. **Undo/Redo** - Revert recent operations
6. **Recent Files** - Remember recently opened files
7. **Dark Mode** - Alternative color scheme

---

## 8. Distribution

### 8.1 Packaging Options

| Option | Platform | Notes |
|--------|----------|-------|
| PyInstaller | All platforms | Creates standalone executable |
| cx_Freeze | All platforms | Alternative to PyInstaller |
| pip package | All platforms | For Python users |

### 8.2 Recommended Approach

Use **PyInstaller** for creating distributable executables:

```bash
pyinstaller --onefile --windowed --name "PDF Page Remover" src/main.py
```

This creates a single executable file that can be distributed without requiring Python installation.

---

## 9. Summary

| Aspect | Decision | Rationale |
|--------|----------|-----------|
| Language | Python 3.8+ | Rich PDF ecosystem, easy distribution |
| PDF Library | PyPDF | Pure Python, simple API, permissive license |
| GUI Framework | Tkinter | Built-in, sufficient features, no dependencies |
| Architecture | Modular | Separation of concerns, testability |
| Distribution | PyInstaller | Standalone executable, cross-platform |

This architecture provides a solid foundation for a simple, maintainable, and user-friendly PDF page removal application.
