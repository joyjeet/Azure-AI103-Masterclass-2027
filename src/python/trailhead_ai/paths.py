"""Shared paths to the fictional sample data."""
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
DATA = REPO / "data"
DOCS = DATA / "docs"
CATALOG = DATA / "catalog.json"
