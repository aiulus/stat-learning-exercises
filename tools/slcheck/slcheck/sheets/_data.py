"""Reference data for the tests, loaded lazily (importing scikit-learn takes a moment in the browser)."""

from functools import lru_cache

import numpy as np

SPECIES = np.array(["Iris-setosa", "Iris-versicolor", "Iris-virginica"])


@lru_cache(maxsize=None)
def iris():
    """The Iris data as in data/iris.csv: X (150, 4) and the species names."""
    from sklearn.datasets import load_iris

    d = load_iris()
    return d.data.astype(float), SPECIES[d.target]
