import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import spearmanr

df = pd.read_csv("data/clean.csv")

tests = {"sat_math": "SAT Math", "sat_verbal": "SAT Verbal", "act": "ACT"}
sat = {1: "200-300", 2: "301-400", 3: "401-500",
       4: "501-600", 5: "601-700", 6: "701-800"}
act = {1: "0-6", 2: "7-12", 3: "13-18",
       4: "19-24", 5: "25-30", 6: "31-36"}

# Part 1: test scores vs. ASVAB
fig, axes = plt.subplots(1, 3, figsize=(13, 4), sharey=True)

for ax, (col, name) in zip(axes, tests.items()):
    both = df[[col, "asvab_pct"]].dropna()
    rho, p = spearmanr(both[col], both["asvab_pct"])
    print(f"{name}: rho={rho:.2f}, p={p:.3g}, n={len(both)}")

    labels = act if col == "act" else sat
    cats = sorted(both[col].unique())
    ax.boxplot([both.loc[both[col] == c, "asvab_pct"] for c in cats])
    ax.set_xticks(range(1, len(cats) + 1))
    ax.set_xticklabels(
        [f"{labels[int(c)]}\nn={(both[col] == c).sum()}" for c in cats],
        fontsize=7,
    )
    ax.set_title(f"{name} (rho={rho:.2f})")
    ax.set_xlabel("Score range")

axes[0].set_ylabel("ASVAB math-verbal percentile")
plt.tight_layout()
plt.savefig("figures/asvab_by_test.png", dpi=200)

# Part 2: college completion
for col, name in tests.items():
    both = df[[col, "bachelors"]].dropna()
    labels = act if col == "act" else sat
    table = both.groupby(col)["bachelors"].agg(["count", "mean"])
    table.index = [labels[int(c)] for c in table.index]
    print(f"\n{name}: share with bachelor's or higher")
    print(table)

both = df[["asvab_pct", "bachelors"]].dropna().copy()
both["quartile"] = pd.qcut(both["asvab_pct"], 4, labels=[1, 2, 3, 4])
print("\nASVAB quartile (1 = lowest)")
print(both.groupby("quartile", observed=True)["bachelors"].agg(["count", "mean"]))