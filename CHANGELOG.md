# Değişiklik Kaydı

## 2.1.0 — 2026-12-19

Amaç: belgeleri bütün projelerde **uygulanabilir** hâle getirmek. Bunun için ajanın her görevde yükleyeceği kısa bir kart, küçük ekip ve pilot gerçekliği ve kuralları zorlayan bir araç eklendi.

### Eklendi
- `AJAN-KARTI.md`: ajan her görevde tam belgeler yerine bunu okur. İki tam belge birlikte yaklaşık 33.000 kelime ve tek bağlama sığmıyor.
- **Risk katmanı** (`demo` / `pilot` / `production`) ve P0 istisnası: ENG 0.13, GOLIVE `DEFERRED` durumu.
  - İstisna yazılı, süreli, tetikli ve telafi edici kontrollü olmak zorunda.
  - Güvenlik çekirdeği hiçbir katmanda ertelenemez.
  - Böylece "P0'da istisna yok" kuralı pilot aşamasında sessizce delinmez ya da her şey sahte "N/A" yapılmaz.
- **Uygulama mekanizmaları** (ENG 0.14): belgeyi zorlayan CI denetimi, tek zorunlu kontrol, PR şablonu, ajan hook'ları.
- **Küçük ekip ve tek sunucu karşılıkları** (ENG 0.15, GOLIVE 0.11): staging, ikinci göz, on-call, "bir kez build et", sentetik izleme, hata takibi, yük testi.
- **Durum dosyası kuralı** (GOLIVE 0.12, ENG 0.7/15): uzun görevde ajan kaldığı yeri dosyadan okur.
- `araclar/checklist_denetle.py` ve 18 testi.
- `sablonlar/`: proje profili, sürüm profili, uyum listesi, ADR, PR şablonu, CLAUDE.md eki, CI adımı.

### Değişti
- ENG 0.7 kural 10: profildeki proje komutları (test, lint, tip, e2e) uzun sürse de onay istemez.
- ENG 0.7 kural 14 (yeni): repo ve platform ayarları yalnız açık yetkiyle değiştirilir. GOLIVE 0.8 aynı kuralı izliyor.
- ENG 0.8 Adım 6: yerel mutasyon ölçümü yalnız güvenlik çekirdeği modüllerinde; diğer modüller CI'ın değişen kod ölçümüne kalır.
- Profile şu alanlar eklendi: `risk_tier`, `team_size`, `versioning`, `tenants_live`, `commands`.

### Düzeltildi (iki belge arasındaki tutarsızlıklar)
- TEN-03 (RLS) ENG'de P1, GOLIVE GL-DATA-06'da P0 idi. Artık ikisinde de aynı kural geçerli: `tenants_live > 1` ya da `production` ise P0.
- GL-SEC-01 ve GL-EDGE-03 yalnız `301` kabul ediyordu. Caddy ve modern proxy'ler `308` döndürüyor; ikisi de kabul ediliyor.
- GL-PRE-03 ve DOC-05 yalnız SemVer istiyordu. Artık SemVer **ya da** CalVer kabul ediliyor; sürekli dağıtılan SaaS için CalVer yaygın.
- GL-PRE-01'deki boş alan denetimi belgenin kendi Ek B şablonunda kırılıyordu (`DB_ID: ""`). Boş alan yerine `n/a` yazılması kuralı getirildi.
- GL-LEGAL-01: hangi katmanda ertelenebileceği netleştirildi. Kullanıcı hesapları da kişisel veri sayılıyor.

## 2.0.0 — 2026-12-18
İlk yayımlanan sürüm (ENG ve GOLIVE). Ayrıntı her belgenin kendi değişiklik kaydında.
