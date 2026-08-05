"""
PDF handling module for the PDF Page Remover application.

Provides functionality for loading, manipulating, and saving PDF files.
"""

from pathlib import Path
from typing import List, Optional, Set, Tuple

from pypdf import PdfReader, PdfWriter

from utils.page_parser import validate_page_numbers


class PDFHandler:
    """Handle loading, page selection, and saving for PDF documents."""

    def __init__(self) -> None:
        """Initialize the handler without a loaded document."""
        self._reader: Optional[PdfReader] = None
        self._file_path: Optional[Path] = None
        self._pages_to_keep: Optional[List[int]] = None

    @property
    def is_loaded(self) -> bool:
        """Return whether a PDF is currently loaded."""
        return self._reader is not None

    @property
    def file_path(self) -> Optional[Path]:
        """Return the path of the currently loaded file."""
        return self._file_path

    @property
    def file_name(self) -> Optional[str]:
        """Return the name of the currently loaded file."""
        if self._file_path:
            return self._file_path.name
        return None

    @property
    def total_pages(self) -> int:
        """Return the total number of pages in the loaded PDF."""
        if self._reader is None:
            return 0
        return len(self._reader.pages)

    @property
    def file_size(self) -> Optional[int]:
        """Return the loaded file size in bytes."""
        if self._file_path and self._file_path.exists():
            return self._file_path.stat().st_size
        return None

    @property
    def file_size_formatted(self) -> str:
        """Return the loaded file size in a human-readable format."""
        size = self.file_size
        if size is None:
            return "Unknown"

        for unit in ["B", "KB", "MB", "GB"]:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"

    def load_pdf(self, file_path: str) -> Tuple[bool, str]:
        """Load a PDF and return a success flag with a user-facing message."""
        try:
            path = Path(file_path)

            if not path.exists():
                return False, f"File not found: {file_path}"

            if path.suffix.lower() != ".pdf":
                return False, "Please select a valid PDF file"

            self._reader = PdfReader(str(path))
            self._file_path = path
            self._pages_to_keep = None

            if self.total_pages == 0:
                self.reset()
                return False, "The selected PDF does not contain any pages"

            return True, f"Loaded '{path.name}' with {self.total_pages} pages"

        except Exception as exc:
            self.reset()
            return False, f"Unable to read PDF file: {exc}"

    def remove_pages(self, pages_to_remove: Set[int]) -> Tuple[bool, str]:
        """Validate and stage a set of 1-indexed pages for removal."""
        if not self.is_loaded:
            return False, "No PDF file loaded"

        # Clear a previous staged operation before validating a new request. This
        # prevents Save from applying an older selection after a later error.
        self._pages_to_keep = None

        if not pages_to_remove:
            return False, "No pages specified for removal"

        valid_pages, invalid_pages = validate_page_numbers(
            pages_to_remove, self.total_pages
        )

        if invalid_pages:
            invalid_list = sorted(invalid_pages)
            invalid_display = (
                invalid_list[0] if len(invalid_list) == 1 else invalid_list
            )
            return (
                False,
                f"Page(s) {invalid_display} do not exist. "
                f"PDF has {self.total_pages} pages.",
            )

        if len(valid_pages) == self.total_pages:
            return False, "At least one page must remain in the output PDF"

        all_pages = set(range(1, self.total_pages + 1))
        pages_to_keep = all_pages - valid_pages
        self._pages_to_keep = sorted(page - 1 for page in pages_to_keep)

        removed_count = len(valid_pages)
        remaining_count = len(pages_to_keep)

        return (
            True,
            f"Will remove {removed_count} page(s), "
            f"{remaining_count} page(s) will remain",
        )

    def save_pdf(self, output_path: str) -> Tuple[bool, str]:
        """Write the staged page selection to a new PDF file."""
        if not self.is_loaded:
            return False, "No PDF file loaded"

        if self._pages_to_keep is None:
            return (
                False,
                "No pages have been marked for removal. Use 'Remove Pages' first.",
            )

        try:
            writer = PdfWriter()

            for page_index in self._pages_to_keep:
                writer.add_page(self._reader.pages[page_index])

            output = Path(output_path)
            output.parent.mkdir(parents=True, exist_ok=True)

            with output.open("wb") as output_file:
                writer.write(output_file)

            pages_removed = self.total_pages - len(self._pages_to_keep)
            return (
                True,
                f"Successfully saved to '{output.name}'. "
                f"Removed {pages_removed} page(s).",
            )

        except PermissionError:
            return False, f"Permission denied: Unable to save to '{output_path}'"
        except Exception as exc:
            return False, f"Unable to save file: {exc}"

    def reset(self) -> None:
        """Clear the loaded PDF and any staged modifications."""
        self._reader = None
        self._file_path = None
        self._pages_to_keep = None

    def get_output_filename(self) -> str:
        """Return a suggested output filename for the loaded PDF."""
        if self._file_path:
            return f"{self._file_path.stem}_modified.pdf"
        return "output.pdf"
