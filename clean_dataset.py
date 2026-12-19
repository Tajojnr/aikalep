import pandas as pd

df = pd.read_csv("dataset/kanuri_english.csv")

df.columns = df.columns.str.strip().str.lower()

df["english"] = df["english"].str.replace(r"\s+,", ",", regex=True)
df["english"] = df["english"].str.replace(r"\.,", ",", regex=True)

df["kanuri"] = df["kanuri"].str.strip()

df.to_csv("dataset/kanuri_cleaned.csv", index=False, encoding="utf-8")

print("Dataset cleaned successfully!")