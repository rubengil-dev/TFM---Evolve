"""How a PDF is accepted and how its text is put back into the rows of its tables.

- File: largest size and how to recognize a PDF
- Rows: pieces of text whose baselines are this close are on the same row
- Superscripts: digits smaller and higher than the text before them, and right after it
- Cells: pieces further apart than this are different columns
- Scans: least text a PDF must have to be read

Distances in points (1/72 inch), as PyMuPDF gives them.
"""

# File
MAX_PDF_MB = 10
PDF_MARK = b"%PDF-"
PDF_MARK_WITHIN = 1024   # bytes

# Rows
ROW_TOLERANCE = 4.0      # Unilabs: value and unit 1.3 apart; Boadilla: value and range 2.6 apart

# Superscripts ("10" + "3" → "10^3")
SUPERSCRIPT_SHRINK = 0.9 # at most this share of the size of the text before
SUPERSCRIPT_RISE = 2.5   # baseline at least this much higher (Boadilla: 3.9; Unilabs units, not superscripts: 1.3)
SUPERSCRIPT_NEAR = 2.0   # at most this far after the text before

# Cells
WORD_GAP = 1.0           # closer than this: same word ("10^3" + "/µL")
CELL_GAP = 6.0           # further than this: another cell (a space is ~2.8 at size 10)
CELL_SPACES = r"\s{2,}"  # two spaces or more inside a piece: also another cell ("5.97  10")

# Scans
MIN_TEXT_CHARS = 100
