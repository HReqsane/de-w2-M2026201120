import pandas as pd

ID = "2026201120"
orders = pd.read_csv(f"orders_{ID}.csv")
customers = pd.read_json(f"customers_{ID}.jsonl", lines=True)

print("=== ORDER_DATE FORMATS ===")
print(orders["order_date"].sample(20, random_state=2))
d1 = pd.to_datetime(orders["order_date"], format="mixed", dayfirst=True, errors="coerce")
print("remaining unparsed after mixed+dayfirst:", d1.isna().sum())
print("min date:", d1.min(), "max date:", d1.max())
print("dates > 2026-12-15:", (d1 > "2026-12-15").sum())

print("\n=== AMOUNT OUTLIERS & NEGATIVES ===")
print("amount < 0:", (orders["amount"] < 0).sum())
print("amount == 0:", (orders["amount"] == 0).sum())
print("amount > 1000:", (orders["amount"] > 1000).sum())
print(orders[orders["amount"] > 1000][["order_id", "status", "amount"]].head(15))

print("\n=== EMAIL & PHONE PATTERNS ===")
invalid_email = customers["email"].dropna()[~customers["email"].dropna().str.contains(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", regex=True)]
print("invalid emails:", len(invalid_email), invalid_email.tolist())
print("unique cities after strip/lower:", customers["city"].str.strip().str.lower().value_counts())
