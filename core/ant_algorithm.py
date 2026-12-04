
import numpy as np
import random

from core.matrix_utils import hesapla_cekicilik


# Olasilik hesaplama
def olasilik_hesapla(
    mevcut,
    ziyaret_edilmemisler,
    feromon,
    cekicilik,
    alpha,
    beta
):

    toplam = 0
    olasiliklar = {}

    for j in ziyaret_edilmemisler:

        deger = (
            (feromon[mevcut][j] ** alpha)
            *
            (cekicilik[mevcut][j] ** beta)
        )

        olasiliklar[j] = deger
        toplam += deger

    if toplam <= 0:

        for j in olasiliklar:
            olasiliklar[j] = 1 / len(olasiliklar)

    else:

        for j in olasiliklar:
            olasiliklar[j] /= toplam

    return olasiliklar


# Rulet tekerlegi secimi
def rulet_tekerlegi_secimi(olasilik_dict):

    r = random.random()
    toplam = 0

    for sehir, olasilik in olasilik_dict.items():

        toplam += olasilik

        if r < toplam:
            return sehir

    return list(olasilik_dict.keys())[-1]


# Karincanin rota olusturmasi
def karinca_gezi(
    baslangic,
    mesafe,
    feromon,
    alpha=1,
    beta=2
):

    n = len(mesafe)

    yol = [baslangic]
    toplam_uzunluk = 0

    cekicilik = hesapla_cekicilik(mesafe)

    while len(yol) < n:

        mevcut = yol[-1]

        ziyaret_edilmemisler = list(
            set(range(n)) - set(yol)
        )

        olasiliklar = olasilik_hesapla(
            mevcut,
            ziyaret_edilmemisler,
            feromon,
            cekicilik,
            alpha,
            beta
        )

        secilen = rulet_tekerlegi_secimi(
            olasiliklar
        )

        yol.append(secilen)

        toplam_uzunluk += mesafe[mevcut][secilen]

    # Baslangic noktasina geri don
    toplam_uzunluk += mesafe[yol[-1]][yol[0]]

    yol.append(yol[0])

    return yol, toplam_uzunluk


# Feromon guncelleme
def feromon_guncelle(
    feromon,
    yollar,
    buharlasma_orani=0.5,
    Q=1.0
):

    # Feromon buharlasmasi
    yeni_feromon = (
        (1 - buharlasma_orani) * feromon
    )

    # Yeni feromon katkisi
    for yol, uzunluk in yollar:

        for i in range(len(yol) - 1):

            a = yol[i]
            b = yol[i + 1]

            katki = Q / uzunluk

            yeni_feromon[a][b] += katki

    return yeni_feromon


# Karinca Kolonisi Algoritmasi
def run_aco(
    mesafe,
    karinca_sayisi=5,
    iterasyon_sayisi=20,
    alpha=1,
    beta=2,
    buharlasma_orani=0.5,
    feromon_katkisi=1
):

    mesafe = np.array(mesafe, dtype=float)

    if (
        mesafe.ndim != 2
        or mesafe.shape[0] != mesafe.shape[1]
        or len(mesafe) < 2
    ):
        raise ValueError("Geçersiz mesafe matrisi.")

    sehir_sayisi = len(mesafe)

    # Kosegen disindaki mesafeleri kontrol et
    maske = ~np.eye(sehir_sayisi, dtype=bool)

    if (
        not np.all(np.isfinite(mesafe[maske]))
        or np.any(mesafe[maske] <= 0)
    ):
        raise ValueError(
            "Konumlar arasındaki mesafeler "
            "sonlu ve pozitif olmalıdır."
        )

    np.fill_diagonal(mesafe, np.inf)

    if karinca_sayisi < 1 or iterasyon_sayisi < 1:
        raise ValueError("Karınca ve iterasyon sayısı pozitif olmalıdır.")

    if not 0 <= buharlasma_orani < 1:
        raise ValueError("Buharlaşma oranı 0 ile 1 arasında olmalıdır.")

    feromon = np.ones_like(mesafe) * 0.1

    en_iyi_yol = None

    en_kisa_mesafe = float("inf")

    iterasyon_en_iyiler = []

    for it in range(iterasyon_sayisi):

        yollar = []

        for _ in range(karinca_sayisi):

            yol, uzunluk = karinca_gezi(
                0,
                mesafe,
                feromon,
                alpha,
                beta
            )

            yollar.append((yol, uzunluk))

            if uzunluk < en_kisa_mesafe:

                en_kisa_mesafe = uzunluk
                en_iyi_yol = yol

        feromon = feromon_guncelle(
            feromon,
            yollar,
            buharlasma_orani,
            feromon_katkisi
        )

        iterasyon_en_iyiler.append(
            en_kisa_mesafe
        )

        print(
            f"İterasyon {it + 1}: "
            f"En kısa mesafe = "
            f"{en_kisa_mesafe:.2f} km"
        )

    return (
        en_iyi_yol,
        en_kisa_mesafe,
        iterasyon_en_iyiler
    )
