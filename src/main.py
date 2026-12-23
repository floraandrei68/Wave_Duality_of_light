"""Application entrypoint for the Double-Slit Experiment 2D Simulation."""

from __future__ import annotations
import tkinter as tk
from src.gui.main_window import MainWindow


def main() -> None:
    """Launches the Tkinter desktop application."""
    root = tk.Tk()
    MainWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
