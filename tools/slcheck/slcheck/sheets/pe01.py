"""PE01 · Python warm-up and a first classifier."""

import numpy as np

from .. import BONUS
from ..core import approx, code, explore, require, same, think
from ._data import SPECIES, iris

S = "PE01"


@code(S, "1.1", stars=1, minutes=10, needs=["n_obs", "n_features", "n_missing", "class_counts"])
def _(ns, t):
    t.case("n_obs is the number of flowers", lambda: same(int(ns["n_obs"]), 150, "n_obs"))
    t.case(
        "n_features counts the numerical features",
        lambda: same(int(ns["n_features"]), 4, "n_features"),
        hint="The species column is the label, not a feature.",
    )
    t.case(
        "n_missing counts the missing entries of the table",
        lambda: same(int(ns["n_missing"]), 0, "n_missing"),
        hint="iris_df.isna().sum().sum() counts them.",
    )

    def counts():
        cc = dict(ns["class_counts"])
        require(len(cc) == 3, f"class_counts should have one entry per species (3), it has {len(cc)}")
        require(sorted(int(v) for v in cc.values()) == [50, 50, 50], f"expected 50 flowers per species, got {cc}")

    t.case("class_counts gives the number of flowers per species", counts, hint="iris_df['species'].value_counts()")


think(S, "1.2", stars=1, minutes=3)


@code(S, "2.1", stars=1, minutes=5, needs=["X", "y"])
def _(ns, t):
    X_ref, y_ref = iris()
    t.case("X has one row per flower and one column per measurement", lambda: same(np.shape(ns["X"]), (150, 4), "shape of X"))
    t.case(
        "X holds the four measurements, in the order of the table",
        lambda: approx(np.asarray(ns["X"], dtype=float), X_ref, what="X"),
        hint="iris_df[FEATURE_NAMES[:-1]].values",
    )
    t.case("y holds the species of each flower", lambda: same(np.asarray(ns["y"]).astype(str), y_ref, "y"))


@code(S, "2.2", stars=2, minutes=20, needs=["split_data"])
def _(ns, t):
    split = ns["split_data"]
    Xs = np.arange(90, dtype=float).reshape(45, 2)  # every row differs, so rows can be traced
    ys = np.repeat(np.array(["a", "b", "c"]), [20, 15, 10])
    label_of = {tuple(row): lab for row, lab in zip(Xs, ys)}

    def parts(train_size=0.6):
        out = split(Xs, ys, train_size)
        require(len(out) == 4, "split_data should return four things: X_train, X_test, y_train, y_test")
        return [np.asarray(o) for o in out]

    def lengths():
        X_tr, X_te, y_tr, y_te = parts()
        require(len(X_tr) == len(y_tr) and len(X_te) == len(y_te), "X_train/y_train (or X_test/y_test) differ in length")
        require(X_tr.shape[1:] == (2,) and X_te.shape[1:] == (2,), "the rows of X should keep all their columns")

    def partition():
        X_tr, X_te, _, _ = parts()
        tr, te = {tuple(r) for r in X_tr}, {tuple(r) for r in X_te}
        require(len(tr) == len(X_tr) and len(te) == len(X_te), "an observation appears twice in the same set")
        require(not (tr & te), "an observation appears in both the training and the test set")
        require(tr | te == set(label_of), "some observations are missing from both sets")

    def labels():
        X_tr, X_te, y_tr, y_te = parts()
        for X_, y_ in ((X_tr, y_tr), (X_te, y_te)):
            wrong = sum(label_of[tuple(r)] != lab for r, lab in zip(X_, y_))
            require(wrong == 0, f"{wrong} observations were separated from their labels")

    def stratified():
        for size in (0.6, 0.67):
            _, _, y_tr, _ = parts(size)
            for c, n_c in (("a", 20), ("b", 15), ("c", 10)):
                got = int(np.sum(y_tr == c))
                require(abs(got - size * n_c) <= 1, f"class {c!r}: expected about {size * n_c:g} of {n_c} in training, got {got}")

    t.case("returns training and test sets of matching lengths", lengths)
    t.case("every observation lands in exactly one of the two sets", partition)
    t.case("each observation keeps its own label", labels, hint="Index X and y with the same row indices.")
    t.case(
        "about train_size of each class goes to training (stratified)",
        stratified,
        hint="Draw the training rows class by class, e.g. with np.flatnonzero(y == c).",
    )

    def on_iris():
        X_i, y_i = iris()
        X_tr, X_te, _, _ = [np.asarray(o) for o in split(X_i, y_i, 0.67)]
        require(abs(len(X_tr) - 100) <= 2 and len(X_tr) + len(X_te) == 150, f"expected about 100 training flowers, got {len(X_tr)}")

    t.case("works on the Iris data with train_size = 0.67", on_iris)


