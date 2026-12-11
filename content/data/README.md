# Data sources

| File | Used in | Source |
|---|---|---|
| `iris.csv` | PE01, PE02 | Fisher's Iris data (R. A. Fisher, 1936): 150 flowers, four measurements in cm and the species. Written from the copy bundled with scikit-learn, in the column layout of the UCI Machine Learning Repository's `iris.data` (no header). |
| `polynomial_fit_data.csv` | PE03 | Synthetic: a polynomial on [−1, 1] plus Gaussian noise, 1,000 points (finding its degree is the task). |
| `prostate.csv` | PE04, PE05 | Prostate cancer data of Stamey et al. (1989), as distributed with *The Elements of Statistical Learning* (Hastie, Tibshirani and Friedman). The column `train` marks the book's training set. |
| `SAheart.csv` | PE07 | South African heart disease data, a subset of the Coronary Risk-Factor Study (Rousseauw et al., 1983), as distributed with *The Elements of Statistical Learning*. |
| `waiting.csv` | PE10 | Old Faithful geyser: eruption durations and waiting times between eruptions, as in R's `faithful` data set. |

PE06 and PE11 use the wine data and the handwritten digits that ship with scikit-learn (`sklearn.datasets.load_wine`, `load_digits`).
