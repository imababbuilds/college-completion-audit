import pandas as pd

df = pd.read_csv("data/nlsy97.csv")

df = df.rename(columns={
    "R0000100": "id",
    "R0536300": "sex",
    "R0536401": "birth_month",
    "R0536402": "birth_year",
    "R1204500": "hh_income_1997",
    "R1235800": "sample_type",
    "R9829600": "asvab_pct",
    "U6356900": "highest_degree",
    "Z9033700": "sat_math",
    "Z9033900": "sat_verbal",
    "Z9034100": "act",
})
df = df.drop(columns=["Z9033800", "Z9034000", "Z9034200"])

df = df.mask(df.isin([-1, -2, -3, -4, -5]))

# Stored with 3 implied decimals (confirm in codebook)
df["asvab_pct"] = df["asvab_pct"] / 1000

# 4 or higher = bachelor's or more (confirm in codebook)
df["bachelors"] = (df["highest_degree"] >= 4).astype(float)
df.loc[df["highest_degree"].isna(), "bachelors"] = float("nan")

df.to_csv("data/clean.csv", index=False)

print(df["asvab_pct"].describe())
print(df["bachelors"].value_counts(dropna=False))
for test in ["sat_math", "sat_verbal", "act"]:
    both = df[[test, "asvab_pct"]].dropna()
    print(f"\n{test}: {len(both)} people with both scores")
    print(both.groupby(test)["asvab_pct"].agg(["count", "median"]))