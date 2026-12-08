from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, root_mean_squared_error
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)
NUMERIC = ["Gr Liv Area", "Overall Qual", "Year Built", "Year Remod/Add",
           "Lot Area", "Garage Cars", "Total Bsmt SF", "Full Bath"]
CATEGORICAL = ["Neighborhood", "Bldg Type", "House Style"]
FEATURES = NUMERIC + CATEGORICAL
SEED = 42


def main():
    data = pd.read_csv(ROOT / "data" / "AmesHousing.txt", sep="\t")
    year = data["Yr Sold"]
    train, test = data[year < 2010], data[year == 2010]
    X_train, y_train = train[FEATURES], train["SalePrice"]
    X_test, y_test = test[FEATURES], test["SalePrice"]
    train_year = train["Yr Sold"].to_numpy()
    folds = [(np.flatnonzero(train_year < yr), np.flatnonzero(train_year == yr))
             for yr in (2007, 2008, 2009)]

    preprocess = ColumnTransformer([
        ("numeric", make_pipeline(SimpleImputer(strategy="median"),
                                  StandardScaler()), NUMERIC),
        ("category", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
    ])
    candidate_specs = {
        "Ridge regression": (Ridge(), {"ridge__alpha": [0.1, 1, 10, 100]}),
        "Gradient boosting": (
            GradientBoostingRegressor(random_state=SEED),
            {"gradientboostingregressor__max_depth": [2, 3],
             "gradientboostingregressor__n_estimators": [100, 250],
             "gradientboostingregressor__learning_rate": [0.05, 0.10]},
        ),
    }
    models = {"Historical median": DummyRegressor(strategy="median").fit(X_train, y_train)}
    cv_scores = {"Historical median": np.mean([
        mean_absolute_error(y_train.iloc[val], np.repeat(y_train.iloc[fit].median(), len(val)))
        for fit, val in folds
    ])}
    all_cv = []
    for name, (estimator, grid) in candidate_specs.items():
        search = GridSearchCV(make_pipeline(preprocess, estimator), grid, cv=folds,
                              scoring="neg_mean_absolute_error", error_score="raise")
        search.fit(X_train, y_train)
        models[name] = search.best_estimator_
        cv_scores[name] = -search.best_score_
        all_cv.append(pd.DataFrame(search.cv_results_).assign(model=name))
        print(name, search.best_params_)

    winner = min(cv_scores, key=cv_scores.get)
    metrics = []
    predictions = test[["Yr Sold", "SalePrice"]].copy()
    for name, model in models.items():
        pred = model.predict(X_test)
        predictions[name] = pred
        metrics.append({"model": name, "validation_mae": cv_scores[name],
                        "test_mae": mean_absolute_error(y_test, pred),
                        "test_rmse": root_mean_squared_error(y_test, pred)})
    scores = pd.DataFrame(metrics).set_index("model")
    scores.to_csv(RESULTS / "model_metrics.csv")
    predictions.to_csv(RESULTS / "test_predictions.csv", index=False)
    pd.concat(all_cv).to_csv(RESULTS / "tuning_results.csv", index=False)

    perm = permutation_importance(models[winner], X_test, y_test, n_repeats=20,
                                  random_state=SEED, scoring="neg_mean_absolute_error")
    importance = pd.Series(perm.importances_mean, index=FEATURES).sort_values(ascending=False)
    importance.rename("mean_mae_increase").to_csv(RESULTS / "permutation_importance.csv")
    plot(scores["test_mae"].iloc[::-1], "Mean absolute prediction error in 2010",
         "Test MAE (US dollars)", "model_comparison.png")
    labels = {"Overall Qual": "Overall quality", "Gr Liv Area": "Above-ground living area",
              "Total Bsmt SF": "Basement area", "Garage Cars": "Garage capacity",
              "Year Built": "Year built", "Year Remod/Add": "Last remodel year",
              "Lot Area": "Lot area", "Full Bath": "Full bathrooms",
              "Bldg Type": "Building type", "House Style": "House style"}
    plot(importance.head(6).iloc[::-1].rename(index=labels),
         f"What the {winner.lower()} model relied on",
         "Increase in 2010 MAE after shuffling (US dollars)", "feature_importance.png")

    print(data.groupby("Yr Sold").size().to_string())
    print("Training median:", y_train.median(), "Test median:", y_test.median())
    print(scores.round(2).to_string())
    print("Selected:", winner)
    print(importance.round(2).to_string())


def plot(values, title, xlabel, filename):
    fig, ax = plt.subplots(figsize=(8.4, 3.6), layout="constrained")
    colors = ["#006A70" if value == values.min() and filename == "model_comparison.png"
              else "#487597" for value in values]
    bars = ax.barh(values.index, values, color=colors, height=0.58)
    ax.bar_label(bars, labels=[f"${v:,.0f}" for v in values], padding=5)
    ax.set_xlim(min(0, values.min() * 1.2), values.max() * 1.22)
    ax.xaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
    ax.set_title(title, loc="left", weight="bold", pad=12)
    ax.set_xlabel(xlabel)
    ax.xaxis.grid(True, alpha=0.19)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.savefig(RESULTS / filename, dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    main()
