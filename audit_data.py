import pandas as pd

ID = "2026201120"
orders = pd.read_csv(f"orders_{ID}.csv")
customers = pd.read_json(f"customers_{ID}.jsonl", lines=True)

print("=== SAMPLE ROWS ===")
print(orders.sample(10, random_state=1))
print(customers.sample(10, random_state=1))

print("\n=== DUPLICATES ===")
print("orders full dupes:", orders.duplicated().sum())
print("orders order_id dupes:", orders["order_id"].duplicated().sum())
print("customers full dupes:", customers.duplicated().sum())
print("customers customer_id dupes:", customers["customer_id"].duplicated().sum())

print("\n=== CUSTOMERS CHECK ===")
print("city raw value_counts:\n", customers["city"].value_counts(dropna=False))
print("email null count:", customers["email"].isna().sum())
print("phone null count:", customers["phone"].isna().sum())
print("phone sample:\n", customers["phone"].head(10))

print("\n=== ORDERS CHECK ===")
print("status raw value_counts:\n", orders["status"].value_counts(dropna=False))
print("amount null count:", orders["amount"].isna().sum())
print("amount describe:\n", orders["amount"].describe())
print("amount <= 0 count:", (orders["amount"] <= 0).sum())

parsed_dates = pd.to_datetime(orders["order_date"], errors="coerce")
print("unparsed order_date count:", parsed_dates.isna().sum())
print("min/max parsed date:", parsed_dates.min(), parsed_dates.max())

missing_cust_orders = ~orders["customer_id"].isin(customers["customer_id"])
print("orders with customer_id not in customers:", missing_cust_orders.sum())
