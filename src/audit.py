import os

import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

SEED = 42
features = ["asvab_pct", "sat_math", "sat_verbal", "act", "hh_income_1997"]

df = pd.read_csv("data/clean.csv").dropna(subset=["bachelors"])
y = df["bachelors"].astype(int)

# Same split as model.py
train, test, y_train, y_test = train_test_split(
    df, y, test_size=0.2, stratify=y, random_state=SEED
)

model = make_pipeline(
    SimpleImputer(strategy="median", add_indicator=True),
    StandardScaler(),
    LogisticRegression(max_iter=1000),
)
model.fit(train[features], y_train)
prob = model.predict_proba(test[features])[:, 1]

result = test[["sex", "hh_income_1997"]].copy()
result["actual"] = y_test
result["prob"] = prob
result["pred"] = (prob >= 0.5).astype(int)

# Income thirds, with cut points taken from training data
low, high = train["hh_income_1997"].quantile([1 / 3, 2 / 3])
result["income_group"] = pd.cut(
    result["hh_income_1997"], [-float("inf"), low, high, float("inf")],
    labels=["low", "middle", "high"],
).astype(object).fillna("missing")
result["sex_group"] = result["sex"].map({1: "male", 2: "female"})


def summarize(name, g):
    grad = g[g["actual"] == 1]
    nongrad = g[g["actual"] == 0]
    return {
        "group": name,
        "n": len(g),
        "actual_rate": g["actual"].mean(),
        "predicted_rate": g["prob"].mean(),
        "accuracy": accuracy_score(g["actual"], g["pred"]),
        "auc": roc_auc_score(g["actual"], g["prob"]),
        "brier": brier_score_loss(g["actual"], g["prob"]),
        "false_pos_rate": (nongrad["pred"] == 1).mean(),
        "false_neg_rate": (grad["pred"] == 0).mean(),
    }


rows = [summarize("all", result)]
for col in ["sex_group", "income_group"]:
    for value, g in result.groupby(col):
        rows.append(summarize(f"{col}: {value}", g))
audit = pd.DataFrame(rows)
print(audit.round(3).to_string(index=False))

# Calibration: predicted vs. actual in five probability bands
result["band"] = pd.cut(
    result["prob"], [0, .2, .4, .6, .8, 1], include_lowest=True
)
calibration = result.groupby("band", observed=True).agg(
    n=("actual", "size"), predicted=("prob", "mean"), actual=("actual", "mean")
)
print("\n", calibration.round(3))

imp = permutation_importance(
    model, test[features], y_test, scoring="roc_auc",
    n_repeats=20, random_state=SEED,
)
importance = pd.Series(imp.importances_mean, index=features)
print("\nImportance (drop in AUC)")
print(importance.sort_values(ascending=False).round(3))

os.makedirs("results", exist_ok=True)
audit.to_csv("results/audit.csv", index=False)
calibration.to_csv("results/calibration.csv")
importance.to_csv("results/importance.csv")