"""Tests: App - Name of a lab value → variable.

- Names of real Spanish blood tests (real PDFs and common variants) → their variable, one test per variable;
  the ones that fail are listed together
- Names of other tests, of other fluids, of ratios and of near look-alikes → None, one test per kind
- Case, accents, punctuation, brackets, accreditation marks and sample prefixes do not matter
- Short forms of one word only match if listed; several words match by the start of each
- A name that points to two variables matches none
"""

# Imports
import pytest

from bioage.app.pdf_reader.standardize_names import match_name, normalize

# fmt: off
MATCHES = {
    "hemoglobin": [
        "Hemoglobina", "Hemoglobina (A)", "HEMOGLOBINA", "Hb", "HGB", "Hemoglobina en sangre", "B-Hemoglobina",
        "Hemoglobina total", "Hb (Hemoglobina)",
        "Hemoglobina:",
    ],
    "erythrocytes": [
        "Hematíes", "Hematíes (A)", "Hematies", "HEMATIES", "Eritrocitos", "Glóbulos rojos", "Recuento de hematíes",
        "Recuento de eritrocitos", "RBC", "Hematíes (RBC)", "Nº de hematíes",
        "Numero total hematíes", "Hematíes:",
    ],
    "mchc": [
        "CHCM", "CMHC (A)", "CCMH", "MCHC", "C.H.C.M", "Concentr. Hb corpuscular media",
        "Concentración de hemoglobina corpuscular media", "Concentración media de hemoglobina corpuscular",
        "Conc. Hb corpuscular media", "Concentración Hb corp. media", "C.H.C.M.",
        "Concentracion Hemoglobina Corpuscular",
    ],
    "neutrophils": [
        "Neutrófilos", "Neutrofilos", "NEUTRÓFILOS", "Segmentados (A)", "Neutrófilos segmentados", "Neutrófilos #",
        "Neutrófilos %", "Neutrófilos absolutos", "Neutrófilos (abs)", "Recuento de neutrófilos", "NEU", "Neut",
        "Polimorfonucleares neutrófilos", "PMN", "Granulocitos neutrófilos", "Neutrófilos (N.º)",
        "% segmentados", "Segmentados (ABS)",
    ],
    "lymphocytes": [
        "Linfocitos", "Linfocitos (A)", "LINFOCITOS", "Linfocitos %", "Linfocitos #", "Linfocitos absolutos",
        "LYM", "Linf", "Recuento de linfocitos",
    ],
    "monocytes": [
        "Monocitos", "Monocitos (A)", "MONOCITOS", "Monocitos %", "Monocitos #", "MONO", "Recuento de monocitos",
    ],
    "glucose": [
        "Glucosa", "Glucosa (A)", "GLUCOSA", "Glucosa basal", "Glucosa en suero", "Glucosa en ayunas", "Glucemia",
        "Glucemia basal", "Glucosa sérica", "Glucosa plasmática", "S-Glucosa", "P-Glucosa", "Gluc", "GLU",
        "Glucosa (GLU)", "Glucosa, suero",
    ],
    "creatinine": [
        "Creatinina", "Creatinina (A)", "CREATININA", "Creatinina en suero", "Creatinina sérica", "S-Creatinina",
        "CREA", "Creat", "Creatinina (CREA)",
    ],
    "urea": [
        "Urea", "Urea (A)", "UREA", "Urea en suero", "Urea sérica", "S-Urea", "Uremia",
    ],
    "uric_acid": [
        "Ácido úrico", "Acido Urico (A)", "ÁCIDO ÚRICO", "Ac. úrico", "A. úrico", "Ác. Úrico", "Urato",
        "Ácido úrico en suero", "Uricemia", "S-Urato",
    ],
    "hdl": [
        "Colesterol HDL", "HDL Colesterol (A)", "HDL", "HDL-colesterol", "Colesterol-HDL", "c-HDL", "HDL-C",
        "Colesterol de alta densidad", "Colesterol HDL (alta densidad)",
        "Colesterol unido a lipoproteínas de alta densidad", "Lipoproteínas de alta densidad",
    ],
    "ast": [
        "GOT", "ASAT (GOT) (A)", "AST", "AST (GOT)", "GOT (AST)", "GOT/AST", "AST/GOT", "SGOT", "Transaminasa GOT",
        "Aspartato aminotransferasa", "Aspartato aminotransferasa (AST/GOT)", "Transaminasa glutámico oxalacética",
        "Aspartato Aminotransferasa (GOT",
        "GOT-AST",
    ],
    "alt": [
        "GPT", "ALAT (GPT) (A)", "ALT", "ALT (GPT)", "GPT (ALT)", "GPT/ALT", "ALT/GPT", "SGPT", "Transaminasa GPT",
        "Alanina aminotransferasa", "Alanina aminotransferasa (ALT/GPT)", "Transaminasa glutámico pirúvica",
    ],
    "sodium": [
        "Sodio", "Sodio (A)", "SODIO", "Na", "Na+", "Sodio en suero", "S-Sodio", "Natremia", "Sodio (Na)",
    ],
    "potassium": [
        "Potasio", "Potasio (A)", "POTASIO", "K", "K+", "Potasio en suero", "S-Potasio", "Potasio (K)",
    ],
    "ggt": [
        "GGT", "Gamma-GT (A)", "Gamma GT", "GAMMA-GT", "γ-GT", "Gamma glutamil transferasa",
        "Gamma-glutamiltransferasa", "Gamma glutamil transpeptidasa", "GGT (Gamma glutamil transferasa)", "GGTP",
    ],
    "alkaline_phosphatase": [
        "Fosfatasa alcalina", "Fosfatasa alcalina (A)", "FOSFATASA ALCALINA", "F. alcalina", "Fosf. alcalina",
        "Fosfatasa alc.", "ALP", "FA", "Fosfatasas alcalinas", "Fosfatasa alcalina (ALP)",
    ],
    "albumin": [
        "Albúmina", "Albumina", "ALBÚMINA", "Albúmina en suero", "Albúmina sérica", "ALB", "S-Albúmina",
    ],
    "vitamin_d": [
        "Vitamina D", "Vitamina D 25-Hidroxi (A)", "Vit.D 25-OH (Vitamina D Total)", "25-OH Vitamina D",
        "25-Hidroxivitamina D", "25(OH)D", "25-OH-D", "Vitamina D total", "Vitamina D (25-OH)", "Calcidiol",
        "25-Hidroxi vitamina D", "Vitamina D2+D3", "25-OH vitamina D (D2+D3)", "VITAMINA D 25 OH", "Vit. D",
    ],
    "chloride": [
        "Cloro", "Cloro (A)", "CLORO", "Cloruro", "Cloruros", "Cl", "Cl-", "Cloro en suero", "S-Cloruro",
    ],
    "phosphorus": [
        "Fósforo", "Fosforo en suero", "FÓSFORO", "Fosfato", "Fósforo inorgánico", "P", "Fosfato inorgánico",
        "S-Fosfato", "Fosfatemia",
    ],
    "ldh": [
        "LDH", "LDH (A)", "Lactato deshidrogenasa", "LD", "Láctico deshidrogenasa", "Deshidrogenasa láctica",
        "Lactato deshidrogenasa (LDH)", "LDH (lactato deshidrogenasa)",
    ],
    "urine_acr": [
        "Cociente albúmina/creatinina", "Cociente albúmina/creatinina en orina", "U-Cociente albúmina/creatinina",
        "Índice albúmina/creatinina", "Cociente microalbúmina/creatinina", "Albúmina/creatinina",
        "Ratio albúmina/creatinina (orina)", "Microalbuminuria/creatinina", "ACR", "Alb/Crea",
    ],
    "leukocytes": [
        "Leucocitos", "Leucocitos (A)", "LEUCOCITOS", "Glóbulos blancos", "Recuento de leucocitos", "WBC",
        "Número total leucocitos", "B-Leucocitos",
    ],
    "urea_nitrogen": [
        "BUN (Nitrógeno ureico)", "BUN", "Nitrógeno ureico", "Nitrógeno ureico en sangre",
    ],
    "vitamin_d3": [
        "25-OH Vitamina D3", "Vitamina D3", "25-Hidroxivitamina D3", "Colecalciferol", "25-OH-D3",
    ],
    "vitamin_d2": [
        "25-OH Vitamina D2", "Vitamina D2", "25-Hidroxivitamina D2", "Ergocalciferol", "25-OH-D2",
    ],
    "hematocrit": [
        "Hematocrito", "Hematocrito (A)", "HTO", "Hct", "Hematocrito:",
    ],
    "mcv": [
        "VCM (A)", "Volumen corpuscular medio", "V.C.M", "MCV", "Volumen corpuscular medio sangre",
    ],
    "mch": [
        "HCM (A)", "Hemoglobina corpuscular media", "H.C.M", "MCH",
    ],
    "total_cholesterol": [
        "Colesterol", "Colesterol total (A)", "COLESTEROL TOTAL", "Col. total",
    ],
    "non_hdl": [
        "Colesterol no HDL", "Colesterol no-HDL", "No HDL",
    ],
    "total_protein": [
        "Proteínas totales", "Proteínas totales (A)", "Proteínas", "Proteína total",
    ],
    "globulin": [
        "Globulinas", "Globulinas totales", "Globulina",
    ],
}

