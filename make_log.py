import pandas as pd
from clean_customers import clean_customers
from clean_and_analyze import run_pandas_pipeline, ID, NULL_VALS, CUTOFF_DATE

orders_raw = pd.read_csv(f"orders_{ID}.csv", na_values=NULL_VALS)
customers_raw = pd.read_json(f"customers_{ID}.jsonl", lines=True)

customers_clean, logs = clean_customers(customers_raw)
df = orders_raw.copy()

before = len(df)
df = df.drop_duplicates(subset=["order_id"], keep="first")
logs.append({"addım": "orders_drop_duplicates", "əvvəl_sətir": before, "sonra_sətir": len(df), "təsir_edən_sətir": before - len(df), "səbəb": "Unikallıq: təkrarlanan order_id sətirləri silindi"})

before = len(df)
raw_status = df["status"].copy()
df["status"] = df["status"].astype(str).str.strip().str.lower()
logs.append({"addım": "orders_normalize_status", "əvvəl_sətir": before, "sonra_sətir": len(df), "təsir_edən_sətir": int((raw_status != df["status"]).sum()), "səbəb": "Ardıcıllıq: status dəyərləri kiçik hərfə gətirildi"})

before = len(df)
iso_mask = df["order_date"].astype(str).str.match(r"^\d{4}-\d{2}-\d{2}$")
df["order_date"] = pd.to_datetime(df["order_date"], format="mixed", dayfirst=True)
logs.append({"addım": "orders_parse_dates", "əvvəl_sətir": before, "sonra_sətir": len(df), "təsir_edən_sətir": int((~iso_mask).sum()), "səbəb": "Ardıcıllıq: DD.MM.YYYY və YYYY-MM-DD tarixləri vahid datetime64 tipinə çevrildi"})

before = len(df)
df = df[df["order_date"] <= CUTOFF_DATE].copy()
logs.append({"addım": "orders_remove_future_dates", "əvvəl_sətir": before, "sonra_sətir": len(df), "təsir_edən_sətir": before - len(df), "səbəb": "Vaxtında olma: 2026-12-15 tarixindən sonrakı gələcək tarixli sətirlər silindi"})

before = len(df)
df = df.dropna(subset=["amount"]).copy()
logs.append({"addım": "orders_drop_null_amount", "əvvəl_sətir": before, "sonra_sətir": len(df), "təsir_edən_sətir": before - len(df), "səbəb": "Tamlıq: məbləği (amount) boş olan sətirlər silindi"})

before = len(df)
df = df[df["amount"] > 0].copy()
logs.append({"addım": "orders_drop_nonpositive_amount", "əvvəl_sətir": before, "sonra_sətir": len(df), "təsir_edən_sətir": before - len(df), "səbəb": "Düzgünlük: mənfi və ya sıfır məbləğli (amount <= 0) sətirlər silindi"})

outlier_count = int((df["amount"] > 1000).sum())
logs.append({"addım": "orders_keep_outliers", "əvvəl_sətir": len(df), "sonra_sətir": len(df), "təsir_edən_sətir": outlier_count, "səbəb": "Dəqiqlik: amount > 1000 olan 124 böyük məbləğli sətir saxlanıldı"})

before = len(df)
merged = pd.merge(df, customers_clean, on="customer_id", how="left", validate="many_to_one", indicator=True)
unmatched_count = int((merged["_merge"] == "left_only").sum())
merged = merged[merged["_merge"] == "both"].drop(columns=["_merge"]).copy()
logs.append({"addım": "merge_drop_unmatched_customers", "əvvəl_sətir": before, "sonra_sətir": len(merged), "təsir_edən_sətir": unmatched_count, "səbəb": "Referans tamlığı: müştərisi tapılmayan (left_only) 842 sifariş silindi"})

pd.DataFrame(logs, columns=["addım", "əvvəl_sətir", "sonra_sətir", "təsir_edən_sətir", "səbəb"]).to_csv("cleaning_log.csv", index=False, encoding="utf-8-sig")
print("Saved cleaning_log.csv successfully.")
