# Hesabat (`REPORT.md`) — Tələbə ID: 2026201120

## 1. Sətir sayları və təmizləmə nəticələri
- **Başlanğıc `orders` sətir sayı:** `61,491`
- **Son birləşdirilmiş (`merged`) sətir sayı:** `57,391`
- **Müştərisi tapılmayan sifarişlər (`left_only`):** `842` sətir silindi (`validate="many_to_one"`, `indicator=True`).

## 2. Atılan sətir qrupları və səbəbləri
- **Təkrarlanan `order_id` sətirləri (`371` sətir):** Unikallıq təmin etmək üçün ilk sətir saxlanılıb, dublikatlar silindi.
- **Gələcək tarixli sətirlər (`> 2026-12-15`, `2,426` sətir):** Vaxtında olma ölçüsünə görə cari tarixdən sonrakı tarixlər çıxarıldı.
- **Boş `amount` sətirləri (`186` sətir):** Tamlıq üçün məbləği olmayan sətrlər silindi.
- **Mənfi/sıfır `amount` sətirləri (`318` sətir):** Düzgünlük üçün etibarsız məbləğli sətrlər silindi.
- **Müştərisi tapılmayan sifarişlər (`842` sətir):** `customers_2026201120.jsonl` cədvəlində uyğun `customer_id` tapılmadığı üçün silindi (əvvəlcə müştəri cədvəlindəki `17` dublikat silindi).

## 3. Outlier qərarının əsası
- `amount > 1000` olan `124` sətir **saxlanıldı**. Hər böyük məbləğ səhv sayılmır; iri/topdan sifarişlərin real gəlir payını qorumaq və məlumat itkisini azaltmaq üçün onlar silinmədi.

## 4. Analitik nəticələr (yalnız tamamlanmış / `completed` sifarişlər və uyğun müştərilər)
- **Müştərinin 1-ci və 2-ci sifarişi arasındakı günlərin medianası:** `8.0` gün
- **Gəlirin ən çox olduğu ay:** `2026-03` (`366,109.90`)
- **Gəlirin ən çox olduğu şəhər:** `Gəncə` (`901,087.34`)

## 5. `pandas` və Polars Lazy API sürət müqayisəsi
- **`pandas` orta icra müddəti (3 ölçmə):** `0.4423 s`
- **Polars Lazy API orta icra müddəti (3 ölçmə):** `0.0346 s`
- **Sürət fərqi:** Polars Lazy API `pandas`-dan təxminən **12.8 dəfə** daha sürətli icra olundu (`0.4077 s` qənaət) və iki yanaşma arasındakı maksimum fərq `0.0` oldu.
- **Polars `explain()` qeydi:** Sorğu planında filter pushdown, lazımsız sütunların erkən atılması (`PROJECT`) və `GROUP BY` + `SORT` optimallaşdırmaları tətbiq olunur.

## 6. Maraqlı məsləhətlərdən öyrəndiklərim
- `df.sample(15, random_state=1)` və `unicodedata.normalize("NFC", s)` istifadə edərək həm faylın ortasındakı gizli problemləri daha tez tapdım, həm də eyni görünən simvolların fərqli kodlaşmalarını normallaşdırmağın vacibliyini gördüm.
