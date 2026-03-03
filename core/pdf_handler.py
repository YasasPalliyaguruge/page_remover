"""
PDF handling module for the PDF Page Remover application.

Provides functionality for loading, manipulating, and saving PDF files.
"""

import os
from pathlib import Path
from typing import Optional, Set, List, Tuple

from pypdf import PdfReader, PdfWriter

from utils.page_parser import validate_page_numbers


class PDFHandler:
    """
    Handles PDF file operations including loading, page removal, and saving.
    """

    def __init__(self):
        """Initialize the PDF handler."""
        self._reader: Optional[PdfReader] = None
        self._file_path: Optional[Path] = None
        self._pages_to_keep: Optional[List[int]] = None

    @property
    def is_loaded(self) -> bool:
        """Check if a PDF file is currently loaded."""
        return self._reader is not None

    @property
    def file_path(self) -> Optional[Path]:
        """Get the path of the currently loaded file."""
        return self._file_path

    @property
    def file_name(self) -> Optional[str]:
        """Get the name of the currently loaded file."""
        if self._file_path:
            return self._file_path.name
        return None

    @property
    def total_pages(self) -> int:
        """Get the total number of pages in the loaded PDF."""
        if self._reader is None:
            return 0
        return len(self._reader.pages)

    @property
    def file_size(self) -> Optional[int]:
        """Get the file size in bytes of the loaded PDF."""
        if self._file_path and self._file_path.exists():
            return self._file_path.stat().st_size
        return None

    @property
    def file_size_formatted(self) -> str:
        """Get the file size as a human-readable string."""
        size = self.file_size
        if size is None:
            return "Unknown"

        for unit in ["B", "KB", "MB", "GB"]:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"

    def load_pdf(self, file_path: str) -> Tuple[bool, str]:
        """
        Load a PDF file for processing.

        Args:
            file_path: Path to the PDF file to load.

        Returns:
            A tuple of (success, message) where:
            - success: True if the file was loaded successfully
            - message: A description of the result or error
        """
        try:
            path = Path(file_path)

            # Validate file exists
            if not path.exists():
                return False, f"File not found: {file_path}"

            # Validate file extension
            if path.suffix.lower() != ".pdf":
                return False, "Please select a valid PDF file"

            # Attempt to load the PDF
            self._reader = PdfReader(str(path))
            self._file_path = path
            self._pages_to_keep = None

            return True, f"Loaded '{path.name}' with {self.total_pages} pages"

        except Exception as e:
            self._reader = None
            self._file_path = None
            self._pages_to_keep = None
            return False, f"Unable to read PDF file: {str(e)}"

    def remove_pages(self, pages_to_remove: Set[int]) -> Tuple[bool, str]:
        """
        Mark pages for removal from the loaded PDF.

        Args:
            pages_to_remove: Set of 1-indexed page numbers to remove.

        Returns:
            A tuple of (success, message) where:
            - success: True if pages were marked for removal successfully
            - message: A description of the result or error
        """
        if not self.is_loaded:
            return False, "No PDF file loaded"

        if not pages_to_remove:
            return False, "No pages specified for removal"

        # Validate page numbers
        valid_pages, invalid_pages = validate_page_numbers(
            pages_to_remove, self.total_pages
        )

        if invalid_pages:
            invalid_list = sorted(invalid_pages)
            return (
                False,
                f"Page(s) {invalid_list[0] if len(invalid_list) == 1 else invalid_list} do not exist. PDF has {self.total_pages} pages.",
            )

        # Calculate pages to keep (0-indexed for internal use)
        all_pages = set(range(1, self.total_pages + 1))
        pages_to_keep = all_pages - valid_pages
        self._pages_to_keep = sorted(
            [p - 1 for p in pages_to_keep]
        )  # Convert to 0-indexed

        removed_count = len(valid_pages)
        remaining_count = len(pages_to_keep)

        return (
            True,
            f"Will remove {removed_count} page(s), {remaining_count} page(s) will remain",
        )

    def save_pdf(self, output_path: str) -> Tuple[bool, str]:
        """
        Save the modified PDF to a new file.

        Args:
            output_path: Path where the modified PDF will be saved.

        Returns:
            A tuple of (success, message) where:
            - success: True if the file was saved successfully
            - message: A description of the result or error
        """
        if not self.is_loaded:
            return False, "No PDF file loaded"

        if self._pages_to_keep is None:
            return (
                False,
                "No pages have been marked for removal. Use 'Remove Pages' first.",
            )

        try:
            writer = PdfWriter()

            # Add pages that are being kept
            for page_index in self._pages_to_keep:
                writer.add_page(self._reader.pages[page_index])

            # Ensure output directory exists
            output = Path(output_path)
            output.parent.mkdir(parents=True, exist_ok=True)

            # Write the output file
            with open(output_path, "wb") as output_file:
                writer.write(output_file)

            pages_removed = self.total_pages - len(self._pages_to_keep)
            return (
                True,
                f"Successfully saved to '{output.name}'. Removed {pages_removed} page(s).",
            )

        except PermissionError:
            return False, f"Permission denied: Unable to save to '{output_path}'"
        except Exception as e:
            return False, f"Unable to save file: {str(e)}"

    def reset(self) -> None:
        """Reset the handler, clearing the loaded PDF and modifications."""
        self._reader = None
        self._file_path = None
        self._pages_to_keep = None

    def get_output_filename(self) -> str:
        """
        Generate a default output filename based on the input file.

        Returns:
            A suggested output filename.
        """
        if self._file_path:
            stem = self._file_path.stem
            return f"{stem}_modified.pdf"
        return "output.pdf"
