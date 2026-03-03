"""
Main application window for the PDF Page Remover application.

Provides a graphical user interface for selecting PDF files,
specifying pages to remove, and saving the modified PDF.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from typing import Optional

from core.pdf_handler import PDFHandler
from utils.page_parser import parse_page_numbers, PageParseError


class PDFPageRemoverApp:
    """
    Main application class for the PDF Page Remover.

    Provides a Tkinter-based GUI for removing pages from PDF files.
    """

    def __init__(self, root: tk.Tk):
        """
        Initialize the application.

        Args:
            root: The Tkinter root window.
        """
        self.root = root
        self.root.title("PDF Page Remover")
        self.root.geometry("600x400")
        self.root.minsize(500, 350)

        # Initialize the PDF handler
        self.pdf_handler = PDFHandler()

        # Configure styles
        self._configure_styles()

        # Build the UI
        self._create_widgets()

        # Center the window on screen
        self._center_window()

    def _configure_styles(self) -> None:
        """Configure ttk styles for a modern appearance."""
        style = ttk.Style()

        # Configure frame styles
        style.configure("TFrame", padding=10)
        style.configure("Card.TFrame", padding=15, background="#f5f5f5")

        # Configure label styles
        style.configure("TLabel", padding=2)
        style.configure("Header.TLabel", font=("Segoe UI", 11, "bold"))
        style.configure("Info.TLabel", font=("Segoe UI", 10))
        style.configure("Status.TLabel", font=("Segoe UI", 9), foreground="#666666")

        # Configure button styles
        style.configure("TButton", padding=5)
        style.configure("Primary.TButton", font=("Segoe UI", 10))

        # Configure entry styles
        style.configure("TEntry", padding=5)

    def _create_widgets(self) -> None:
        """Create and arrange all UI widgets."""
        # Main container
        main_frame = ttk.Frame(self.root, style="TFrame")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # File selection section
        self._create_file_section(main_frame)

        # PDF info section
        self._create_info_section(main_frame)

        # Page input section
        self._create_page_input_section(main_frame)

        # Action buttons section
        self._create_action_section(main_frame)

        # Status section
        self._create_status_section(main_frame)

    def _create_file_section(self, parent: ttk.Frame) -> None:
        """
        Create the file selection section.

        Args:
            parent: The parent frame.
        """
        file_frame = ttk.Frame(parent)
        file_frame.pack(fill=tk.X, pady=(0, 10))

        # Open PDF button
        self.open_button = ttk.Button(
            file_frame,
            text="Open PDF",
            command=self._on_open_pdf,
            style="Primary.TButton",
        )
        self.open_button.pack(side=tk.LEFT)

        # File path display
        self.file_path_var = tk.StringVar(value="No file selected")
        self.file_path_label = ttk.Label(
            file_frame, textvariable=self.file_path_var, style="Info.TLabel"
        )
        self.file_path_label.pack(side=tk.LEFT, padx=(10, 0), fill=tk.X, expand=True)

    def _create_info_section(self, parent: ttk.Frame) -> None:
        """
        Create the PDF information display section.

        Args:
            parent: The parent frame.
        """
        info_frame = ttk.LabelFrame(parent, text="PDF Information", padding=10)
        info_frame.pack(fill=tk.X, pady=(0, 10))

        # File name
        name_frame = ttk.Frame(info_frame)
        name_frame.pack(fill=tk.X, pady=2)
        ttk.Label(name_frame, text="File:", width=12, anchor="w").pack(side=tk.LEFT)
        self.file_name_var = tk.StringVar(value="-")
        ttk.Label(
            name_frame, textvariable=self.file_name_var, style="Info.TLabel"
        ).pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Total pages
        pages_frame = ttk.Frame(info_frame)
        pages_frame.pack(fill=tk.X, pady=2)
        ttk.Label(pages_frame, text="Total Pages:", width=12, anchor="w").pack(
            side=tk.LEFT
        )
        self.total_pages_var = tk.StringVar(value="-")
        ttk.Label(
            pages_frame, textvariable=self.total_pages_var, style="Info.TLabel"
        ).pack(side=tk.LEFT)

        # File size
        size_frame = ttk.Frame(info_frame)
        size_frame.pack(fill=tk.X, pady=2)
        ttk.Label(size_frame, text="Size:", width=12, anchor="w").pack(side=tk.LEFT)
        self.file_size_var = tk.StringVar(value="-")
        ttk.Label(
            size_frame, textvariable=self.file_size_var, style="Info.TLabel"
        ).pack(side=tk.LEFT)

    def _create_page_input_section(self, parent: ttk.Frame) -> None:
        """
        Create the page number input section.

        Args:
            parent: The parent frame.
        """
        input_frame = ttk.LabelFrame(parent, text="Pages to Remove", padding=10)
        input_frame.pack(fill=tk.X, pady=(0, 10))

        # Instructions
        ttk.Label(
            input_frame,
            text="Enter page numbers to remove (e.g., 1, 3, 5-7, 10):",
            style="Status.TLabel",
        ).pack(anchor="w", pady=(0, 5))

        # Entry field
        self.page_entry = ttk.Entry(input_frame, style="TEntry")
        self.page_entry.pack(fill=tk.X, pady=(0, 5))
        self.page_entry.bind("<KeyRelease>", self._on_page_entry_change)

        # Validation feedback
        self.page_feedback_var = tk.StringVar(value="")
        self.page_feedback_label = ttk.Label(
            input_frame, textvariable=self.page_feedback_var, style="Status.TLabel"
        )
        self.page_feedback_label.pack(anchor="w")

    def _create_action_section(self, parent: ttk.Frame) -> None:
        """
        Create the action buttons section.

        Args:
            parent: The parent frame.
        """
        action_frame = ttk.Frame(parent)
        action_frame.pack(fill=tk.X, pady=(0, 10))

        # Remove Pages button
        self.remove_button = ttk.Button(
            action_frame,
            text="Remove Pages",
            command=self._on_remove_pages,
            state="disabled",
        )
        self.remove_button.pack(side=tk.LEFT, padx=(0, 5))

        # Save As button
        self.save_button = ttk.Button(
            action_frame, text="Save As...", command=self._on_save_pdf, state="disabled"
        )
        self.save_button.pack(side=tk.LEFT, padx=(0, 5))

        # Reset button
        self.reset_button = ttk.Button(
            action_frame, text="Reset", command=self._on_reset
        )
        self.reset_button.pack(side=tk.LEFT)

    def _create_status_section(self, parent: ttk.Frame) -> None:
        """
        Create the status display section.

        Args:
            parent: The parent frame.
        """
        status_frame = ttk.Frame(parent)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)

        ttk.Label(status_frame, text="Status:", style="Status.TLabel").pack(
            side=tk.LEFT
        )
        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(
            status_frame, textvariable=self.status_var, style="Status.TLabel"
        ).pack(side=tk.LEFT, padx=(5, 0))

    def _center_window(self) -> None:
        """Center the window on the screen."""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def _on_open_pdf(self) -> None:
        """Handle the Open PDF button click."""
        # Open file dialog
        file_path = filedialog.askopenfilename(
            title="Select PDF File",
            filetypes=[("PDF Files", "*.pdf"), ("All Files", "*.*")],
        )

        if not file_path:
            return

        # Load the PDF
        success, message = self.pdf_handler.load_pdf(file_path)

        if success:
            # Update UI
            self.file_path_var.set(file_path)
            self.file_name_var.set(self.pdf_handler.file_name or "-")
            self.total_pages_var.set(str(self.pdf_handler.total_pages))
            self.file_size_var.set(self.pdf_handler.file_size_formatted)
            self.status_var.set("PDF loaded successfully")

            # Enable buttons
            self.remove_button.config(state="normal")
            self.page_entry.config(state="normal")

            # Clear previous input
            self.page_entry.delete(0, tk.END)
            self.page_feedback_var.set("")
            self.save_button.config(state="disabled")
        else:
            # Show error
            messagebox.showerror("Error", message)
            self.status_var.set("Failed to load PDF")

    def _on_page_entry_change(self, event=None) -> None:
        """Handle changes to the page entry field."""
        if not self.pdf_handler.is_loaded:
            return

        input_text = self.page_entry.get().strip()

        if not input_text:
            self.page_feedback_var.set("")
            return

        try:
            pages = parse_page_numbers(input_text)
            valid_pages, invalid_pages = self._validate_pages(pages)

            if invalid_pages:
                self.page_feedback_var.set(
                    f"Warning: Page(s) {sorted(invalid_pages)} are out of range"
                )
            else:
                self.page_feedback_var.set(
                    f"{len(valid_pages)} page(s) selected for removal"
                )
        except PageParseError as e:
            self.page_feedback_var.set(f"Error: {str(e)}")

    def _validate_pages(self, pages: set) -> tuple:
        """
        Validate page numbers against the loaded PDF.

        Args:
            pages: Set of page numbers to validate.

        Returns:
            Tuple of (valid_pages, invalid_pages).
        """
        from utils.page_parser import validate_page_numbers

        return validate_page_numbers(pages, self.pdf_handler.total_pages)

    def _on_remove_pages(self) -> None:
        """Handle the Remove Pages button click."""
        if not self.pdf_handler.is_loaded:
            messagebox.showwarning("Warning", "Please open a PDF file first")
            return

        input_text = self.page_entry.get().strip()

        if not input_text:
            messagebox.showwarning("Warning", "Please enter page numbers to remove")
            return

        try:
            pages = parse_page_numbers(input_text)

            if not pages:
                messagebox.showwarning("Warning", "No valid page numbers entered")
                return

            # Validate pages
            valid_pages, invalid_pages = self._validate_pages(pages)

            if invalid_pages:
                messagebox.showerror(
                    "Error",
                    f"Page(s) {sorted(invalid_pages)} do not exist. "
                    f"PDF has {self.pdf_handler.total_pages} pages.",
                )
                return

            # Confirm removal
            from utils.page_parser import format_page_list

            page_list_str = format_page_list(valid_pages)
            confirm = messagebox.askyesno(
                "Confirm Removal",
                f"Remove the following page(s)?\n\n{page_list_str}\n\n"
                f"This will remove {len(valid_pages)} page(s), "
                f"leaving {self.pdf_handler.total_pages - len(valid_pages)} page(s).",
            )

            if not confirm:
                return

            # Remove pages
            success, message = self.pdf_handler.remove_pages(valid_pages)

            if success:
                self.status_var.set(message)
                self.save_button.config(state="normal")
                messagebox.showinfo("Success", message)
            else:
                messagebox.showerror("Error", message)
                self.status_var.set("Failed to remove pages")

        except PageParseError as e:
            messagebox.showerror("Invalid Input", str(e))

    def _on_save_pdf(self) -> None:
        """Handle the Save As button click."""
        if not self.pdf_handler.is_loaded:
            messagebox.showwarning("Warning", "No PDF file loaded")
            return

        # Open save dialog
        default_name = self.pdf_handler.get_output_filename()
        output_path = filedialog.asksaveasfilename(
            title="Save Modified PDF",
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf"), ("All Files", "*.*")],
            initialfile=default_name,
        )

        if not output_path:
            return

        # Save the PDF
        success, message = self.pdf_handler.save_pdf(output_path)

        if success:
            self.status_var.set("PDF saved successfully")
            messagebox.showinfo("Success", message)
        else:
            messagebox.showerror("Error", message)
            self.status_var.set("Failed to save PDF")

    def _on_reset(self) -> None:
        """Handle the Reset button click."""
        # Reset the PDF handler
        self.pdf_handler.reset()

        # Reset UI
        self.file_path_var.set("No file selected")
        self.file_name_var.set("-")
        self.total_pages_var.set("-")
        self.file_size_var.set("-")
        self.page_entry.delete(0, tk.END)
        self.page_feedback_var.set("")
        self.status_var.set("Ready")

        # Disable buttons
        self.remove_button.config(state="disabled")
        self.save_button.config(state="disabled")


def create_app() -> PDFPageRemoverApp:
    """
    Create and return the application instance.

    Returns:
        The PDFPageRemoverApp instance.
    """
    root = tk.Tk()
    app = PDFPageRemoverApp(root)
    return app


def run_app() -> None:
    """Create and run the application."""
    root = tk.Tk()
    app = PDFPageRemoverApp(root)
    root.mainloop()


if __name__ == "__main__":
    run_app()