@code(S, "2.3", stars=1, minutes=5, needs=["train_df", "test_df"])
def _(ns, t):
    cols = {"sepal_length", "sepal_width", "petal_length", "petal_width", "species"}

    def columns():
        for name in ("train_df", "test_df"):
            got = set(map(str, ns[name].columns))
            require(cols <= got, f"{name} is missing the columns {sorted(cols - got)}")

    def sizes():
        n_tr, n_te = len(ns["train_df"]), len(ns["test_df"])
        require(n_tr + n_te == 150, f"together the two tables should hold 150 flowers, they hold {n_tr + n_te}")
        require(45 <= n_te <= 55, f"the test table should hold about 33 % of the flowers (≈ 50), it holds {n_te}")

    def species():
        counts = {}
        for name in ("train_df", "test_df"):
            for s, n in ns[name]["species"].value_counts().items():
                counts[s] = counts.get(s, 0) + int(n)
        require(sorted(counts.values()) == [50, 50, 50], f"expected 50 flowers of each species in total, got {counts}")

    t.case("both tables have the four measurements and the species", columns)
    t.case("the test table holds about a third of the flowers", sizes)
    t.case("no flower is lost or duplicated", species)


think(S, "2.4", stars=1, minutes=3)
explore(S, "3.1", stars=1, minutes=10)
explore(S, "3.2", stars=1, minutes=10)
explore(S, "3.3", stars=2, minutes=15)
think(S, "4.1", stars=1, minutes=5)
think(S, "4.2", stars=2, minutes=5)


@code(S, "4.3", stars=2, minutes=15, needs=["get_flower_prediction"])
def _(ns, t):
    f = ns["get_flower_prediction"]
    X_i, y_i = iris()

    def pred(X):
        return np.asarray(f(X)).astype(str)

    t.case("one prediction per flower", lambda: same(pred(X_i).shape, (150,), "shape of the predictions"))

    def names():
        bad = sorted(set(pred(X_i)) - set(SPECIES))
        require(not bad, f"unknown labels {bad}; use the species names of the data")

    t.case(
        "predictions are species names",
        names,
        hint="np.array(['Iris-virginica'] * n) has dtype '<U14', which cuts 'Iris-versicolor' short; "
        "use dtype=object or np.full(n, 'Iris-virginica', dtype=object).",
    )
    t.case(
        "Iris setosa is separated from the other species without error",
        lambda: same(pred(X_i) == "Iris-setosa", y_i == "Iris-setosa", "predicted setosa"),
        hint="Plot petal length against petal width: setosa forms a group of its own.",
    )

    def accuracy():
        acc = float(np.mean(pred(X_i) == y_i))
        require(acc >= 0.9, f"your rules classify {acc:.0%} of all 150 flowers correctly; aim for at least 90 %")

    t.case("at least 90 % of all flowers are classified correctly", accuracy)
    t.case("works for a single flower", lambda: same(pred(X_i[:1]).shape, (1,), "shape for one flower"))


@code(S, "4.4", stars=1, minutes=5, needs=["get_accuracy"])
def _(ns, t):
    acc = ns["get_accuracy"]
    t.case("all predictions correct gives 1", lambda: approx(acc(np.array(["a", "b"]), np.array(["a", "b"])), 1.0))
    t.case("half the predictions correct gives 0.5", lambda: approx(acc(np.array([0, 1, 1, 0]), np.array([0, 1, 0, 1])), 0.5))
    t.case("works with Python lists", lambda: approx(acc([1, 2, 3], [1, 2, 4]), 2 / 3), hint="Convert the inputs with np.asarray.")
    t.case("returns a single number", lambda: same(np.ndim(acc(np.array([1, 0]), np.array([1, 1]))), 0, "number of dimensions"))


@code(
    S,
    "4.5",
    stars=1,
    minutes=5,
    needs=["train_accuracy", "test_accuracy", "X_train", "X_test", "y_train", "y_test", "get_flower_prediction"],
)
def _(ns, t):
    f = ns["get_flower_prediction"]

    def own(X_, y_):
        return float(np.mean(np.asarray(f(np.asarray(X_))).astype(str) == np.asarray(y_).astype(str)))

    t.case(
        "train_accuracy is the accuracy of your rules on your training set",
        lambda: approx(float(ns["train_accuracy"]), own(ns["X_train"], ns["y_train"]), rtol=1e-9, what="train_accuracy"),
    )
    t.case(
        "test_accuracy is the accuracy of your rules on your test set",
        lambda: approx(float(ns["test_accuracy"]), own(ns["X_test"], ns["y_test"]), rtol=1e-9, what="test_accuracy"),
    )
    t.case(
        "the rules generalise: test accuracy at least 80 %",
        lambda: require(float(ns["test_accuracy"]) >= 0.8, f"test accuracy {float(ns['test_accuracy']):.0%}"),
    )


think(S, "4.6", stars=2, minutes=5)

BONUS[S] = (
    "Your two rules form a small decision tree. Fit `DecisionTreeClassifier(max_depth=2, random_state=0)` from "
    "`sklearn.tree` on your training set and print it with `sklearn.tree.export_text(tree, feature_names=...)`.\n\n"
    "- Does the tree choose the same features and thresholds as your rules?\n"
    "- Which split does it make first, and why does that make the second split easier?\n"
    "- Compare its test accuracy with yours. What does a depth of 3 change?"
)
