"""Slot machine odds from reel strips, virtual stops and a paytable."""
from .model import Machine, load_machine
from .engine import analyze, Report
from .par import par_rows, write_par_csv

__all__ = ["Machine", "load_machine", "analyze", "Report", "par_rows", "write_par_csv"]
__version__ = "0.1.0"
