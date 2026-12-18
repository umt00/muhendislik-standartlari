"""checklist_denetle.py testleri. Çalıştırma: python3 -m unittest discover -s araclar"""

import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import checklist_denetle as cd  # noqa: E402

BUGUN = date(2026, 12, 19)
ISTISNA = "İSTİSNA(katman=pilot; sahip=Ayşe; bitiş=2027-01-31; tetik=ikinci kiracı; telafi=tek kiracı)"


def tablo(*satirlar: str, baslik: str = "| ID | Madde | Ö | Durum | Kanıt / eksik | Hedef |") -> str:
    return "\n".join([baslik, "|---|---|---|---|---|---|", *satirlar]) + "\n"


def calistir(metin: str, katman: str = "pilot", p1_sert: bool = False) -> cd.Sonuc:
    return cd.denetle(cd.satirlari_oku(metin), katman, BUGUN, p1_sert)


class OkumaTestleri(unittest.TestCase):
    def test_ozet_tablosu_ve_kimliksiz_satirlar_atlanir(self):
        metin = (
            "| Öncelik | ✅ | ⚠️ |\n|---|---|---|\n| P0 | 50 | 9 |\n\n"
            + tablo("| BCK-01 yedek (demo) | x | P0 | ⚠️ | — | y |", "| CFG-01 | x | P0 | ✅ | test_a | z |")
        )
        satirlar = cd.satirlari_oku(metin)
        self.assertEqual([s.kimlik for s in satirlar], ["CFG-01"])
        self.assertEqual(satirlar[0].oncelik, "P0")

    def test_eng_sablonu_basliklari_madde_sutunuyla_okunur(self):
        metin = tablo("| AUTH-03 | P0 | ✅ | tests/t.py | — |", baslik="| Madde | Öncelik | Durum | Kanıt | Not / ADR |")
        satirlar = cd.satirlari_oku(metin)
        self.assertEqual((satirlar[0].kimlik, satirlar[0].kanit), ("AUTH-03", "tests/t.py"))


