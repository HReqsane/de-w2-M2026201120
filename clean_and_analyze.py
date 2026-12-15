import time
import pandas as pd
import polars as pl
from clean_customers import clean_customers

ID = "2026201120"
CUTOFF_DATE = pd.Timestamp("2026-12-15")
NULL_VALS = ["", "NA", "N/A", "null", "None", "NaN"]

def run_pandas_pipeline():
    orders_raw = pd.read_csv(f"orders_{ID}.csv", na_values=NULL_VALS)
    customers_raw = pd.read_json(f"customers_{ID}.jsonl", lines=True)

    customers_clean, logs = clean_customers(customers_raw)
    df = orders_raw.copy()

    # 1. Unikalliq: orders dublikatlari
    before = len(df)
    df = df.drop_duplicates(subset=["order_id"], keep="first")
    logs.append({
        "addim": "orders_drop_duplicates",
        "evvel_setir": before,
        "sonra_setir": len(df),
        "tesir_eden_setir": before - len(df),
        "sebeb": "Unikalliq: tekrarlanan order_id setirleri silindi"
    })

    # 2. Ardicilliq: status normallasdirilmasi
    before = len(df)
    raw_status = df["status"].copy()
    df["status"] = df["status"].astype(str).str.strip().str.lower()
    logs.append({
        "addim": "orders_normalize_status",
        "evvel_setir": before,
        "sonra_setir": len(df),
        "tesir_eden_setir": int((raw_status != df["status"]).sum()),
        "sebeb": "Ardicilliq: status deyerleri kicik herfe (completed, new, cancelled) getirildi"
    })

    # 3. Ardicilliq: tarix formatlarinin birlesdirilmesi
    before = len(df)
    iso_mask = df["order_date"].astype(str).str.match(r"^\d{4}-\d{2}-\d{2}$")
    df["order_date"] = pd.to_datetime(df["order_date"], format="mixed", dayfirst=True)
    logs.append({
        "addim": "orders_parse_dates",
        "evvel_setir": before,
        "sonra_setir": len(df),
        "tesir_eden_setir": int((~iso_mask).sum()),
        "sebeb": "Ardicilliq: DD.MM.YYYY ve YYYY-MM-DD formatli tarixler vahid datetime64 tipine cevrildi"
    })

    # 4. Vaxtinda olma (Timeliness): gelecek tarixli sifarisler
    before = len(df)
    df = df[df["order_date"] <= CUTOFF_DATE].copy()
    logs.append({
        "addim": "orders_remove_future_dates",
        "evvel_setir": before,
        "sonra_setir": len(df),
        "tesir_eden_setir": before - len(df),
        "sebeb": "Vaxtinda olma: cari tarixden (2026-12-15) sonraki gelecek tarixli anomaliya setirleri silindi"
    })

    # 5. Tamliq: bos amount deyerleri
    before = len(df)
    df = df.dropna(subset=["amount"]).copy()
    logs.append({
        "addim": "orders_drop_null_amount",
        "evvel_setir": before,
        "sonra_setir": len(df),
        "tesir_eden_setir": before - len(df),
        "sebeb": "Tamliq: meblegi (amount) bos olan sifarisler gelir tehrifinin qarsisini almaq ucun silindi"
    })

    # 6. Duzgunluk (Validity): menfi ve sifir meblegler
    before = len(df)
    df = df[df["amount"] > 0].copy()
    logs.append({
        "addim": "orders_drop_nonpositive_amount",
        "evvel_setir": before,
        "sonra_setir": len(df),
        "tesir_eden_setir": before - len(df),
        "sebeb": "Duzgunluk: menfi ve ya sifir meblegli (amount <= 0) etibarsiz sifarisler silindi"
    })

    # 7. Deqiqlik (Accuracy): outlier-lerin yoxlanilmasi ve saxlanilmasi
    outlier_count = int((df["amount"] > 1000).sum())
    logs.append({
        "addim": "orders_keep_outliers",
        "evvel_setir": len(df),
        "sonra_setir": len(df),
        "tesir_eden_setir": outlier_count,
        "sebeb": "Deqiqlik: amount > 1000 olan boyuk meblegli sifarisler B2B/iri sifaris ehtimali ile saxlanildi"
    })

    # 8. Birlesdirme (Merge with validate & indicator)
    before = len(df)
    merged = pd.merge(
        df,
        customers_clean,
        on="customer_id",
        how="left",
        validate="many_to_one",
        indicator=True
    )
    unmatched_count = int((merged["_merge"] == "left_only").sum())
    merged = merged[merged["_merge"] == "both"].drop(columns=["_merge"]).copy()
    logs.append({
        "addim": "merge_drop_unmatched_customers",
        "evvel_setir": before,
        "sonra_setir": len(merged),
        "tesir_eden_setir": unmatched_count,
        "sebeb": "Referans tamligi: customers cedvelinde qarsiligi olmayan (left_only) sifarisler silindi"
    })

    # Tapsiriq 4(a): Seher x ay gelir pivot cedveli (yalniz completed)
    completed = merged[merged["status"] == "completed"].copy()
    completed["month"] = completed["order_date"].dt.to_period("M").astype(str)
    pivot_rev = completed.pivot_table(
        index="city",
        columns="month",
        values="amount",
        aggfunc="sum",
        fill_value=0.0
    ).round(2)

    # Tapsiriq 4(b): Musterinin 1-ci ve 2-ci sifarisi arasindaki gunlerin medianasi
    sorted_orders = merged.sort_values(["customer_id", "order_date", "order_id"]).copy()
    sorted_orders["order_rank"] = sorted_orders.groupby("customer_id").cumcount() + 1
    first_two = sorted_orders[sorted_orders["order_rank"].isin([1, 2])].pivot(
        index="customer_id",
        columns="order_rank",
        values="order_date"
    ).dropna()
    median_days_1_2 = float((first_two[2] - first_two[1]).dt.days.median())

    # Tapsiriq 4(c): Gelirin en cox oldugu ay ve seher
    top_month = completed.groupby("month")["amount"].sum().idxmax()
    top_month_val = float(completed.groupby("month")["amount"].sum().max())
    top_city = completed.groupby("city")["amount"].sum().idxmax()
    top_city_val = float(completed.groupby("city")["amount"].sum().max())

    return merged, logs, pivot_rev, median_days_1_2, (top_month, top_month_val), (top_city, top_city_val), unmatched_count

