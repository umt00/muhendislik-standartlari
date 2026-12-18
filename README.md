# Mühendislik Standartları

Projeden bağımsız iki yönerge, ajanlar için kısa bir kart ve bu kuralları otomatik denetleyen bir araç.
İnsan mühendisler ve AI ajanları (Claude Code, Codex vb.) için yazıldı.

| Dosya | Ne işe yarar | Kim, ne zaman okur |
|---|---|---|
| [`AJAN-KARTI.md`](AJAN-KARTI.md) | Ajan kuralları, görev akışı, risk katmanı, değişiklik türü tablosu (1–2 sayfa) | Ajan, **her görevin başında** |
| [`Muhendislik-Yonergesi.md`](Muhendislik-Yonergesi.md) (ENG 2.1) | Yazılımın nasıl inşa edileceği: 23 bölüm, her madde Kural · Neden · Doğrula · Tuzaklar | Tasarım, yazım ve inceleme sırasında; kartın yönlendirdiği bölüm |
| [`Canliya-Alma-Yonergesi.md`](Canliya-Alma-Yonergesi.md) (GOLIVE 2.1) | Sürüm öncesi, canlıya geçiş ve geçiş sonrası runbook | Her sürümde |
| [`sablonlar/`](sablonlar/) | Proje profili, sürüm profili, uyum listesi, ADR, PR şablonu, CLAUDE.md eki, CI örneği | Projeye uyarlarken |
| [`araclar/checklist_denetle.py`](araclar/checklist_denetle.py) | Uyum listesini ENG kurallarına göre denetler (P0, istisna, kanıt) | CI'da ve sürüm öncesinde |

## Bir projeye uyarlama (5 adım)

1. **Kopyala:** bu reponun içeriğini projede `docs/standartlar/` altına koy. Ya da git submodule olarak ekle; böylece sürüm takibi kolaylaşır.
2. **Profili doldur:** `sablonlar/project-profile.yaml` → `docs/project-profile.yaml`. Boş alan bırakma; projede karşılığı olmayan alana `n/a` yaz. Özellikle `risk_tier`, `team_size` ve `features.*` alanlarını doldur.
3. **Uyum listesini başlat:** `sablonlar/production-checklist.md` → `docs/production-checklist.md`. Profile göre uygulanan her maddeyi listele, uygulanmayanlara N/A ve profil gerekçesi yaz.
4. **Ajana bağla:** `sablonlar/CLAUDE-eki.md` içeriğini projenin `CLAUDE.md` (ya da `AGENTS.md`) dosyasına ekle. Ajan böylece her oturumda kartı okur.
5. **Zorla:** `sablonlar/ci-uyum-denetimi.yml` adımını CI'a ekle ve toplayıcı kontrolü (ör. `ci-ok`) branch protection'da zorunlu yap. Ayrıca `sablonlar/pull_request_template.md` → `.github/pull_request_template.md`.

> **Neden 5. adım şart:** bir doküman okunur ama hiçbir şeyi zorlamaz. Ajanın da insanın da adım atlamasını CI, şablonlar ve hook'lar engeller (ENG 0.14).

## Risk katmanı, kısaca

| `risk_tier` | Ne demek | Açık P0 |
|---|---|---|
| `demo` | Yalnız uydurma veri | Yazılı `İSTİSNA(...)` kaydıyla ertelenebilir (güvenlik çekirdeği hariç) |
| `pilot` | Az sayıda gerçek kullanıcı, dost müşteri | Aynı kural; istisnanın süresi en geç production'a geçiş |
| `production` | Genel kullanım | Yok |

Ayrıntı: ENG 0.13 ve GOLIVE 0.2/0.4.

## Aracı kullanma

```bash
python3 araclar/checklist_denetle.py docs/production-checklist.md --katman pilot
python3 -m unittest discover -s araclar   # aracın kendi testleri
```

Çıkış kodları: `0` geçti, `1` engel var, `2` dosya ya da biçim hatası.
Araç yalnız standart kütüphane kullanır ve Python 3.10 ile üstünde çalışır.
Tablo başlıklarını esnek okur: `ID` ya da `Madde`, `Öncelik` ya da `Ö`, `Durum`, `Kanıt…`.

## Sürümleme ve katkı

- Sürüm numaraları SemVer: belgenin yapısı değişirse major, yeni madde ya da kural gelirse minor, düzeltme ise patch.
- Her projenin sonunda öğrenilen tuzaklar ilgili maddenin "Tuzaklar" alanına işlenir (ENG PROC-05).
- Değişiklik geçmişi [`CHANGELOG.md`](CHANGELOG.md) dosyasında.
- Bu repoyu kullanan bir proje kendi kopyasını **değiştirmez**. Projeye özel sapmalar o projede ADR ile kaydedilir.
