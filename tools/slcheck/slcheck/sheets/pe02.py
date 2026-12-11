"""PE02 · k-nearest neighbours from scratch."""

import numpy as np

from .. import BONUS
from ..core import code, explore, require, same, think

S = "PE02"


@code(S, "1.1", stars=2, minutes=25, needs=["knn_classifier"])
def _(ns, t):
    knn = ns["knn_classifier"]

    def P(*args):
        return np.asarray(knn(*args))

    rng = np.random.default_rng(0)
    X = rng.normal(size=(30, 3))
    y = rng.choice(np.array(["red", "blue"]), size=30)
    t.case(
        "1-NN on the training points returns their own labels",
        lambda: same(P(X, y, X, 1).astype(str), y, "1-NN predictions"),
        hint="Each training point is its own nearest neighbour (distance 0).",
    )

    # a at 0, 1, 2; b at 3.2, 10, 11. For 3.0 the nearest point is 3.2 (b), the three nearest are 3.2, 2, 1 (b, a, a).
    X_tr = np.array([[0.0], [1.0], [2.0], [3.2], [10.0], [11.0]])
    y_tr = np.array(["a", "a", "a", "b", "b", "b"])
    X_te = np.array([[0.4], [10.4], [3.0]])
    t.case("a small example with k = 1", lambda: same(P(X_tr, y_tr, X_te, 1).astype(str), np.array(["a", "b", "b"]), "predictions"))
    t.case(
        "a small example with k = 3 (majority vote)",
        lambda: same(P(X_tr, y_tr, X_te, 3).astype(str), np.array(["a", "b", "a"]), "predictions"),
        hint="For 3.0 the three nearest points are 3.2 (b), 2 (a) and 1 (a): two votes for 'a'.",
    )

    def against_sklearn():
        from sklearn.neighbors import KNeighborsClassifier

        r = np.random.default_rng(1)
        Xa = np.vstack([r.normal(0, 1, (20, 2)), r.normal(1.5, 1, (20, 2))])
        ya = np.repeat([0, 1], 20)
        Xb = r.normal(0.75, 1.2, (25, 2))
        for k in (1, 3, 7):
            ref = KNeighborsClassifier(n_neighbors=k, algorithm="brute").fit(Xa, ya).predict(Xb)
            same(P(Xa, ya, Xb, k).astype(int), ref, f"predictions for k = {k}")

    t.case("agrees with scikit-learn on random data (k = 1, 3, 7)", against_sklearn)
    t.case("one prediction for a single test point", lambda: same(P(X, y, X[:1], 3).shape, (1,), "shape"))


@code(S, "1.2", stars=2, minutes=20, needs=["train_acc", "test_acc"])
def _(ns, t):
    K = np.asarray(ns.get("K_VALUES", np.arange(1, 101, 3)))
    tr = np.asarray(ns["train_acc"], dtype=float)
    te = np.asarray(ns["test_acc"], dtype=float)

    def shapes():
        require(tr.shape == te.shape, f"train_acc has shape {tr.shape}, test_acc {te.shape}")
        require(tr.ndim == 2 and tr.shape[0] == len(K), f"expected one row per k ({len(K)} rows), got shape {tr.shape}")
        require(tr.shape[1] >= 20, f"expected one column per split (N_SPLITS = 100), got {tr.shape[1]}")

    t.case("one row per k and one column per split", shapes, hint="np.zeros((len(K_VALUES), N_SPLITS)), filled in a double loop")
    t.case("accuracies lie between 0 and 1", lambda: require(tr.min() >= 0 and te.max() <= 1 and te.min() >= 0, "values outside [0, 1]"))

    def one_nn():
        require(1 in K, "K_VALUES should contain k = 1")
        require(np.all(tr[K == 1] == 1.0), "with k = 1 every training flower is its own nearest neighbour, so the training accuracy is 1")

    t.case("1-NN classifies every training flower correctly", one_nn)
    t.case(
        "each test set has 50 flowers (67 % for training)",
        lambda: require(np.allclose(te * 50, np.round(te * 50)), "test accuracies are not multiples of 1/50"),
        hint="With train_size = 0.67, 100 of the 150 flowers are for training.",
    )
    t.case(
        "small k beats very large k on the test set",
        lambda: require(te[K <= 10].mean() > te[K >= 90].mean() + 0.1, "with k close to the training size, kNN predicts the majority class"),
    )
    t.case(
        "the test accuracy for small k is about 95 %",
        lambda: require(te[K <= 15].mean() >= 0.9, f"mean test accuracy for k ≤ 15: {te[K <= 15].mean():.2f}"),
    )


explore(S, "1.3", stars=1, minutes=10)
think(S, "1.4", stars=1, minutes=5)
explore(S, "1.5", stars=2, minutes=15)

BONUS[S] = (
    "Two variants of kNN to try:\n\n"
    "- **Distance weighting.** Weight each neighbour's vote by $1/d$ (what do you do when $d = 0$?). "
    "Does the accuracy curve change, and for which $k$?\n"
    "- **Scaling.** Multiply one feature by 100 and rerun your experiment. Why does kNN react so strongly, and what does "
    "standardising the features (zero mean, unit variance) change?"
)
