#!/usr/bin/env python3
"""
PDF Page Remover - Entry Point

A desktop application for removing specific pages from PDF files.
Provides a graphical user interface for selecting PDF files,
specifying pages to remove, and generating a new PDF without
the selected pages.

Usage:
    python main.py
"""

import sys
import tkinter as tk
from tkinter import messagebox

# Ensure the package modules can be imported
sys.path.insert(0, ".")

from gui.main_window import PDFPageRemoverApp


def check_dependencies() -> bool:
    """
    Check if all required dependencies are installed.

    Returns:
        True if all dependencies are available, False otherwise.
    """
    try:
        import pypdf

        return True
    except ImportError:
        return False


def main() -> None:
    """
    Main entry point for the PDF Page Remover application.

    Initializes the Tkinter root window and starts the application.
    """
    # Check dependencies
    if not check_dependencies():
        root = tk.Tk()
        root.withdraw()  # Hide the main window
        messagebox.showerror(
            "Missing Dependency",
            "The 'pypdf' package is required but not installed.\n\n"
            "Please install it using:\n"
            "pip install pypdf>=4.0.0\n\n"
            "Or install all requirements:\n"
            "pip install -r requirements.txt",
        )
        sys.exit(1)

    # Create and run the application
    root = tk.Tk()

    # Set application icon (optional, may not work on all platforms)
    try:
        root.iconbitmap(default="")
    except tk.TclError:
        pass  # Icon not available, continue without it

    # Create the application
    app = PDFPageRemoverApp(root)

    # Start the main event loop
    root.mainloop()


if __name__ == "__main__":
    main()