class KuralTestleri(unittest.TestCase):
    def test_kanitli_tamam_satiri_gecer(self):
        self.assertEqual(calistir(tablo("| CFG-01 | x | P0 | ✅ | test_a | z |")).engeller, [])

    def test_kanitsiz_tamam_engeldir(self):
        engel = calistir(tablo("| CFG-01 | x | P0 | ✅ | — | z |")).engeller
        self.assertEqual(engel, ["satır 3 CFG-01: ✅ ama kanıt boş"])

    def test_istisnasiz_acik_p0_engeldir(self):
        engel = calistir(tablo("| AUTH-03 | x | P0 | ⚠️ | kısmi | z |")).engeller
        self.assertEqual(engel, ["satır 3 AUTH-03: P0 açık ve İSTİSNA(...) kaydı yok"])

    def test_gecerli_istisnali_p0_pilotta_gecer(self):
        self.assertEqual(calistir(tablo(f"| AUTH-03 | x | P0 | ⚠️ | kısmi {ISTISNA} | z |")).engeller, [])

    def test_istisnali_p0_productionda_engeldir(self):
        engel = calistir(tablo(f"| AUTH-03 | x | P0 | ⚠️ | {ISTISNA} | z |"), katman="production").engeller
        self.assertEqual(engel, ["satır 3 AUTH-03: production katmanında P0 açık (⚠️)"])

    def test_cekirdek_madde_istisnayla_gecemez(self):
        engel = calistir(tablo(f"| AUTHZ-02 | x | P0 | ❌ | {ISTISNA} | z |")).engeller
        self.assertEqual(engel, ["satır 3 AUTHZ-02: güvenlik çekirdeği maddesi ertelenemez (ENG 0.13)"])

    def test_suresi_dolan_istisna_engeldir(self):
        eski = ISTISNA.replace("2027-01-31", "2026-12-18")
        engel = calistir(tablo(f"| AUTH-03 | x | P0 | ⚠️ | {eski} | z |")).engeller
        self.assertEqual(engel, ["satır 3 AUTH-03: istisnanın süresi 2026-12-18 tarihinde doldu"])

    def test_bitis_bugun_ise_hala_gecerli(self):
        bugun = ISTISNA.replace("2027-01-31", "2026-12-19")
        self.assertEqual(calistir(tablo(f"| AUTH-03 | x | P0 | ⚠️ | {bugun} | z |")).engeller, [])

    def test_eksik_alanli_istisna_engeldir(self):
        eksik = "İSTİSNA(katman=pilot; sahip=Ayşe; bitiş=2027-01-31)"
        engel = calistir(tablo(f"| AUTH-03 | x | P0 | ⚠️ | {eksik} | z |")).engeller
        self.assertEqual(engel, ["satır 3 AUTH-03: istisnada eksik alan: tetik, telafi"])

    def test_demo_istisnasi_pilot_denetiminde_gecmez(self):
        demo = ISTISNA.replace("katman=pilot", "katman=demo")
        engel = calistir(tablo(f"| AUTH-03 | x | P0 | ⚠️ | {demo} | z |")).engeller
        self.assertEqual(engel, ["satır 3 AUTH-03: istisna 'demo' katmanı için; denetlenen katman 'pilot'"])

    def test_pilot_istisnasi_demo_denetiminde_gecer(self):
        self.assertEqual(calistir(tablo(f"| AUTH-03 | x | P0 | ⚠️ | {ISTISNA} | z |"), katman="demo").engeller, [])

    def test_tekrar_eden_kimlik_engeldir(self):
        engel = calistir(tablo("| CFG-01 | x | P0 | ✅ | a | z |", "| CFG-01 | y | P1 | ✅ | b | z |")).engeller
        self.assertEqual(engel, ["satır 4 CFG-01: kimlik tekrar ediyor (ilk: satır 3)"])

    def test_tanimsiz_durum_engeldir(self):
        engel = calistir(tablo("| CFG-01 | x | P0 | tamam | a | z |")).engeller
        self.assertEqual(engel, ["satır 3 CFG-01: durum tanınmadı ('tamam'); ✅ ⚠️ ❌ 🔄 ➖ N/A kullanın"])

    def test_p1_baglantisiz_acik_uyari_sert_modda_engel(self):
        metin = tablo("| SES-04 | x | P1 | ⚠️ | kısmi | z |")
        self.assertEqual((len(calistir(metin).uyarilar), calistir(metin).engeller), (1, []))
        self.assertEqual(len(calistir(metin, p1_sert=True).engeller), 1)

    def test_p1_adr_baglantili_acik_uyarisiz(self):
        sonuc = calistir(tablo("| SES-04 | x | P1 | ⚠️ | ADR-0007 | z |"))
        self.assertEqual((sonuc.uyarilar, sonuc.engeller), ([], []))


class CliTestleri(unittest.TestCase):
    def test_cikis_kodlari(self):
        import tempfile

        with tempfile.TemporaryDirectory() as d:
            iyi = Path(d) / "iyi.md"
            iyi.write_text(tablo("| CFG-01 | x | P0 | ✅ | a | z |"), encoding="utf-8")
            kotu = Path(d) / "kotu.md"
            kotu.write_text(tablo("| CFG-01 | x | P0 | ❌ | a | z |"), encoding="utf-8")
            bos = Path(d) / "bos.md"
            bos.write_text("başlık yok\n", encoding="utf-8")
            args = ["--katman", "pilot", "--bugun", "2026-12-19"]
            self.assertEqual(cd.main([str(iyi), *args]), 0)
            self.assertEqual(cd.main([str(kotu), *args]), 1)
            self.assertEqual(cd.main([str(bos), *args]), 2)


if __name__ == "__main__":
    unittest.main()
