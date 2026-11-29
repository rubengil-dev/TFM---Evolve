"""Tests: App - PDF reader - Sections of other fluids.

- A fluid title opens a section of another fluid; a blood title closes it; an unknown title changes nothing
- A fluid word wins over a blood word in the same title ("Bioquímica de orina")
- Not titles: rows of several cells, with digits or too many words
"""

# Imports
import pytest

from bioage.app.pdf_reader.find_sections import fluid_rows, section_of


def test_fluid_section_until_next_blood_title() -> None:
    rows = [
        ["BIOQUÍMICA"],
        ["Glucosa", "90"],
        ["SISTEMÁTICO DE ORINA"],
        ["Glucosa", "Negativo"],
        ["Unknown title"],
        ["Leucocitos", "Negativo"],
        ["METABOLISMO LIPÍDICO"],
        ["Colesterol HDL", "50"],
    ]
    assert [in_fluid for _, in_fluid in fluid_rows(rows)] == [False, False, True, True, True, True, False, False]


@pytest.mark.parametrize(
    ("row", "section"),
    [
        (["HEMATOLOGÍA"], "blood"),
        (["Hemograma"], "blood"),
        (["INMUNOQUÍMICA"], "blood"),
        (["Endocrinología"], "blood"),
        (["BIOQUIMICA GENERAL (Tecnología química seca/líquida)"], "blood"),
        (["SISTEMÁTICO DE ORINA"], "fluid"),
        (["Sedimento"], "fluid"),
        (["ESTUDIO GENERAL EN HECES"], "fluid"),
        (["Bioquímica de orina"], "fluid"),
        (["Uroanálisis"], "fluid"),
        (["Sangre", "Negativo"], None),
        (["Page 1 of 5"], None),
        (["Orina de 24 horas"], None),
        (["Valores de orina recogidos durante el día anterior al de la extracción de la sangre"], None),
        (["GARCÍA PÉREZ, ANA"], None),
    ],
)
def test_section_of_a_row(row: list[str], section: str | None) -> None:
    assert section_of(row) == section
