# Reporting a wrong or missing entry

1. Open an [issue](https://github.com/ilkimaydar/phdthesisproject/issues/new/choose): "Wrong or missing paper" or "Data set correction".
2. For a paper, give the DOI or arXiv number, the title, and what is wrong or why it belongs here.
3. For a data set, give its name, the field that is wrong, and a link to the source that shows the right value.
4. Please do not attach PDFs, paste abstracts or add pictures from other people's work.
5. A paper counts as verified only when Crossref or arXiv confirm its title, first author and year.
6. Data set rows are in `data-guide/datasets.csv`; `python scripts/build_data_guide.py` rebuilds the table from it.
7. Code changes: keep to the Python standard library and run `python -m unittest discover -s tools/tests`.
8. Report security problems in private, as described in [SECURITY.md](SECURITY.md).
