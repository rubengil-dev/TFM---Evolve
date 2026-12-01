"""Names a Spanish lab gives to each biomarker, and words that mean it is something else.

- Words dropped or rewritten before comparing, and sample prefixes
- LAB_NAMES: biomarkers of the model
- PARSER_NAMES: biomarkers the parser needs to work out others
- NOT_BLOOD: words of urine, stool and other fluids
- BLOOD_SECTIONS: words of a section title of blood values
"""

# Words dropped before comparing: they never change what the value is
STOP_WORDS = ["de", "del", "la", "el", "los", "las", "y", "en", "a", "al"]
NOISE_WORDS = [
    "suero", "serico", "serica", "plasma", "plasmatico", "plasmatica", "sangre", "venosa",
    "basal", "ayunas", "recuento", "numero", "n", "valor", "absoluto", "absolutos", "abs", "total", "totales",
    "pl", "edta",  # "Glucosa, Suero/Pl", "sangre EDTA"
]
# Short forms rewritten before comparing: lab word → word in the list
ALIASES = {
    "hb":   "hemoglobina",
    "hgb":  "hemoglobina",
    "vit":  "vitamina",
    "ac":   "acido",
    "conc": "concentracion",
}
GREEK = {"γ": "gamma", "μ": "micro"}  # "γ-GT", "μalbúmina"
# Sample written before the name, as some public hospitals do ("S-Glucosa", "U-Albúmina/creatinina")
SAMPLE_PREFIXES = {
    "s":   "",       # serum
    "p":   "",       # plasma
    "b":   "",       # whole blood
    "sg":  "",       # blood
    "srm": "",       # serum
    "u":   "orina",  # urine
}

# fmt: off
LAB_NAMES = {
    # variable               names it can have                                                      not if the name has

    # Blood count
    "hemoglobin":           (["hemoglobina"],
                             ["a1c", "glicada", "glicosilada", "hba1c", "corpuscular", "media", "fetal", "a2", "libre"]),
    "erythrocytes":         (["hematíes", "eritrocitos", "glóbulos rojos", "rbc"],
                             ["nucleados", "eritroblastos", "distribución", "ancho"]),
    "mchc":                 (["concentración hemoglobina corpuscular media", "concentración media hemoglobina corpuscular",
                              "concentración corpuscular media hemoglobina", "concentración hemoglobina corpuscular",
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
    "glucose":              (["glucosa", "glucemia", "gluc", "glu", "glc", "azúcar"],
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
                              "colesterol alta densidad", "colesterol lipoproteínas alta densidad", "colesterol unido lipoproteínas alta densidad",
                              "lipoproteínas alta densidad"],
                             ["ldl", "vldl", "no", "cociente", "índice", "ratio", "riesgo", "aterogénico",
                              "aterogenicidad", "subfracciones", "hdl2", "hdl3"]),
    "ast":                  (["ast", "got", "asat", "sgot", "got ast", "ast got", "asat got", "got asat", "aspartato aminotransferasa", "aspartato amino transferasa", "aspartato transaminasa",
                              "transaminasa got", "transaminasa ast", "transaminasa oxalacética",
                              "transaminasa glutámico oxalacética", "glutámico oxalacética transaminasa"],
                             ["cociente", "índice", "ratio", "alt", "gpt", "alat"]),
    "alt":                  (["alt", "gpt", "alat", "sgpt", "gpt alt", "alt gpt", "alat gpt", "gpt alat", "alanina aminotransferasa", "alanina amino transferasa", "alanina transaminasa",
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
                              "ratio", "creatinina", "globulina", "glicada", "calcio"]),
    "vitamin_d":            (["vitamina d", "25 hidroxivitamina d", "25 hidroxi vitamina d",
                              "vitamina d 25 hidroxi", "vitamina d 25 oh", "25 oh vitamina d", "25 oh d",
                              "25 ohd", "calcidiol", "vitamina d2 d3", "25 oh vitamina d2 d3"],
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

    # Support values: not in the model, used to work out a missing one (app/pdf_reader/estimate_missing.py)
    "hematocrit":           (["hematocrito", "hto", "hcto", "hct"],
                             []),
    "mcv":                  (["volumen corpuscular medio", "vcm", "mcv"],
                             ["plaquetar", "plaquetario", "vpm"]),
    "mch":                  (["hemoglobina corpuscular media", "hcm", "mch"],
                             ["concentracion"]),
    "total_cholesterol":    (["colesterol", "col", "colesterolemia"],
                             ["hdl", "ldl", "vldl", "no", "cociente", "índice", "ratio", "riesgo"]),
    "non_hdl":              (["colesterol no hdl", "no hdl", "col no hdl"],
                             ["cociente", "índice", "ratio"]),
    "total_protein":        (["proteínas", "proteína", "prot totales", "proteinemia"],
                             ["c", "reactiva", "pcr", "electroforesis", "fijadora", "cociente"]),
    "globulin":             (["globulinas", "globulina"],
                             ["alfa", "beta", "gamma", "a1", "a2", "fijadora", "tiroxina", "sexual", "shbg",
                              "inmunoglobulina", "cociente", "albúmina"]),

    # Values to work out others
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
    "uroanálisis", "urianálisis", "urocultivo", "coprocultivo", "parásitos",
]

# Words of a section title of blood values: after one of these, the values are read again (a fluid section ends)
BLOOD_SECTIONS = [
    "hematologia", "hemograma", "hematimetria", "hemostasia", "coagulacion", "eritropatologia", "leucocitaria",
    "bioquimica", "quimica", "suero", "sangre", "plasma", "perfil", "metabolismo", "lipidico", "lipidos",
    "lipidograma", "enzimas", "iones", "electrolitos", "proteinas", "hierro", "vitaminas", "hormonas", "hormonal",
    "tiroideo", "tiroidea", "inmunologia", "serologia", "marcadores", "renal", "hepatico", "hepatica",
    "inmunoquimica", "endocrinologia", "endocrino", "gasometria", "proteinograma", "oligoelementos", "tumorales",
    "farmacos", "minerales",
]
