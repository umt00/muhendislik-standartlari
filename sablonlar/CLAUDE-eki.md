<!-- Bu bloğu projenin CLAUDE.md (veya AGENTS.md) dosyasına ekleyin. Yolları projeye göre düzeltin. -->
## Mühendislik standartları (ENG 2.1 / GOLIVE 2.1)

- **Her görevin başında** `docs/standartlar/AJAN-KARTI.md` dosyasını oku ve oradaki akışı (ENG 0.8) adım atlamadan uygula. Tam yönergeleri (`docs/standartlar/Muhendislik-Yonergesi.md`, `docs/standartlar/Canliya-Alma-Yonergesi.md`) yalnız kartın yönlendirdiği bölüm için aç.
- Proje profili: `docs/project-profile.yaml` (risk katmanı: `risk_tier`). Uyum listesi: `docs/production-checklist.md`.
- Çelişkide sıra: kullanıcının açık talimatı → bu dosyadaki proje kararları → ajan kartı → tam yönergeler.
- Uyum listesini değiştirdiysen: `python3 docs/standartlar/araclar/checklist_denetle.py docs/production-checklist.md --katman <risk_tier>` geçmeli.
- Görev sonunda ENG Ek G biçiminde kısa rapor ver.
