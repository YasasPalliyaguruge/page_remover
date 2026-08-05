import tempfile
import unittest
from pathlib import Path

from pypdf import PdfReader, PdfWriter

from core.pdf_handler import PDFHandler


class PDFHandlerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_directory.cleanup)
        self.directory = Path(self.temp_directory.name)
        self.input_path = self.directory / "input.pdf"

        writer = PdfWriter()
        for _ in range(3):
            writer.add_blank_page(width=612, height=792)
        with self.input_path.open("wb") as output_file:
            writer.write(output_file)

        self.handler = PDFHandler()
        success, message = self.handler.load_pdf(str(self.input_path))
        self.assertTrue(success, message)

    def test_rejects_removing_every_page(self) -> None:
        success, message = self.handler.remove_pages({1, 2, 3})

        self.assertFalse(success)
        self.assertIn("At least one page must remain", message)

        output_path = self.directory / "all-removed.pdf"
        save_success, _ = self.handler.save_pdf(str(output_path))
        self.assertFalse(save_success)
        self.assertFalse(output_path.exists())

    def test_invalid_request_clears_previous_selection(self) -> None:
        success, _ = self.handler.remove_pages({1})
        self.assertTrue(success)

        success, _ = self.handler.remove_pages({99})
        self.assertFalse(success)

        output_path = self.directory / "stale-selection.pdf"
        save_success, _ = self.handler.save_pdf(str(output_path))
        self.assertFalse(save_success)
        self.assertFalse(output_path.exists())

    def test_saves_a_pdf_with_only_the_selected_pages_removed(self) -> None:
        success, message = self.handler.remove_pages({2})
        self.assertTrue(success, message)

        output_path = self.directory / "result.pdf"
        save_success, save_message = self.handler.save_pdf(str(output_path))

        self.assertTrue(save_success, save_message)
        self.assertEqual(len(PdfReader(str(output_path)).pages), 2)


if __name__ == "__main__":
    unittest.main()
