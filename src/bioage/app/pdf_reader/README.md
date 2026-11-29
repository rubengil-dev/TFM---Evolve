# pdf_reader/
Reads a blood test in PDF: the values of the model, and age and sex if it has them.

- `read_pdf.py`: PDF → what the app needs from it; the only file the rest of the app calls.
- `pdf_to_table.py`: PDF → rows of its tables, each as a list of cells.
- `find_sections.py`: Which rows are in a section of urine, stool or another fluid.
- `standardize_names.py`: Name of a biomarker as a lab writes it → variable of the app.
- `convert_units.py`: Unit of a biomarker as a lab writes it → factor to the unit of the model.
- `extract_values.py`: Rows → value of each biomarker of the model, with its unit and factor.
- `estimate_missing.py`: Missing values worked out from their pair with an exact formula (hemoglobin = MCHC × hematocrit / 100…).
- `read_patient.py`: Rows → age at the blood test, its date and sex.

Its tables live in `config/`: `pdf_settings.py`, `biomarker_names.py` and `biomarker_units.py`.
