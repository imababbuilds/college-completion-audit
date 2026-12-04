import os

import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

SEED = 42

df = pd.read_csv("data/clean.csv").dropna(subset=["bachelors"])

# 1 if the person has a reported score, 0 if not
for col in ["sat_math", "sat_verbal", "act"]:
    df[f"has_{col}"] = df[col].notna().astype(int)

y = df["bachelors"].astype(int)

# Hold out 20% for the final evaluation. Don't use it to choose models.
train, test, y_train, y_test = train_test_split(
    df, y, test_size=0.2, stratify=y, random_state=SEED
)

scores = ["asvab_pct", "sat_math", "sat_verbal", "act"]
flags = ["has_sat_math", "has_sat_verbal", "has_act"]
feature_sets = {
    "ASVAB only": ["asvab_pct"],
    "+ SAT/ACT": scores,
    "+ income": scores + ["hh_income_1997"],
    "+ sex": scores + ["hh_income_1997", "sex"],
}


def logistic():
    return make_pipeline(
        SimpleImputer(strategy="median", add_indicator=True),
        StandardScaler(),
        LogisticRegression(max_iter=1000),
    )


def boosting():
    return HistGradientBoostingClassifier(
        learning_rate=0.05, max_iter=200, max_depth=3, random_state=SEED
    )


cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
metrics = ["roc_auc", "neg_brier_score", "accuracy"]
rows = []


def evaluate(name, features, model):
    result = cross_validate(
        model, train[features], y_train, cv=cv, scoring=metrics
    )
    rows.append({
        "model": name,
        "features": ", ".join(features),
        "auc": result["test_roc_auc"].mean(),
        "auc_sd": result["test_roc_auc"].std(),
        "brier": -result["test_neg_brier_score"].mean(),
        "accuracy": result["test_accuracy"].mean(),
    })


evaluate("Majority guess", ["asvab_pct"], DummyClassifier(strategy="prior"))
for label, features in feature_sets.items():
    evaluate(f"Logistic ({label})", features, logistic())
    evaluate(f"Boosting ({label})", features, boosting())

# Does simply having a score explain the SAT/ACT gain?
evaluate("Logistic (ASVAB + has score)", ["asvab_pct"] + flags, logistic())

results = pd.DataFrame(rows)
print(f"Train: {len(train)}, held-out test: {len(test)}")
print(results.drop(columns="features").round(3).to_string(index=False))

os.makedirs("results", exist_ok=True)
results.to_csv("results/model_results.csv", index=False)