"""Entry point for Vercel, which looks for the web server from the repo root and not inside src/."""

import sys
from pathlib import Path

# The package from this folder, before any installed copy: paths.py finds its models/ from where its file is
sys.path.insert(0, str(Path(__file__).parent / "src"))

from bioage.app.api import app  # noqa: E402

__all__ = ["app"]
