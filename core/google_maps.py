import os
import json
import time
import requests
import numpy as np

from pathlib import Path
from dotenv import load_dotenv
from urllib.parse import quote

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")

KOORDINAT_DOSYASI = DATA_DIR / "koordinatlar.json"
MESAFE_DOSYASI = DATA_DIR / "mesafe_matrisi.npy"
ROTA_DOSYASI = DATA_DIR / "rota_bilgileri.json"


def api_kontrol():
    if not API_KEY:
        raise ValueError("API anahtarı bulunamadı.")


def hata_kontrol(cevap):
    if cevap.status_code != 200:
        hata = cevap.text.replace(API_KEY, "[GIZLI]")

        raise RuntimeError(
            f"API hatası: {cevap.status_code}\n{hata}"
        )


def json_kaydet(veri, dosya_yolu):
    with open(dosya_yolu, "w", encoding="utf-8") as dosya:
        json.dump(veri, dosya, ensure_ascii=False, indent=4)


def json_yukle(dosya_yolu):
    if Path(dosya_yolu).exists():
        with open(dosya_yolu, "r", encoding="utf-8") as dosya:
            return json.load(dosya)

    return {}


def koordinat_al(adres):
    api_kontrol()

    url = (
        "https://geocode.googleapis.com/v4/"
        f"geocode/address/{quote(adres, safe='')}"
    )

    headers = {
        "X-Goog-Api-Key": API_KEY
    }

    params = {
        "languageCode": "tr",
        "regionCode": "TR"
    }

    cevap = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=30
    )

    hata_kontrol(cevap)

    sonuclar = cevap.json().get("results", [])

    if not sonuclar:
        raise ValueError(f"Adres bulunamadı: {adres}")

    sonuc = sonuclar[0]
    konum = sonuc["location"]

    return {
        "enlem": konum["latitude"],
        "boylam": konum["longitude"],
        "adres": sonuc.get("formattedAddress", ""),
        "place_id": sonuc.get("placeId", "")
    }


def koordinatlari_al(okul_adresleri):
    koordinatlar = {}

    for indeks, adres in okul_adresleri.items():
        sonuc = koordinat_al(adres)

        koordinatlar[indeks] = (
            adres.split(",")[0],
            (sonuc["enlem"], sonuc["boylam"])
        )

        print(f"{indeks} - {adres}")
        print("Koordinat:", koordinatlar[indeks][1])

    return koordinatlar


def koordinatlari_kaydet(
    okul_adresleri,
    dosya_yolu=KOORDINAT_DOSYASI
):
    kayit = {}

    for indeks, adres in okul_adresleri.items():

        sonuc = koordinat_al(adres)

        kayit[str(indeks)] = {
            "ad": adres.split(",")[0],
            "enlem": sonuc["enlem"],
            "boylam": sonuc["boylam"],
            "adres": sonuc["adres"],
            "place_id": sonuc["place_id"]
        }

        print(f"{indeks} - {adres}")
        print("Adres:", sonuc["adres"])
        print("Koordinat:", sonuc["enlem"], sonuc["boylam"])

        time.sleep(0.2)

    json_kaydet(kayit, dosya_yolu)

    return koordinatlari_yukle(dosya_yolu)


def koordinatlari_yukle(
    dosya_yolu=KOORDINAT_DOSYASI
):
    veri = json_yukle(dosya_yolu)

    koordinatlar = {}

    for indeks, bilgi in veri.items():

        koordinatlar[int(indeks)] = (
            bilgi["ad"],
            (bilgi["enlem"], bilgi["boylam"])
        )

    return koordinatlar


def mesafe_al(baslangic, hedef):
    api_kontrol()

    url = (
        "https://routes.googleapis.com/"
        "directions/v2:computeRoutes"
    )

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": API_KEY,
        "X-Goog-FieldMask": (
            "routes.distanceMeters,"
            "routes.duration,"
            "routes.polyline.encodedPolyline"
        )
    }

    body = {
        "origin": {
            "address": baslangic
        },
        "destination": {
            "address": hedef
        },
        "travelMode": "DRIVE",
        "routingPreference": "TRAFFIC_UNAWARE",
        "languageCode": "tr",
        "units": "METRIC"
    }

    cevap = requests.post(
        url,
        headers=headers,
        json=body,
        timeout=30
    )

    hata_kontrol(cevap)

    rotalar = cevap.json().get("routes", [])

    if not rotalar:
        raise ValueError("Rota bulunamadı.")

    rota = rotalar[0]

    return {
        "mesafe_km": rota["distanceMeters"] / 1000,
        "sure_dakika": float(
            rota["duration"].replace("s", "")
        ) / 60,
        "polyline": rota["polyline"]["encodedPolyline"]
    }


def mesafe_matrisi_olustur(
    okul_adresleri,
    dosya_yolu=MESAFE_DOSYASI
):
    n = len(okul_adresleri)

    matris = np.full((n, n), np.inf, dtype=float)

    for i, baslangic in okul_adresleri.items():

        for j, hedef in okul_adresleri.items():

            if i == j:
                continue

            sonuc = mesafe_al(baslangic, hedef)

            matris[i][j] = sonuc["mesafe_km"]

            print(
                f"{i} -> {j}: "
                f"{sonuc['mesafe_km']:.3f} km"
            )

            time.sleep(0.2)

    np.save(dosya_yolu, matris)

    print("Mesafe matrisi tamamlandı.")

    return matris


def mesafe_matrisi_yukle(
    dosya_yolu=MESAFE_DOSYASI
):
    return np.load(dosya_yolu)


def rota_bilgilerini_al(
    yol,
    okul_adresleri,
    dosya_yolu=ROTA_DOSYASI
):
    yol = [int(i) for i in yol]

    rota_bilgileri = []

    toplam_sure = 0
    toplam_mesafe = 0

    for i in range(len(yol) - 1):

        a = yol[i]
        b = yol[i + 1]

        sonuc = mesafe_al(
            okul_adresleri[a],
            okul_adresleri[b]
        )

        toplam_mesafe += sonuc["mesafe_km"]
        toplam_sure += sonuc["sure_dakika"]

        rota_bilgileri.append({
            "baslangic": a,
            "hedef": b,
            "mesafe_km": sonuc["mesafe_km"],
            "sure_dakika": sonuc["sure_dakika"],
            "polyline": sonuc["polyline"]
        })

    veri = {
        "yol": yol,
        "toplam_mesafe": toplam_mesafe,
        "toplam_sure": toplam_sure,
        "rotalar": rota_bilgileri
    }

    json_kaydet(veri, dosya_yolu)

    return veri