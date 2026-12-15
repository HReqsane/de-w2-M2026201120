# Qərar jurnalı (`DECISIONS.md`) — Tələbə ID: 2026201120

## 1. Boş `amount` dəyərlərinin (186 sətir) silinməsi
- **Qərar:** `amount` sütunu boş (`NaN` / `N/A`) olan sifariş sətrləri silindi.
- **Rədd edilən alternativ:** Boş məbləğləri orta və ya median dəyərlə doldurmaq.
- **Səbəb:** Maliyyə və gəlir hesablamalarında olmayan məbləği uydurma dəyərlə doldurmaq şəhər və ay üzrə gəlir cəmlərini təhrif edir.

## 2. Mənfi və sıfır məbləğli sifarişlərin (318 sətir) silinməsi
- **Qərar:** `amount <= 0` olan sətrlər təmizləmə mərhələsində çıxarıldı.
- **Rədd edilən alternativ:** Mənfi məbləğləri mütləq qiymətə (`abs()`) çevirmək.
- **Səbəb:** Sifariş məbləğinin mənfi olması məlumatın pozulması/xətasıdır; mütləq qiymətə çevirmək qaytarma/ləğv əməliyyatını real satış kimi göstərə bilər.

## 3. Gələcək tarixli sifarişlərin (2,426 sətir, `2026-12-15`-dən sonra) silinməsi
- **Qərar:** Cari tarixdən (`2026-12-15`) sonrakı tarixlərə düşən sifarişlər vaxtında olma (`timeliness`) qaydasına əsasən çıxarıldı.
- **Rədd edilən alternativ:** Bütün tarix sətrlərini (2027-ci ilə qədər olanları da) analizə daxil etmək.
- **Səbəb:** Hesabat tarixindən sonrakı tarixlər sistem/generasiya anomaliyasıdır və tarixi satış dinamikasını pozur.

## 4. Outlier məbləğlərin (`amount > 1000`, 124 sətir) saxlanılması
- **Qərar:** Yüksək məbləğli (`> 1000`) sətirlər silinmədi, analizdə saxlanıldı.
- **Rədd edilən alternativ:** `amount > 1000` və ya IQR qaydası ilə bütün böyük məbləğləri kəsmək.
- **Səbəb:** Məbləğin böyük olması onun mütləq səhv olduğunu göstərmir; iri/topdan sifarişlər real gəlirin əhəmiyyətli hissəsini təşkil edir və əsassız silinmə gəliri süni şəkildə azaldır.

## 5. Müştərisi tapılmayan sifarişlərin (`left_only`, 842 sətir) çıxarılması
- **Qərar:** `customers` cədvəlində qarşılığı olmayan sifarişlər (`_merge == "left_only"`) silindi.
- **Rədd edilən alternativ:** Şəhər dəyərini `"Unknown"` kimi doldurub saxlamaq.
- **Səbəb:** Şəhər üzrə gəlir və müştəri davranış analizində naməlum müştərilər əlavə səs yaradır və referent tamlığı pozur.
