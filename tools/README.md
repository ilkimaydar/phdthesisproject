# Tools

Small scripts from the daily work of this research that others can use. Python 3.10 or newer, standard library only. Each script prints its full help with `--help` or when called without arguments.

| Script | What it solves |
|---|---|
| [`bundle_nb.py`](bundle_nb.py) | Run your scripts on Colab without mounting Drive |
| [`run_nb.py`](run_nb.py) | Run a notebook as a plain program |
| [`md_to_docx.py`](md_to_docx.py) | Turn Markdown into a tidy Word document |
| [`make_conf_paper.py`](make_conf_paper.py) | Build an IEEE-style conference paper from marked text |
| [`make_refs.py`](make_refs.py) | Make reference lines from DOIs and arXiv numbers |
| [`number_gate.py`](number_gate.py) | Make sure every number in a paper has a source |
| [`abstract_vs_tables.py`](abstract_vs_tables.py) | Find abstract numbers that no table or result backs |

Run the tests from the repository folder:

```bash
python -m unittest discover -s tools/tests
```

## bundle_nb.py: Colab notebooks that carry their code

- **Problem:** a Colab run should not depend on a mounted Drive or on files uploaded by hand.
- **Input:** files (code and small inputs), the commands to run, patterns of result files to bring back.
- **Output:** one `.ipynb`. After the run, `collect` writes the result files from the saved notebook and checks each by sha256.
- **Limits:** files travel inside the notebook, so no large data; file names without spaces; result files below `--limit` bytes.

```bash
python tools/bundle_nb.py make run.ipynb --files src/*.py --run "python src/job.py" --collect "results/*.json"
```

## run_nb.py: a notebook as a program

- **Problem:** run a notebook in a terminal, beside other jobs, with a few values changed.
- **Input:** a notebook, a working folder, `NAME=value` pairs.
- **Output:** what the cells print. Exit code 1 after a Python error.
- **Limits:** not a kernel; only `!`, `%pip` and `%%writefile` are understood; bare expressions print nothing. It runs the notebook's code with your rights.

```bash
python tools/run_nb.py run.ipynb work SEEDS=100
```

## md_to_docx.py: Markdown to Word

- **Problem:** plans and reports are written in Markdown but read in Word.
- **Input:** one or more Markdown files and a title.
- **Output:** a `.docx` with title page, table of contents, headings, lists, tables, code blocks and images. An existing file is not overwritten.
- **Limits:** a plain subset of Markdown; page numbers in the table of contents and PDF export need Word on Windows.

```bash
python tools/md_to_docx.py tools.docx "Tools" tools/README.md --no-word
```

## make_conf_paper.py: IEEE-style paper from marked text

- **Problem:** keep a conference paper as text, with tables, native Word charts and diagrams, and build the two-column file on demand.
- **Input:** a folder with `paper.md` (and `charts.json`, `figures/` if needed) and your copy of the IEEE conference template, US letter.
- **Output:** `builds/<slug>_vNN.docx`, with Word also the PDF, the page count and layout checks.
- **Limits:** written for that one template; the template is not included. Get it from [IEEE's template page](https://www.ieee.org/conferences/publishing/templates.html) and save it as an ordinary `.docx` (not Strict Open XML; `word_tools.ps1 -Action convert` does that). Check your venue's own rules. Measuring and PDF export need Word on Windows (`word_tools.ps1`, `pdf_to_png.ps1`).

```bash
python tools/make_conf_paper.py build tools/examples/paper --template ieee-template.docx --no-measure
```

## make_refs.py: reference lines

- **Problem:** typing references by hand introduces errors.
- **Input:** DOIs and arXiv numbers, on the command line or in a file.
- **Output:** one IEEE-style line per id, from the Crossref or arXiv record; records are cached.
- **Limits:** titles are put into sentence case by a heuristic and venue names are abbreviated by a word list, so read each line once. Needs network access unless `--offline`.

```bash
python tools/make_refs.py 10.1109/cvpr.2018.00175 1707.08945
```

## number_gate.py: every number has a source

- **Problem:** numbers in a paper drift away from the runs and sources they came from.
- **Input:** a folder with `paper.md` and `ledger.tsv` (token, meaning, source, locator).
- **Output:** the numbers of the text that the ledger does not list. Exit code 1 if there are any.
- **Limits:** it checks that a number is listed, not that the source really says so.

```bash
python tools/number_gate.py tools/examples/paper
```

## abstract_vs_tables.py: abstract against the tables

- **Problem:** the abstract keeps an old number after a table changed.
- **Input:** `paper.md` in the same Markdown form.
- **Output:** for each number of the abstract and introduction, where it stands, or a warning.
- **Limits:** compares values, not units or meaning; numbers written as words are listed, not checked.

```bash
python tools/abstract_vs_tables.py tools/examples/paper
```

The files in [`examples/paper/`](examples/paper/) are a toy: every number in them is invented to show the format.
