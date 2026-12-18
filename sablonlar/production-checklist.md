# Üretim Uyum Listesi — <proje>

- ENG sürümü: 2.1.0
- Profil: docs/project-profile.yaml
- Risk katmanı: pilot
- Son güncelleme: YYYY-MM-DD

Kurallar: Profile göre uygulanan her madde listelenir. Kanıt = test yolu, CI işi bağlantısı,
commit veya belge. ⚠️ satırı ADR + bitiş tarihi + issue ister; P0'da ⚠️ olmaz.

| Madde | Öncelik | Durum | Kanıt | Not / ADR |
|---|---|---|---|---|
| CFG-01 | P0 | ✅ | tests/test_settings.py::test_app_env_required | — |
| CFG-10 | P1 | ✅ | tests/test_flags.py | Bayrak envanteri: src/flags.py |
| TEN-01 | P0 | N/A | profil: features.multi_tenant=false | — |
| SES-04 | P1 | ⚠️ | — | ADR-0007 (localStorage + sıkı CSP), bitiş: 2027-03-01, #45 |
| AUTH-03 | P0 | ⚠️ | tests/test_login_enumeration.py | İSTİSNA(katman=pilot; sahip=Ad Soyad; bitiş=2027-01-31; tetik=ikinci kiracıdan önce; telafi=tek kiracı canlıda; adr=ADR-0009) |
| API-07 | P0 | ✅ | tests/test_text_normalization.py | — |
