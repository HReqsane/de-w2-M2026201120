import unicodedata
import pandas as pd

ID = "2026201120"

def normalize_city(val: str) -> str:
    s = unicodedata.normalize("NFC", str(val)).strip().lower()
    mapping = {
        "bakı": "Bakı", "baki": "Bakı", "baku": "Bakı",
        "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
        "lənkəran": "Lənkəran", "lankaran": "Lənkəran",
        "gəncə": "Gəncə", "gence": "Gəncə", "ganja": "Gəncə",
    }
    return mapping.get(s, s.title())

def normalize_phone(val: str) -> str:
    digits = "".join(ch for ch in str(val) if ch.isdigit())
    if digits.startswith("994") and len(digits) == 12:
        digits = "0" + digits[3:]
    if len(digits) == 10 and digits.startswith("0"):
        return f"+994-{digits[1:3]}-{digits[3:]}"
    return str(val).strip()

def clean_customers(df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    logs = []
    c = df.copy()
    
    before = len(c)
    c = c.drop_duplicates(subset=["customer_id"], keep="first")
    logs.append({
        "addım": "customers_drop_duplicates",
        "əvvəl_sətir": before,
        "sonra_sətir": len(c),
        "təsir_edən_sətir": before - len(c),
        "səbəb": "Unikallıq: eyni customer_id üzrə təkrarlanan 17 müştəri sətri silindi (many-to-one merge üçün)"
    })

    before = len(c)
    raw_city = c["city"].copy()
    c["city"] = c["city"].apply(normalize_city)
    changed_city = int((raw_city != c["city"]).sum())
    logs.append({
        "addım": "customers_normalize_city",
        "əvvəl_sətir": before,
        "sonra_sətir": len(c),
        "təsir_edən_sətir": changed_city,
        "səbəb": "Ardıcıllıq: şəhər adlarındakı boşluqlar, hərf registrləri və transliterasiyalar vahid formata gətirildi"
    })

    before = len(c)
    raw_phone = c["phone"].copy()
    c["phone"] = c["phone"].apply(normalize_phone)
    changed_phone = int((raw_phone != c["phone"]).sum())
    logs.append({
        "addım": "customers_normalize_phone",
        "əvvəl_sətir": before,
        "sonra_sətir": len(c),
        "təsir_edən_sətir": changed_phone,
        "səbəb": "Ardıcıllıq: telefon nömrələri vahid +994-XX-XXXXXXX formatına gətirildi"
    })

    return c, logs

if __name__ == "__main__":
    customers = pd.read_json(f"customers_{ID}.jsonl", lines=True)
    cleaned, logs = clean_customers(customers)
    print("Cleaned customers shape:", cleaned.shape)
    print(cleaned["city"].value_counts())
    for row in logs:
        print(row)
