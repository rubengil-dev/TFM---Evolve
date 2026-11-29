"""Made-up blood test shared by the tests: its values, and the same values written as a PDF.

- LAB_VALUES: every Routine value of a made-up person, in model units
- blood_test_pdf: values (and age, sex) → PDF laid out as a Spanish lab does
"""

# Imports
import pymupdf

# fmt: off
LAB_VALUES = {
    "hemoglobin":    15.0,
    "erythrocytes":  5.0,
    "mchc":          34.0,
    "neutrophils":   4.0,
    "lymphocytes":   2.0,
    "monocytes":     0.5,
    "glucose":       98,
    "creatinine":    1.0,
    "urea":          35,
    "uric_acid":     6.0,
    "hdl":           48,
    "ast":           24,
    "alt":           28,
    "sodium":        140,
    "potassium":     4.3,
}

# How a lab writes each value: name and unit
LAB_ROWS = {
    "hemoglobin":           ("Hemoglobina",          "g/dL"),
    "erythrocytes":         ("Hematíes",             "x10^6/µL"),
    "mchc":                 ("CHCM",                 "g/dL"),
    "neutrophils":          ("Neutrófilos",          "x10^3/µL"),
    "lymphocytes":          ("Linfocitos",           "x10^3/µL"),
    "monocytes":            ("Monocitos",            "x10^3/µL"),
    "glucose":              ("Glucosa",              "mg/dL"),
    "creatinine":           ("Creatinina",           "mg/dL"),
    "urea":                 ("Urea",                 "mg/dL"),
    "uric_acid":            ("Ácido úrico",          "mg/dL"),
    "hdl":                  ("Colesterol HDL",       "mg/dL"),
    "ast":                  ("GOT (AST)",            "U/L"),
    "alt":                  ("GPT (ALT)",            "U/L"),
    "sodium":               ("Sodio",                "mmol/L"),
    "potassium":            ("Potasio",              "mmol/L"),
    "ggt":                  ("GGT",                  "U/L"),
    "alkaline_phosphatase": ("Fosfatasa alcalina",   "U/L"),
    "albumin":              ("Albúmina",             "g/dL"),
    "vitamin_d":            ("Vitamina D 25-OH",     "ng/mL"),
    "chloride":             ("Cloro",                "mmol/L"),
    "phosphorus":           ("Fósforo",              "mg/dL"),
    "ldh":                  ("LDH",                  "U/L"),
    "urine_acr":            ("Cociente albúmina/creatinina", "mg/g"),
}
# fmt: on


def blood_test_pdf(
    lab_values: dict[str, float] | None = None, age: int | None = 45, sex: str | None = None, birth: str | None = None
) -> bytes:
    """Values, age and sex → PDF of a blood test, one row per value: name, value and unit.

    Args:
        lab_values: Values in model units (LAB_VALUES if None); a value can be a text, e.g. "<5".
        age: Age written in the PDF, or None.
        sex: "Mujer", "Hombre"… written in the PDF, or None.
        birth: Birth date written in the PDF, e.g. "15/06/1980", or None.

    Returns:
        Content of the PDF.
    """
    lab_values = LAB_VALUES if lab_values is None else lab_values
    lines = ["Laboratorio de análisis clínicos de ejemplo", "Fecha de extracción: 10/01/2025"]
    lines += [f"Edad: {age} años"] if age is not None else []
    lines += [f"Sexo: {sex}"] if sex else []
    lines += [f"Fecha de nacimiento: {birth}"] if birth else []
    document = pymupdf.open()
    page = document.new_page()
    for place, line in enumerate([*lines, "BIOQUÍMICA"]):
        page.insert_text((40, 60 + 15 * place), line, fontsize=10)
    for place, (variable, value) in enumerate(lab_values.items()):
        name, unit = LAB_ROWS[variable]
        baseline = 60 + 15 * (len(lines) + 2 + place)
        page.insert_text((40, baseline), name, fontsize=10)
        page.insert_text((300, baseline), str(value), fontsize=10)
        page.insert_text((380, baseline), unit, fontsize=10)
    return document.tobytes()
