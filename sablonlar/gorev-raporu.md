## Görev raporu — <görev başlığı>

- Durum: TAMAMLANDI | KISMİ | ENGELLENDİ
- Kabul kriterleri:
  1. ✅ <kriter> — test: <test adı>
  2. ❌ <kriter> — neden: …
- Değişiklik türleri (Ek C):
- Uygulanan ENG maddeleri:
- Çalıştırılan kapılar:
  | Kapı | Komut | Sonuç |
  |---|---|---|
  | Format | `ruff format --check .` | ✅ |
  | Lint | `ruff check .` | ✅ |
  | Tip | `mypy --strict src` | ✅ |
  | Testler | `pytest -q` | ✅ 412 geçti, 0 atlandı |
  | Coverage | `--cov-fail-under=<TABAN>` | ✅ %91 (taban %90) |
  | Secret | `gitleaks git --redact .` | ✅ 0 bulgu |
- Değişen dosyalar:
- Silinen / gevşetilen test: yok / [liste + gerekçe]
- Yeni bağımlılık: yok / [paket + CI-06 kontrolü]
- Varsayımlar ve açık sorular:
- Kapsam dışında fark edilenler (düzeltilmedi):
- Takip gerektirenler (issue / TODO(#…)):
