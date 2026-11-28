"""Names a Spanish lab gives to each value the app reads, and the words that rule a name out.

- How names are compared: what the matcher drops or rewrites before comparing
- LAB_NAMES: each variable of the model → names it can have and words that mean it is something else
- PARSER_NAMES: values the model does not use but the parser needs to work out others
  (leukocytes: % → absolute; urea nitrogen: urea if missing; vitamin D3 + D2: vitamin D if the total is missing)
- NOT_BLOOD: words of a name that is not a blood value (all variables but urine_acr)

How a name matches (the matcher, app/pdf_names.py):
- Lowercase, no accents, no punctuation; noise and stop words out; Greek letters spelled out
  (accents go with Unicode NFKD, which also turns the micro sign µ into the Greek mu μ).
- A name of one word must be exactly in the list: short forms ("neut", "crea") are listed one by one,
  because the start of a word can be something else ("calc" for calcium is also the start of "calcidiol").
- A name of several words: same number of words, and each word of the lab is the start of the word in the list
  ("concentr hb corpuscular media" → "concentración hemoglobina corpuscular media", with "hb" an alias).
- A name in brackets is tried on its own too: "ASAT (GOT)" → "asat" and "got".
- A word of the "not if" list anywhere in the name rules that variable out, before anything else.
- A name that matches two variables matches none: better missing than wrong.
"""

# Words dropped before comparing: they never change what the value is
STOP_WORDS = ["de", "del", "la", "el", "los", "las", "y", "en", "a", "al"]
NOISE_WORDS = [
    "suero", "serico", "serica", "plasma", "plasmatico", "plasmatica", "sangre", "venosa",
    "basal", "ayunas", "recuento", "numero", "n", "valor", "absoluto", "absolutos", "abs",
]
# Short forms rewritten before comparing: (lab word, word in the list)
ALIASES = [
    ("hb",   "hemoglobina"),
    ("hgb",  "hemoglobina"),
    ("vit",  "vitamina"),
    ("ac",   "acido"),
    ("conc", "concentracion"),
]
GREEK = [("γ", "gamma"), ("μ", "micro")]  # "γ-GT", "μalbúmina"

