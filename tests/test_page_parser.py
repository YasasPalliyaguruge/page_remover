import unittest

from utils.page_parser import (
    PageParseError,
    format_page_list,
    parse_page_numbers,
    validate_page_numbers,
)


class PageParserTests(unittest.TestCase):
    def test_parses_single_pages_and_ranges(self) -> None:
        self.assertEqual(parse_page_numbers("1, 3, 5-7"), {1, 3, 5, 6, 7})

    def test_allows_whitespace_and_trailing_commas(self) -> None:
        self.assertEqual(parse_page_numbers(" 1 , 3-4, "), {1, 3, 4})

    def test_removes_duplicate_pages(self) -> None:
        self.assertEqual(parse_page_numbers("1-3, 2-4"), {1, 2, 3, 4})

    def test_rejects_empty_input(self) -> None:
        with self.assertRaises(PageParseError):
            parse_page_numbers("   ")

    def test_rejects_separator_only_input(self) -> None:
        with self.assertRaises(PageParseError):
            parse_page_numbers(", ,")

    def test_rejects_descending_range(self) -> None:
        with self.assertRaises(PageParseError):
            parse_page_numbers("5-2")

    def test_rejects_non_positive_pages(self) -> None:
        with self.assertRaises(PageParseError):
            parse_page_numbers("0, 2")

    def test_validates_pages_against_document_length(self) -> None:
        valid, invalid = validate_page_numbers({1, 4, 11}, 10)
        self.assertEqual(valid, {1, 4})
        self.assertEqual(invalid, {11})

    def test_formats_contiguous_ranges(self) -> None:
        self.assertEqual(format_page_list({1, 2, 3, 5, 7, 8}), "1-3, 5, 7-8")

    def test_formats_empty_page_set(self) -> None:
        self.assertEqual(format_page_list(set()), "")


if __name__ == "__main__":
    unittest.main()
