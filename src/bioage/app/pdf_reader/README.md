# pdf_reader/
Reads a blood test in PDF: the values of the model, and age and sex if it has them.

- `read_pdf.py`: PDF → what the app needs from it; the only file the rest of the app calls.
- `pdf_to_table.py`: PDF → rows of its tables, each as a list of cells.
- `standardize_names.py`: Name of a biomarker as a lab writes it → variable of the app.
- `convert_units.py`: Unit of a biomarker as a lab writes it → factor to the unit of the model.

Its tables live in `config/`: `pdf_settings.py`, `biomarker_names.py` and `biomarker_units.py`.
