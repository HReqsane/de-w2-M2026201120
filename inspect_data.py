import pandas as pd

ID = "2026201120"
orders = pd.read_csv(f"orders_{ID}.csv")
customers = pd.read_json(f"customers_{ID}.jsonl", lines=True)

for name, df in [("orders", orders), ("customers", customers)]:
    print("=====", name, "=====")
    print("shape:", df.shape)
    df.info()
    print(df.isna().sum())

print(orders["status"].value_counts())
print(customers["city"].value_counts())
