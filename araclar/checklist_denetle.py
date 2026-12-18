#!/usr/bin/env python3
"""Üretim uyum listesini (production-checklist.md) ENG 2.1 kurallarına göre denetler.

Kullanım:
    python3 checklist_denetle.py docs/production-checklist.md --katman pilot
    python3 checklist_denetle.py docs/production-checklist.md --katman production --p1-sert

Çıkış kodu: 0 = geçti, 1 = engel var, 2 = dosya/biçim hatası.

Kurallar (ENG 0.3, 0.13, Ek A):
  - P0 satırı ⚠️ veya ❌ ise geçerli bir İSTİSNA(...) kaydı olmalı; `production` katmanında hiç olmamalı.
  - İstisna: katman, sahip, bitiş (YYYY-MM-DD), tetik, telafi alanları zorunlu; bitiş geçmemiş olmalı;
    istisnanın katmanı denetlenen katmandan daha gevşek olamaz (pilot denetiminde katman=demo geçmez).
  - Güvenlik çekirdeği (ENG 0.13) maddeleri hiçbir katmanda istisnayla geçemez.
  - ✅ satırında kanıt boş olamaz.
  - Aynı kimlik iki kez geçemez.
  - P1 ⚠️/❌ satırında ADR veya issue bağlantısı yoksa uyarı (`--p1-sert` ile engel).

Yalnız standart kütüphane kullanır; Python 3.10+.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

KATMANLAR = ("demo", "pilot", "production")

# ENG 0.13: hiçbir katmanda ertelenemeyen P0'lar
CEKIRDEK = frozenset(
    """CFG-01 CFG-02 CFG-03 CFG-05 CFG-07 AUTH-02 AUTH-04 AUTH-05 SES-01 SES-02 SES-03
    AUTHZ-01 AUTHZ-02 AUTHZ-03 AUTHZ-04 AUTHZ-05 TEN-01 TEN-02 TEN-04 API-01 API-02 API-03
    FILE-01 FILE-02 FILE-03 FE-01 FE-03 PRIV-03 OBS-02 TEST-01 TEST-09 CI-01 CI-02 CI-03
    INFRA-01 INFRA-02 CODE-03 AI-01 AI-02 AI-03 AI-04""".split()
)

ID_DESENI = re.compile(r"^[A-Z][A-Z0-9]*-\d+[A-Za-z]?$")
ISTISNA_DESENI = re.compile(r"İSTİSNA\(([^)]*)\)")
ZORUNLU_ALANLAR = ("katman", "sahip", "bitiş", "tetik", "telafi")
BOS_KANIT = {"", "—", "-", "–", "yok", "n/a"}

ID_BASLIKLARI = ("id", "kimlik")
YEDEK_ID_BASLIKLARI = ("madde",)
ONCELIK_BASLIKLARI = ("öncelik", "ö", "p", "priority")
DURUM_BASLIKLARI = ("durum", "status")
KANIT_ONEKLERI = ("kanıt", "evidence")


@dataclass
class Satir:
    satir_no: int
    kimlik: str
    oncelik: str
    durum: str
    kanit: str
    tum_metin: str


@dataclass
class Sonuc:
    engeller: list[str] = field(default_factory=list)
    uyarilar: list[str] = field(default_factory=list)
    sayac: dict[str, int] = field(default_factory=dict)


def _hucreler(satir: str) -> list[str]:
    govde = satir.strip()
    if govde.startswith("|"):
        govde = govde[1:]
    if govde.endswith("|"):
        govde = govde[:-1]
    return [h.strip() for h in govde.split("|")]


def _sutun_bul(basliklar: list[str]) -> dict[str, int] | None:
    kucuk = [b.lower().strip("* ") for b in basliklar]

    def ilk(adaylar: tuple[str, ...]) -> int | None:
        for i, b in enumerate(kucuk):
            if b in adaylar:
                return i
        return None

    kimlik = ilk(ID_BASLIKLARI)
    if kimlik is None:
        kimlik = ilk(YEDEK_ID_BASLIKLARI)
    oncelik = ilk(ONCELIK_BASLIKLARI)
    durum = ilk(DURUM_BASLIKLARI)
    kanit = next((i for i, b in enumerate(kucuk) if b.startswith(KANIT_ONEKLERI)), None)
    if kimlik is None or oncelik is None or durum is None:
        return None
    return {"kimlik": kimlik, "oncelik": oncelik, "durum": durum, "kanit": kanit if kanit is not None else -1}


def satirlari_oku(metin: str) -> list[Satir]:
    satirlar: list[Satir] = []
    sutun: dict[str, int] | None = None
    onceki_tablo_satiri = False
    for no, ham in enumerate(metin.splitlines(), start=1):
        if not ham.lstrip().startswith("|"):
            sutun = None
            onceki_tablo_satiri = False
            continue
        hucre = _hucreler(ham)
        if not onceki_tablo_satiri:  # tablonun ilk satırı başlıktır
            sutun = _sutun_bul(hucre)
            onceki_tablo_satiri = True
            continue
        onceki_tablo_satiri = True
        if sutun is None or all(set(h) <= set("-: ") for h in hucre):
            continue
        if len(hucre) <= max(sutun.values()):
            continue
        kimlik = hucre[sutun["kimlik"]].strip("`* ")
        if not ID_DESENI.match(kimlik):
            continue
        satirlar.append(
            Satir(
                satir_no=no,
                kimlik=kimlik,
                oncelik=hucre[sutun["oncelik"]].strip("* ").upper(),
                durum=hucre[sutun["durum"]].strip("* "),
                kanit=hucre[sutun["kanit"]] if sutun["kanit"] >= 0 else "",
                tum_metin=ham,
            )
        )
    return satirlar


def _durum_turu(durum: str) -> str:
    if "✅" in durum:
        return "tamam"
    if "⚠" in durum:
        return "kismi"
    if "❌" in durum:
        return "yok"
    if "🔄" in durum:
        return "suruyor"
    if "➖" in durum or durum.upper().startswith("N/A"):
        return "na"
    return "bilinmiyor"


def istisna_coz(metin: str) -> dict[str, str] | None:
    eslesme = ISTISNA_DESENI.search(metin)
    if not eslesme:
        return None
    alanlar: dict[str, str] = {}
    for parca in eslesme.group(1).split(";"):
        if "=" in parca:
            anahtar, deger = parca.split("=", 1)
            alanlar[anahtar.strip().lower()] = deger.strip()
    return alanlar


def istisna_hatasi(alanlar: dict[str, str], katman: str, bugun: date) -> str | None:
    eksik = [a for a in ZORUNLU_ALANLAR if not alanlar.get(a)]
    if eksik:
        return f"istisnada eksik alan: {', '.join(eksik)}"
    if alanlar["katman"] not in KATMANLAR[:2]:
        return f"istisna katmanı demo veya pilot olmalı (yazılan: {alanlar['katman']})"
    if KATMANLAR.index(alanlar["katman"]) < KATMANLAR.index(katman):
        return f"istisna '{alanlar['katman']}' katmanı için; denetlenen katman '{katman}'"
    try:
        bitis = date.fromisoformat(alanlar["bitiş"])
    except ValueError:
        return f"istisna bitiş tarihi YYYY-MM-DD olmalı (yazılan: {alanlar['bitiş']})"
    if bitis < bugun:
        return f"istisnanın süresi {bitis.isoformat()} tarihinde doldu"
    return None


def denetle(satirlar: list[Satir], katman: str, bugun: date, p1_sert: bool = False) -> Sonuc:
    sonuc = Sonuc()
    gorulen: dict[str, int] = {}
    for s in satirlar:
        tur = _durum_turu(s.durum)
        sonuc.sayac[f"{s.oncelik}:{tur}"] = sonuc.sayac.get(f"{s.oncelik}:{tur}", 0) + 1
        yer = f"satır {s.satir_no} {s.kimlik}"

        if s.kimlik in gorulen:
            sonuc.engeller.append(f"{yer}: kimlik tekrar ediyor (ilk: satır {gorulen[s.kimlik]})")
        gorulen.setdefault(s.kimlik, s.satir_no)

        if tur == "bilinmiyor":
            sonuc.engeller.append(f"{yer}: durum tanınmadı ({s.durum!r}); ✅ ⚠️ ❌ 🔄 ➖ N/A kullanın")
            continue

        if tur == "tamam" and s.kanit.strip().strip("`* ").lower() in BOS_KANIT:
            sonuc.engeller.append(f"{yer}: ✅ ama kanıt boş")

        if s.oncelik == "P0" and tur in ("kismi", "yok", "suruyor"):
            alanlar = istisna_coz(s.tum_metin)
            if katman == "production":
                sonuc.engeller.append(f"{yer}: production katmanında P0 açık ({s.durum})")
            elif s.kimlik in CEKIRDEK:
                sonuc.engeller.append(f"{yer}: güvenlik çekirdeği maddesi ertelenemez (ENG 0.13)")
            elif alanlar is None:
                sonuc.engeller.append(f"{yer}: P0 açık ve İSTİSNA(...) kaydı yok")
            else:
                hata = istisna_hatasi(alanlar, katman, bugun)
                if hata:
                    sonuc.engeller.append(f"{yer}: {hata}")

        if s.oncelik == "P1" and tur in ("kismi", "yok"):
            if not re.search(r"ADR-\d+|#\d+|İSTİSNA\(", s.tum_metin):
                mesaj = f"{yer}: P1 açık ama ADR / issue / istisna bağlantısı yok"
                (sonuc.engeller if p1_sert else sonuc.uyarilar).append(mesaj)
    return sonuc


def main(argv: list[str] | None = None) -> int:
    ayr = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ayr.add_argument("dosya", type=Path)
    ayr.add_argument("--katman", choices=KATMANLAR, required=True, help="project.risk_tier")
    ayr.add_argument("--bugun", type=date.fromisoformat, default=date.today(), help="test için")
    ayr.add_argument("--p1-sert", action="store_true", help="P1 uyarılarını engel say")
    arg = ayr.parse_args(argv)

    try:
        metin = arg.dosya.read_text(encoding="utf-8")
    except OSError as hata:
        print(f"HATA: {hata}", file=sys.stderr)
        return 2
    satirlar = satirlari_oku(metin)
    if not satirlar:
        print("HATA: tabloda madde satırı bulunamadı (başlıklar: ID/Madde, Öncelik/Ö, Durum, Kanıt)", file=sys.stderr)
        return 2

    sonuc = denetle(satirlar, arg.katman, arg.bugun, arg.p1_sert)
    print(f"Denetlenen madde: {len(satirlar)} · katman: {arg.katman} · tarih: {arg.bugun.isoformat()}")
    for anahtar in sorted(sonuc.sayac):
        print(f"  {anahtar}: {sonuc.sayac[anahtar]}")
    for u in sonuc.uyarilar:
        print(f"UYARI  {u}")
    for e in sonuc.engeller:
        print(f"ENGEL  {e}")
    print("SONUÇ: " + ("GEÇTİ" if not sonuc.engeller else f"{len(sonuc.engeller)} ENGEL"))
    return 0 if not sonuc.engeller else 1


if __name__ == "__main__":
    sys.exit(main())