# fmt: off
LAB_NAMES = {
    # variable               names it can have                                                      not if the name has

    # Blood count
    "hemoglobin":           (["hemoglobina", "hb", "hgb"],
                             ["a1c", "glicada", "glicosilada", "hba1c", "corpuscular", "media", "fetal", "a2", "libre"]),
    "erythrocytes":         (["hematíes", "eritrocitos", "glóbulos rojos", "rbc"],
                             ["nucleados", "eritroblastos", "distribución", "ancho"]),
    "mchc":                 (["concentración hemoglobina corpuscular media", "concentración media hemoglobina corpuscular",
                              "concentración corpuscular media hemoglobina",
                              "chcm", "cmhc", "ccmh", "mchc"],
                             []),
    "neutrophils":          (["neutrófilos", "segmentados", "neutrófilos segmentados", "polimorfonucleares",
                              "polimorfonucleares neutrófilos", "granulocitos neutrófilos", "neu", "neut", "neutro", "pmn"],
                             ["banda", "bandas", "cayado", "cayados", "inmaduros", "linfocitos", "cociente", "índice"]),
    "lymphocytes":          (["linfocitos", "linf", "linfo", "lin", "lym", "ly"],
                             ["atípicos", "reactivos", "activados", "variantes", "cd3", "cd4", "cd8", "cd19", "cd56",
                              "subpoblaciones", "neutrófilos", "cociente", "índice"]),
    "monocytes":            (["monocitos", "mono", "mon", "mo"],
                             []),

    # Biochemistry
    "glucose":              (["glucosa", "glucemia", "glu", "glc", "azúcar"],
                             ["postprandial", "post", "sobrecarga", "curva", "minutos", "min", "120", "60", "90", "180",
                              "capilar", "fosfato", "deshidrogenasa", "g6pd", "insulina", "homa"]),
    "creatinine":           (["creatinina", "crea", "creat", "cr"],
                             ["aclaramiento", "cociente", "índice", "ratio", "albúmina", "microalbúmina", "proteínas",
                              "filtrado", "fg", "egfr", "tfg", "quinasa", "cinasa", "kinasa", "ck", "cpk", "24", "h"]),
    "urea":                 (["urea", "uremia"],
                             ["nitrógeno", "bun", "aclaramiento", "cociente", "24", "h"]),
    "uric_acid":            (["ácido úrico", "urato", "uratos", "uricemia", "úrico", "ua"],
                             ["24", "h"]),
    "hdl":                  (["colesterol hdl", "hdl colesterol", "hdl", "chdl", "hdlc",
                              "colesterol alta densidad", "colesterol lipoproteínas alta densidad",
                              "lipoproteínas alta densidad"],
                             ["ldl", "vldl", "no", "total", "cociente", "índice", "ratio", "riesgo", "aterogénico",
                              "aterogenicidad", "subfracciones", "hdl2", "hdl3"]),
    "ast":                  (["ast", "got", "asat", "sgot", "aspartato aminotransferasa", "aspartato transaminasa",
                              "transaminasa got", "transaminasa ast", "transaminasa oxalacética",
                              "transaminasa glutámico oxalacética", "glutámico oxalacética transaminasa"],
                             ["cociente", "índice", "ratio", "alt", "gpt", "alat"]),
    "alt":                  (["alt", "gpt", "alat", "sgpt", "alanina aminotransferasa", "alanina transaminasa",
                              "transaminasa gpt", "transaminasa alt", "transaminasa pirúvica",
                              "transaminasa glutámico pirúvica", "glutámico pirúvica transaminasa"],
                             ["cociente", "índice", "ratio", "ast", "got", "asat"]),
    "sodium":               (["sodio", "na", "natremia"],
                             []),
    "potassium":            (["potasio", "k", "kaliemia", "potasemia"],
                             []),

    # Extras
    "ggt":                  (["ggt", "ggtp", "gamma gt", "gammagt", "gamma glutamil transferasa", "gamma glutamiltransferasa",
                              "gamma glutamil transpeptidasa", "gamma glutamiltranspeptidasa", "glutamil transferasa"],
                             []),
    "alkaline_phosphatase": (["fosfatasa alcalina", "fosfatasas alcalinas", "fa", "falc", "fal", "alp", "fosf alcalina"],
                             ["ósea", "osea", "isoenzimas", "isoenzima", "leucocitaria", "placentaria", "ácida"]),
    "albumin":              (["albúmina", "alb"],
                             ["micro", "microalbúmina", "microalbuminuria", "pre", "prealbúmina", "cociente", "índice",
                              "ratio", "creatinina", "globulina", "glicada"]),
    "vitamin_d":            (["vitamina d", "vitamina d total", "25 hidroxivitamina d", "25 hidroxi vitamina d",
                              "vitamina d 25 hidroxi", "vitamina d 25 oh", "25 oh vitamina d", "25 oh d",
                              "25 ohd", "25 oh d total", "calcidiol", "vitamina d2 d3", "25 oh vitamina d2 d3"],
                             ["1", "dihidroxi", "dihidroxivitamina", "calcitriol", "24", "ergocalciferol"]),
    "chloride":             (["cloro", "cloruro", "cloruros", "cl", "cloremia"],
                             []),
    "phosphorus":           (["fósforo", "fosfato", "fosfatos", "fósforo inorgánico", "fosfato inorgánico", "p",
                              "fosfatemia", "fosforemia"],
                             ["glucosa", "piridoxal", "deshidrogenasa", "creatina", "cociente", "reabsorción", "tubular"]),
    "ldh":                  (["ldh", "ld", "lactato deshidrogenasa", "láctico deshidrogenasa", "deshidrogenasa láctica",
                              "lactodeshidrogenasa", "láctico deshidrogenasa ldh"],
                             ["isoenzimas", "isoenzima", "líquido", "pleural", "ascítico"]),
    "urine_acr":            (["cociente albúmina creatinina", "índice albúmina creatinina", "ratio albúmina creatinina",
                              "cociente microalbúmina creatinina", "índice microalbúmina creatinina",
                              "cociente microalbuminuria creatinina", "microalbuminuria creatinina",
                              "albúmina creatinina", "microalbúmina creatinina", "acr", "cac", "alb crea", "alb creat"],
                             ["proteínas", "proteína"]),
}

# Not in any model, but the parser needs them
PARSER_NAMES = {
    # name                   names it can have                                                      not if the name has
    "leukocytes":           (["leucocitos", "glóbulos blancos", "wbc", "leu", "leuc"],
                             ["esterasa"]),
    "vitamin_d3":           (["vitamina d3", "25 oh vitamina d3", "vitamina d3 25 oh", "25 hidroxivitamina d3",
                              "25 hidroxi vitamina d3", "25 oh d3", "colecalciferol", "25 oh colecalciferol",
                              "25 hidroxicolecalciferol"],
                             ["1", "dihidroxi", "calcitriol", "24", "d2", "ergocalciferol"]),
    "vitamin_d2":           (["vitamina d2", "25 oh vitamina d2", "vitamina d2 25 oh", "25 hidroxivitamina d2",
                              "25 hidroxi vitamina d2", "25 oh d2", "ergocalciferol", "25 oh ergocalciferol",
                              "25 hidroxiergocalciferol"],
                             ["1", "dihidroxi", "calcitriol", "24", "d3", "colecalciferol"]),
    "urea_nitrogen":        (["nitrógeno ureico", "bun", "nitrógeno urea", "urea nitrógeno"],
                             ["cociente", "índice", "ratio", "creatinina", "24", "h"]),
}
# fmt: on

# Words of a name that is not a blood value: urine, stool and other fluids (urine_acr is the only urine value)
NOT_BLOOD = [
    "orina", "urinario", "urinaria", "uri", "sedimento", "micción", "heces", "fecal", "lcr", "cefalorraquídeo",
    "líquido", "pleural", "ascítico", "sinovial", "peritoneal", "semen", "seminal", "saliva", "sudor",
]
