import pandas as pd
df = pd.read_csv("data/raw/Software Questions.csv", encoding="latin-1")
print(df.columns.tolist())
print(df.head(2).to_string())