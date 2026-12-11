# Statistical learning · programming exercises

Optional Python practice for statistical learning: nine exercise sheets with tasks and worked solutions, from k-nearest neighbours and ridge regression to Gaussian mixtures, factor analysis and ICA. The notebooks run in the browser with [JupyterLite](https://jupyterlite.readthedocs.io/) (Python compiled to WebAssembly by [Pyodide](https://pyodide.org/), nothing to install), in Google Colab, or in a local Jupyter.

In PE01 and PE02 the programming tasks check themselves: `check("1.1")` runs a set of tests on your code and shows the share that passes as a green and red ring, with a hint for each failed test. A task's model solution unlocks once its tests pass, and finishing every check of a sheet unlocks a bonus challenge. Tasks are marked as 🧪 Code (checked automatically), 💭 Think (compare with the model answer) or 📊 Explore (plots and experiments), with a difficulty from ★ to ★★★ and an estimated time. The other sheets get checks step by step.

**Site:** <https://aiulus.github.io/stat-learning-exercises/>

| Sheet | Topics |
|---|---|
| PE01 | Python warm-up: explore the Iris data, a stratified train/test split, plots, a rule-based classifier |
| PE02 | k-nearest neighbours from scratch; training and test accuracy over repeated splits |
| PE03 | Polynomial regression and the choice of degree; angles between random vectors in high dimensions |
| PE04 | Least squares and ridge regression: coefficient paths, effective degrees of freedom, cross-validation |
| PE05 | Lasso, your own coordinate descent, elastic net; four linear models compared |
| PE06 | LDA, QDA and logistic regression |
| PE07 | Logistic regression by maximum likelihood, likelihood-ratio tests, forward and L1 selection, decision trees |
| PE09 | Getting started with PyTorch (the official tutorial, in Colab; PyTorch does not run in the browser) |
| PE10 | Naive Bayes versus Gaussian mixtures, EM, kernel density estimation, k-means |
| PE11 | Factor analysis, LDA versus PCA, PCA versus ICA |

PE08 (decision trees, random forests and AdaBoost) is not part of this collection yet.

## Run the notebooks locally

Download the zip from the site (or clone this repository) and, with Python 3.10 or newer:

```
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter lab
```

Open a notebook in `exercises/` (in the repository: `content/exercises/`) and run its setup cell first. The notebooks read their data from `../data/`. The zip contains the checker (`slcheck/`) next to the notebooks; in a clone of the repository, install it with `pip install -e tools/slcheck`, otherwise the setup cell installs it from GitHub.

## Repository layout

```
content/exercises/   exercise notebooks: task text and empty cells (generated, do not edit)
content/solutions/   solution notebooks with outputs: the source of the task text and the solutions
content/data/        data files; sources in content/data/README.md
site/                template of the landing page
tools/               build and maintenance scripts
tools/slcheck/       the checker: tests, task list, progress and solution lock (a small Python package)
pypi/                wheels installed in the browser: seaborn, and the checker (built by tools/build_site.py)
.github/workflows/   builds the site and publishes it to GitHub Pages on every push to main
```

## Maintaining

The solution notebooks are the single source. Their cells carry tags (shown in JupyterLab's property inspector, the gear icon in the right sidebar):

- `title`: the title cell,
- `setup`: the setup cell, generated from `tools/sheets.py`,
- `task`: task text,
- `given`: code that students get with the task (data loading, data generation),
- `check`: a `check("…")` cell, kept in the exercise notebook,
- `extra`: worked material after the solution (a bonus, a comparison), left out of the exercise notebook,
- no tag: the solution.

After editing a solution notebook:

```
pip install -r requirements.txt nbclient nbformat ipykernel
pip install -e tools/slcheck
python tools/make_exercises.py      # rewrites the setup cells, task labels and exercise notebooks
python tools/run_notebooks.py       # runs all notebooks, saves the solution outputs
python tools/check_names.py         # nothing may name a course, an institution or a person
```

### The checker

Each graded sheet has a module in `tools/slcheck/slcheck/sheets/` (`pe01.py`, `pe02.py`) that registers its tasks with the decorators `code`, `think` and `explore`: id, difficulty (1 to 3 stars), estimated minutes and, for code tasks, the names the student defines (`needs`) and a function with the tests. `make_exercises.py` writes the label line of each task cell from this list and stores the model solutions the notebooks reveal (`slcheck/_solutions.json`). To grade another sheet, add its module, import it in `sheets/__init__.py`, add a cell `check("…")` tagged `check` after each code task, and rerun the three commands.

`run_notebooks.py` runs the solutions with `SLCHECK_STRICT=1`, in which a failing check raises: a solution that does not pass its own tests stops the run. When writing tests, try a few wrong solutions too (off by one, a transposed array, an unstratified split); each should fail at least one test, and a different correct solution should pass all of them.

In the browser, results are kept in the browser's `localStorage` (key `stat-learning-exercises:progress`); the landing page reads them to show each sheet's progress and to unlock its solution buttons. Elsewhere they go to `~/.slcheck/progress.json`. The lock is an incentive, not access control: the solutions are public in this repository, and *open anyway* (on the page) or `solution("1.1", force=True)` (in a notebook) shows them at any time.

Then commit and push; the workflow rebuilds the site within a few minutes. To preview the site locally:

```
pip install -r build-requirements.txt
python tools/build_site.py
python -m http.server --directory dist
```

Titles, summaries and topics on the landing page come from `tools/sheets.py`. If the repository is renamed, change `REPO` there, run `tools/make_exercises.py` (the setup cells download missing data files from the site) and push.

## Good to know

- In a browser that blocks JupyterLite's service worker (private windows, some embedded browsers), Python cannot see the files of the site; the setup cell then downloads the data files it needs, and everything else works. Files written from Python do not appear in the file browser there.
- In the browser, edits are stored in the browser's own storage. A student who has edited a notebook keeps seeing that copy, also after the site is updated; *File → Reload Notebook from Disk* or clearing the site data shows the new version.
- The first start loads Pyodide and the scientific packages from the jsDelivr CDN, which takes about half a minute.
- Progress belongs to one browser: another browser, a private window or clearing the site data starts from zero. Within a session, `solution()` and `bonus()` count only the checks run since the notebook was opened, so rerun the cells first.
- PE11 uses scikit-learn's built-in handwritten digits for factor analysis, so that nothing has to be downloaded.
