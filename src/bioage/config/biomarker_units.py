"""Units a Spanish lab gives to each biomarker, and the factor to the unit of the model.

- UNIT_REWRITES: spellings of one unit → one form ("10³/µL", "103/µl", "·10^3/µl" → "10^3/ul")
- LAB_UNITS: biomarker → unit of the model, and lab unit → factor (lab value × factor = model value)
- UREA_PER_UREA_NITROGEN: urea from urea nitrogen
"""

# Rewrites in order: (pattern, replacement), on a unit already lowercase and without spaces
UNIT_REWRITES = [
    (r"\.",                             ""),        # "mg/g creat."
    (r"[µμ]",                           "u"),       # micro
    (r"mc(?=[gl])",                     "u"),       # "mcg", "mcl"
    (r"^[x*×·⋅]",                       ""),        # "x10^3/ul", "·10^3/ul"
    (r"\\s\\",                          "^"),       # "10\S\6/ul": HL7 code of a superscript
    (r"10(e\+?|\*\*?)(\d+)",            r"10^\2"),  # "10e3", "10e+3", "10*3" (UCUM), "10**3"
    (r"^10(3|6|9|12)(?=/|u?l$)",        r"10^\1"),  # "103/ul": the superscript was lost
    (r"^(10\^\d+)(u?l)$",               r"\1/\2"),  # "x 10³ µl": no slash
    (r"millones|mill",                  "10^6"),
    (r"miles|mil",                      "10^3"),
    (r"(celulas|cells|cels|cel)(?=/)",  ""),        # "10^3cel/ul"
    (r"mm\^?3",                         "ul"),      # 1 mm3 = 1 µL
    (r"ui|iu",                          "u"),       # international units
    (r"meq",                            "mmol"),    # only the monovalent ions are read in mEq
    (r"(creatinina|creat|cr)$",         ""),        # "mg/g creat"
    (r"a\d+o?c$",                       ""),        # "U/L a 37 ºC": temperature of the enzymes
]

# fmt: off
LAB_UNITS = {
    # variable               unit of the model   lab unit → factor

    # Blood count
    "leukocytes":           ("10^3/uL",         {"10^3/ul": 1, "10^9/l": 1, "/ul": 0.001, "k/ul": 1}),
    "neutrophils":          ("10^3/uL",         {"10^3/ul": 1, "10^9/l": 1, "/ul": 0.001, "k/ul": 1}),
    "lymphocytes":          ("10^3/uL",         {"10^3/ul": 1, "10^9/l": 1, "/ul": 0.001, "k/ul": 1}),
    "monocytes":            ("10^3/uL",         {"10^3/ul": 1, "10^9/l": 1, "/ul": 0.001, "k/ul": 1}),
    "erythrocytes":         ("10^6/uL",         {"10^6/ul": 1, "10^12/l": 1, "/ul": 1e-6, "m/ul": 1}),
        # PMhemoglobin  = 16 114 g/mol (one chain)
    "hemoglobin":           ("g/dL",            {"g/dl": 1, "g/l": 0.1, "mmol/l": 1.6114}),
        # PMhemoglobin  = 16 114 g/mol (one chain)
    "mchc":                 ("g/dL",            {"g/dl": 1, "g/l": 0.1, "%": 1, "mmol/l": 1.6114}),

    # Biochemistry

        # Enzymes: 1 µkat/L = 60 U/L (no molar mass)
    "ast":                  ("U/L",             {"u/l": 1, "ukat/l": 60, "mu/ml": 1}),
    "alt":                  ("U/L",             {"u/l": 1, "ukat/l": 60, "mu/ml": 1}),
    "sodium":               ("mmol/L",          {"mmol/l": 1}),
    "potassium":            ("mmol/L",          {"mmol/l": 1}),

        # PMglucose     = 180.16 g/mol
    "glucose":              ("mg/dL",           {"mg/dl": 1, "mmol/l": 18.016, "g/l": 100}),

        # PMcreatinine  = 113.12 g/mol
    "creatinine":           ("mg/dL",           {"mg/dl": 1, "umol/l": 1 / 88.42, "mmol/l": 1000 / 88.42, "mg/l": 0.1}),

        # PMurea        = 60.06  g/mol
    "urea":                 ("mg/dL",           {"mg/dl": 1, "mmol/l": 6.006, "g/l": 100}),

        # PMureaN       = 28.01  g/mol
    "urea_nitrogen":        ("mg/dL",           {"mg/dl": 1, "mmol/l": 2.801}),

        # PMuricA       = 168.11 g/mol
    "uric_acid":            ("mg/dL",           {"mg/dl": 1, "umol/l": 1 / 59.48, "mmol/l": 1000 / 59.48, "mg/l": 0.1}),

        # PMcholesterol = 386.65 g/mol
    "hdl":                  ("mg/dL",           {"mg/dl": 1, "mmol/l": 38.67, "g/l": 100}),

    # Extras
    "chloride":             ("mmol/L",          {"mmol/l": 1}),
        # PMcreatinine  = 113.12 g/mol
    "urine_acr":            ("mg/g",            {"mg/g": 1, "ug/mg": 1, "mg/mmol": 8.84}),
    "ggt":                  ("U/L",             {"u/l": 1, "ukat/l": 60, "mu/ml": 1}),
    "alkaline_phosphatase": ("U/L",             {"u/l": 1, "ukat/l": 60, "mu/ml": 1}),
    "ldh":                  ("U/L",             {"u/l": 1, "ukat/l": 60, "mu/ml": 1}),
    "albumin":              ("g/dL",            {"g/dl": 1, "g/l": 0.1}),
        # PMvitD3       = 400.64 g/mol (almost all of the total)
    "vitamin_d":            ("ng/mL",           {"ng/ml": 1, "ug/l": 1, "nmol/l": 0.4006}),

        # PMvitD3       = 400.64 g/mol
    "vitamin_d3":           ("ng/mL",           {"ng/ml": 1, "ug/l": 1, "nmol/l": 0.4006}),

        # PMvitD2       = 412.66 g/mol
    "vitamin_d2":           ("ng/mL",           {"ng/ml": 1, "ug/l": 1, "nmol/l": 0.4127}),

        # PMphosphorus  = 30.97  g/mol
    "phosphorus":           ("mg/dL",           {"mg/dl": 1, "mmol/l": 3.097, "mg/l": 0.1}),

    # Support values (not in the model)
    "hematocrit":           ("%",               {"%": 1, "l/l": 100}),
    "mcv":                  ("fL",              {"fl": 1, "um3": 1}),
    "mch":                  ("pg",              {"pg": 1}),
        # PMcholesterol = 386.65 g/mol
    "total_cholesterol":    ("mg/dL",           {"mg/dl": 1, "mmol/l": 38.67, "g/l": 100}),
    "non_hdl":              ("mg/dL",           {"mg/dl": 1, "mmol/l": 38.67, "g/l": 100}),
    "total_protein":        ("g/dL",            {"g/dl": 1, "g/l": 0.1}),
    "globulin":             ("g/dL",            {"g/dl": 1, "g/l": 0.1}),
}
# fmt: on

# Urea from urea nitrogen (BUN), both in mg/dL: a molecule of urea (60.06 g/mol) has two nitrogens (28.01 g/mol)
UREA_PER_UREA_NITROGEN = 60.06 / 28.01
