"""Settings of the PDF reader: files it accepts and how it rebuilds their tables (distances in points)."""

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
RANGE_CELLS = 2          # at most this many numbers between a value and its unit (SERMAS: low and high)

# Scans
MIN_TEXT_CHARS = 100

# Section titles: one cell, no digits and at most this many words
MAX_TITLE_WORDS = 8

# White cells: a count matches its % if it is % × leukocytes / 100, give or take this share
PERCENT_MATCH = 0.1

# Patient: labels before the age, the dates and the sex (regular expressions on plain words, see plain_words)
AGE_LABEL = r"edad"
BIRTH_LABEL = r"nacimiento|f(echa)? nac|fnac|nacido|nacida"
ANALYSIS_LABELS = [  # by priority: the day the blood was taken first
    r"extraccion|toma|obtencion|recogida",
    r"registro|recepcion|entrada",
    r"fecha(?! (de )?(nacimiento|nac|emision|edicion|impresion|informe|validacion|salida))",
]
SEX_LABEL = r"sexo|genero"
SEX_VALUES = {
    "hombre": "male", "varon": "male", "masculino": "male", "h": "male", "v": "male",
    "mujer": "female", "femenino": "female", "f": "female",
}  # "m" left out: "mujer" or "masculino"
MONTHS = {  # first three letters of each month
    "ene": 1, "feb": 2, "mar": 3, "abr": 4, "may": 5, "jun": 6,
    "jul": 7, "ago": 8, "sep": 9, "set": 9, "oct": 10, "nov": 11, "dic": 12,
}
