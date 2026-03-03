"""
Page number parsing utilities for the PDF Page Remover application.

Supports flexible page number input formats:
- Single pages: "1, 3, 5"
- Page ranges: "1-5"
- Combined: "1, 3, 5-7, 10"
"""

from typing import Set, Tuple


class PageParseError(Exception):
    """Exception raised when page number parsing fails."""

    pass


def parse_page_numbers(input_string: str) -> Set[int]:
    """
    Parse a string of page numbers and ranges into a set of integers.

    Args:
        input_string: A string containing page numbers and/or ranges.
                     Examples: "1, 2, 3", "1-5", "1, 3-5, 8"

    Returns:
        A set of unique page numbers (1-indexed).

    Raises:
        PageParseError: If the input format is invalid.

    Examples:
        >>> parse_page_numbers("1, 2, 3")
        {1, 2, 3}
        >>> parse_page_numbers("1-5")
        {1, 2, 3, 4, 5}
        >>> parse_page_numbers("1, 3-5, 8")
        {1, 3, 4, 5, 8}
    """
    if not input_string or not input_string.strip():
        raise PageParseError("Input cannot be empty")

    pages: Set[int] = set()

    # Split by comma to get individual parts
    parts = [part.strip() for part in input_string.split(",")]

    for part in parts:
        if not part:
            continue

        if "-" in part:
            # Handle range (e.g., "5-7")
            pages.update(_parse_range(part))
        else:
            # Handle single page number
            pages.add(_parse_single_page(part))

    return pages


def _parse_range(range_str: str) -> Set[int]:
    """
    Parse a page range string (e.g., "5-7") into a set of page numbers.

    Args:
        range_str: A string representing a page range (e.g., "5-7").

    Returns:
        A set of page numbers in the range.

    Raises:
        PageParseError: If the range format is invalid.
    """
    try:
        parts = range_str.split("-")
        if len(parts) != 2:
            raise PageParseError(
                f"Invalid range format: '{range_str}'. Use format like '5-7'"
            )

        start_str, end_str = parts[0].strip(), parts[1].strip()

        if not start_str or not end_str:
            raise PageParseError(
                f"Invalid range format: '{range_str}'. Range bounds cannot be empty"
            )

        start = int(start_str)
        end = int(end_str)

        if start < 1:
            raise PageParseError(f"Page numbers must be positive: {start}")
        if end < 1:
            raise PageParseError(f"Page numbers must be positive: {end}")
        if start > end:
            raise PageParseError(
                f"Invalid range: start ({start}) is greater than end ({end})"
            )

        return set(range(start, end + 1))

    except ValueError as e:
        raise PageParseError(f"Invalid number in range: '{range_str}'") from e


def _parse_single_page(page_str: str) -> int:
    """
    Parse a single page number string.

    Args:
        page_str: A string representing a single page number.

    Returns:
        The page number as an integer.

    Raises:
        PageParseError: If the page number is invalid.
    """
    try:
        page = int(page_str.strip())
        if page < 1:
            raise PageParseError(f"Page numbers must be positive: {page}")
        return page
    except ValueError as e:
        raise PageParseError(f"Invalid page number: '{page_str}'") from e


def validate_page_numbers(
    pages: Set[int], total_pages: int
) -> Tuple[Set[int], Set[int]]:
    """
    Validate page numbers against the total number of pages in a PDF.

    Args:
        pages: A set of page numbers to validate.
        total_pages: The total number of pages in the PDF.

    Returns:
        A tuple of (valid_pages, invalid_pages) where:
        - valid_pages: Pages that exist in the PDF
        - invalid_pages: Pages that are out of range

    Examples:
        >>> validate_page_numbers({1, 3, 15}, 10)
        ({1, 3}, {15})
    """
    valid_pages: Set[int] = set()
    invalid_pages: Set[int] = set()

    for page in pages:
        if 1 <= page <= total_pages:
            valid_pages.add(page)
        else:
            invalid_pages.add(page)

    return valid_pages, invalid_pages


def format_page_list(pages: Set[int]) -> str:
    """
    Format a set of page numbers into a human-readable string.

    Args:
        pages: A set of page numbers.

    Returns:
        A formatted string representation of the pages.

    Examples:
        >>> format_page_list({1, 2, 3, 5, 6})
        "1-3, 5-6"
    """
    if not pages:
        return ""

    sorted_pages = sorted(pages)
    ranges = []
    range_start = sorted_pages[0]
    range_end = sorted_pages[0]

    for i in range(1, len(sorted_pages)):
        if sorted_pages[i] == range_end + 1:
            range_end = sorted_pages[i]
        else:
            ranges.append((range_start, range_end))
            range_start = sorted_pages[i]
            range_end = sorted_pages[i]

    ranges.append((range_start, range_end))

    result = []
    for start, end in ranges:
        if start == end:
            result.append(str(start))
        else:
            result.append(f"{start}-{end}")

    return ", ".join(result)
