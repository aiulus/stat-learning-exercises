"""Metadata for the exercise sheets: one place for titles, topics and data files.

Used by the notebook tools (title cells, setup cells) and by the landing page.
"""

#: GitHub repository that hosts the site; Colab links and data downloads point here.
REPO = "aiulus/stat-learning-exercises"
BRANCH = "main"
SITE_URL = "https://{}.github.io/{}".format(*REPO.split("/"))
#: the data files as the site serves them; the setup cells download missing files from here
DATA_URL = f"{SITE_URL}/lite/files/data"
#: where Colab and other Jupyters install the checker from (the package in tools/slcheck)
CHECKER_PIP = f"git+https://github.com/{REPO}@{BRANCH}#subdirectory=tools/slcheck"
COLAB_URL = f"https://colab.research.google.com/github/{REPO}/blob/{BRANCH}/content"

SITE_TITLE = "Statistical learning · programming exercises"

SHEETS = [
    {
        "id": "PE01",
        "title": "Python warm-up and a first classifier",
        "summary": "Explore the Iris data, write a stratified train/test split in NumPy, plot the classes and classify them with hand-made rules.",
        "topics": ["exploratory data analysis", "train/test split", "accuracy"],
        "data": ["iris.csv"],
        "seaborn": True,
    },
    {
        "id": "PE02",
        "title": "k-nearest neighbours from scratch",
        "summary": "A NumPy kNN classifier, and training and test accuracy as a function of k over repeated random splits.",
        "topics": ["kNN", "training vs test error", "repeated splits"],
        "data": ["iris.csv"],
        "seaborn": True,
    },
    {
        "id": "PE03",
        "title": "Polynomial regression and high-dimensional geometry",
        "summary": "Choose a polynomial degree from training and test error, see how the choice depends on the sample size, and measure angles between random vectors in high dimensions.",
        "topics": ["basis functions", "bias–variance", "curse of dimensionality"],
        "data": ["polynomial_fit_data.csv"],
        "seaborn": True,
    },
    {
        "id": "PE04",
        "title": "Ridge regression",
        "summary": "Least squares and ridge regression on the prostate data: coefficient paths, effective degrees of freedom and λ by cross-validation.",
        "topics": ["ridge", "effective degrees of freedom", "cross-validation"],
        "data": ["prostate.csv"],
        "seaborn": True,
    },
    {
        "id": "PE05",
        "title": "Lasso, coordinate descent and elastic net",
        "summary": "Lasso and elastic-net paths, your own coordinate-descent solver, and four linear models compared on the test set.",
        "topics": ["lasso", "coordinate descent", "elastic net"],
        "data": ["prostate.csv"],
        "seaborn": True,
    },
    {
        "id": "PE06",
        "title": "LDA, QDA and logistic regression",
        "summary": "Linear and quadratic discriminant analysis against logistic regression on the wine data.",
        "topics": ["LDA", "QDA", "logistic regression"],
        "data": [],
        "seaborn": True,
    },
    {
        "id": "PE07",
        "title": "Logistic regression, model selection and decision trees",
        "summary": "Logistic regression by maximum likelihood, likelihood-ratio tests and forward selection, L1 selection, and a decision tree for comparison.",
        "topics": ["maximum likelihood", "likelihood-ratio test", "decision trees"],
        "data": ["SAheart.csv"],
        "seaborn": True,
    },
    {
        "id": "PE08",
        "title": "Decision trees, random forests and AdaBoost",
        "summary": "Not available in the browser version.",
        "topics": ["random forests", "ROC and AUC"],
        "data": [],
        "seaborn": False,
        "status": "unavailable",
    },
    {
        "id": "PE09",
        "title": "Getting started with PyTorch",
        "summary": "PyTorch does not run in the browser: work through the official tutorial on training an image classifier, which runs in Google Colab.",
        "topics": ["neural networks", "PyTorch"],
        "data": [],
        "seaborn": False,
        "status": "external",
        "link": "https://docs.pytorch.org/tutorials/beginner/blitz/cifar10_tutorial.html",
    },
    {
        "id": "PE10",
        "title": "Gaussian mixtures, EM and k-means",
        "summary": "Naive Bayes versus Gaussian mixtures, a mixture model against a kernel density estimate, and k-means versus GMM clustering.",
        "topics": ["Gaussian mixtures", "EM", "k-means"],
        "data": ["waiting.csv"],
        "seaborn": False,
    },
    {
        "id": "PE11",
        "title": "Factor analysis, PCA and ICA",
        "summary": "The factor analysis model, factors of handwritten digits, LDA versus PCA projections, and PCA versus ICA for mixed signals.",
        "topics": ["factor analysis", "PCA", "ICA"],
        "data": [],
        "seaborn": False,
    },
]


def sheet(sheet_id):
    """Return the metadata dict of one sheet, e.g. ``sheet("PE05")``."""
    return next(s for s in SHEETS if s["id"] == sheet_id)


def notebook_sheets():
    """Sheets that have notebooks in this repository."""
    return [s for s in SHEETS if s.get("status") is None]