NO_MATCH = {
    "other blood count values": [
        "IDH (A)", "ADE", "RDW", "Indice de anisocitosis", "Plaquetas", "Plaquetas (A)", "VPM",
        "Volumen plaquetar medio", "Plaquetocrito", "Eosinófilos", "Eosinófilos (A)", "Basófilos", "Basófilos (A)",
        "Eritroblastos", "Hematíes nucleados", "Neutrófilos en banda", "Cayados", "Linfocitos atípicos",
        "Linfocitos CD4", "Velocidad de sedimentación", "A la hora", "V.S.1ª hora", "Reticulocitos",
    ],
    "glycated and other hemoglobins": [
        "Hemoglobina A1c (NGSP) (A)", "Hemoglobina A1c (IFCC)", "HbA1c", "Hemoglobina glicada",
        "Hemoglobina glicosilada", "Hemoglobina A2", "Hemoglobina fetal", "Hemoglobina en heces",
        "Sangre oculta en heces",
    ],
    "glucose that is not fasting blood glucose": [
        "Glucosa en orina", "U-Glucosa", "Glucosa postprandial", "Glucosa 120 min", "Curva de glucosa",
        "Sobrecarga oral de glucosa", "Glucosa capilar", "Glucosa 6 fosfato deshidrogenasa", "Glucosa (LCR)",
        "Índice HOMA", "Insulina",
    ],
    "kidney values that are something else": [
        "Creatinina en orina", "Creatinina orina 24 h", "Aclaramiento de creatinina", "CK (Creatin Quinasa) (A)",
        "Creatinquinasa", "CPK", "Filtrado Glomerular Renal", "Filtrado glomerular estimado (CKD-EPI)", "FG estimado",
        "Urea en orina", "Ácido úrico en orina", "Cociente urea/creatinina", "Ácido fólico", "Acido Fólico",
    ],
    "lipids that are not HDL": [
        "Colesterol LDL", "LDL Colesterol", "Colesterol VLDL", "Triglicéridos", "Cociente colesterol total/HDL",
        "Índice aterogénico", "Factor de riesgo (aterogenicidad)", "Índice de Castelli",
    ],
    "liver and protein values that are something else": [
        "Cociente AST/ALT", "GOT/GPT", "Bilirrubina total", "Bilirrubina directa", "Fosfatasa alcalina ósea",
        "Isoenzimas de la fosfatasa alcalina", "Fosfatasa ácida", "Prealbúmina", "Microalbúmina", "Microalbuminuria",
        "Albúmina en orina", "Proteinograma", "Amilasa", "Lipasa", "LDH en líquido pleural", "Isoenzimas de LDH",
        "Proteína C Reactiva", "Proteínas en orina", "Gamma globulinas", "Alfa 1 globulina", "Inmunoglobulina G",
    ],
    "ions and minerals not in the model": [
        "Calcio", "Calcio (A)", "Calc", "Calcio iónico", "Magnesio", "Hierro", "Ferritina", "Transferrina",
        "Sodio en orina", "Potasio en orina 24 h", "Cloro en orina", "Fósforo en orina", "Piridoxal fosfato",
        "Calcio corregido (albúmina)",
    ],
    "vitamin D that is not the reserve": [
        "1,25-Dihidroxivitamina D", "1,25(OH)2 Vitamina D", "Calcitriol", "24,25-Dihidroxivitamina D",
    ],
    "other tests": [
        "Vitamina B12", "Vitamina A", "Vitamina K", "Vitamina E", "TSH", "T4 libre", "PCR", "Fibrinógeno", "INR",
        "Tiempo de protrombina", "Factor reumatoide", "Inmunoglobulina A en suero", "PSA", "Homocisteína",
        "Densidad", "Ph", "Nitritos", "Cuerpos cetónicos", "Elastasa pancreática en heces (Elas)",
    ],
    "headers and the rest of a PDF": [
        "Prueba", "Resultado", "Unidades", "Valores de referencia", "Hemograma", "Bioquímica",
        "Fórmula leucocitaria", "HEMATOLOGÍA", "Nº Muestra", "Fecha de nacimiento", "Paciente", "Page 1 of 5",
        "Validación", "",
    ],
}
# fmt: on


@pytest.mark.parametrize("variable", MATCHES)
def test_names_match_their_variable(variable: str) -> None:
    assert {name: match_name(name) for name in MATCHES[variable] if match_name(name) != variable} == {}


@pytest.mark.parametrize("kind", NO_MATCH)
def test_names_match_nothing(kind: str) -> None:
    assert {name: match_name(name) for name in NO_MATCH[kind] if match_name(name) is not None} == {}


def test_name_pointing_to_two_variables_matches_none() -> None:
    assert match_name("Glucosa (Urea)") is None


def test_normalize_drops_case_accents_punctuation_and_noise() -> None:
    assert normalize("Ác. ÚRICO en suero (A)") == ("acido", "urico")


def test_normalize_does_not_turn_number_sign_into_no() -> None:
    assert normalize("Colesterol nº HDL") == ("colesterol", "hdl")


def test_normalize_spells_out_greek_letters() -> None:
    assert normalize("γ-GT µalbúmina") == ("gamma", "gt", "microalbumina")