def build_polars_lazy_query():
    orders_lf = pl.scan_csv(f"orders_{ID}.csv", null_values=NULL_VALS)
    customers_lf = pl.scan_ndjson(f"customers_{ID}.jsonl")

    customers_clean_lf = (
        customers_lf
        .unique(subset=["customer_id"], keep="first")
        .with_columns(
            pl.col("city")
            .str.strip_chars()
            .str.to_lowercase()
            .replace({
                "bakı": "Bakı", "baki": "Bakı", "baku": "Bakı",
                "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
                "lənkəran": "Lənkəran", "lankaran": "Lənkəran",
                "gəncə": "Gəncə", "gence": "Gəncə", "ganja": "Gəncə",
            })
            .alias("city")
        )
    )

    orders_clean_lf = (
        orders_lf
        .unique(subset=["order_id"], keep="first")
        .with_columns([
            pl.col("status").str.strip_chars().str.to_lowercase(),
            pl.coalesce([
                pl.col("order_date").str.strptime(pl.Date, "%Y-%m-%d", strict=False),
                pl.col("order_date").str.strptime(pl.Date, "%d.%m.%Y", strict=False),
            ]).alias("order_date")
        ])
        .filter(
            (pl.col("order_date") <= pl.date(2026, 12, 15)) &
            pl.col("amount").is_not_null() &
            (pl.col("amount") > 0)
        )
    )

    result_lf = (
        orders_clean_lf
        .join(customers_clean_lf, on="customer_id", how="inner")
        .filter(pl.col("status") == "completed")
        .with_columns(pl.col("order_date").dt.strftime("%Y-%m").alias("month"))
        .group_by(["city", "month"])
        .agg(pl.col("amount").sum().round(2).alias("revenue"))
        .sort(["city", "month"])
    )
    return result_lf

if __name__ == "__main__":
    pd_times = []
    for _ in range(3):
        t0 = time.perf_counter()
        merged, logs, pivot_rev, median_days, top_m, top_c, unmatched = run_pandas_pipeline()
        pd_times.append(time.perf_counter() - t0)

    pl_times = []
    for _ in range(3):
        t0 = time.perf_counter()
        pl_res = build_polars_lazy_query().collect()
        pl_times.append(time.perf_counter() - t0)

    pd.DataFrame(logs).to_csv("cleaning_log.csv", index=False, encoding="utf-8-sig")

    pl_piv = pl_res.pivot(values="revenue", index="city", on="month").fill_null(0.0).sort("city")
    pl_dict = {}
    for row in pl_piv.iter_rows(named=True):
        city_name = row["city"]
        pl_dict[city_name] = {k: round(float(v), 2) for k, v in row.items() if k != "city"}
    pl_df = pd.DataFrame.from_dict(pl_dict, orient="index").reindex(index=pivot_rev.index, columns=pivot_rev.columns).fillna(0.0).round(2)
    max_diff = (pivot_rev - pl_df).abs().max().max()

    print("=== SUMMARY METRICS ===")
    print("Initial orders rows: 61491 | Final merged rows:", len(merged))
    print("Unmatched customer orders dropped:", unmatched)
    print("Median days between 1st and 2nd order:", median_days)
    print(f"Top month: {top_m[0]} ({top_m[1]:.2f})")
    print(f"Top city: {top_c[0]} ({top_c[1]:.2f})")
    print(f"Pandas avg time (3 runs): {sum(pd_times)/3:.4f} s")
    print(f"Polars lazy avg time (3 runs): {sum(pl_times)/3:.4f} s")
    print(f"Max diff between pandas & Polars pivot: {max_diff}")

    print("\n=== PIVOT TABLE (CITY x MONTH) ===")
    print(pivot_rev.to_string())

    print("\n=== POLARS EXPLAIN() ===")
    print(build_polars_lazy_query().explain())
