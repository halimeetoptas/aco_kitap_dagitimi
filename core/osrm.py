import requests
import numpy as np

from core.google_maps import koordinatlari_yukle


def mesafe_matrisi_olustur():
    koordinatlar = koordinatlari_yukle()

    noktalar = ";".join(
        f"{konum[1][1]},{konum[1][0]}"
        for _, konum in sorted(koordinatlar.items())
    )

    url = (
        "https://router.project-osrm.org/"
        f"table/v1/driving/{noktalar}"
    )

    cevap = requests.get(
        url,
        params={"annotations": "distance"},
        timeout=60
    )

    cevap.raise_for_status()

    veri = cevap.json()

    if veri.get("code") != "Ok":
        raise ValueError("Mesafe matrisi alınamadı.")

    matris = np.array(
        veri["distances"], dtype=float
    ) / 1000

    np.fill_diagonal(matris, np.inf)

    maske = ~np.eye(len(matris), dtype=bool)

    if not np.all(np.isfinite(matris[maske])):
        raise ValueError("Eksik mesafeler var.")

    if not np.all(matris[maske] > 0):
        raise ValueError("Geçersiz mesafeler var.")

    np.save("data/mesafe_matrisi.npy", matris)

    print("OSRM mesafe matrisi oluşturuldu.")
    print(matris.shape)

    return matris
def rota_bilgilerini_al(yol, okul_adresleri=None):
    koordinatlar = koordinatlari_yukle()

    noktalar = ";".join(
        f"{koordinatlar[i][1][1]},{koordinatlar[i][1][0]}"
        for i in yol
    )

    url = (
        "https://router.project-osrm.org/"
        f"route/v1/driving/{noktalar}"
    )

    cevap = requests.get(
        url,
        params={
            "overview": "full",
            "geometries": "polyline",
            "steps": "false"
        },
        timeout=60
    )

    cevap.raise_for_status()

    veri = cevap.json()

    if veri.get("code") != "Ok":
        raise ValueError("Rota bulunamadı.")

    rota = veri["routes"][0]

    return {
        "yol": [int(i) for i in yol],
        "toplam_mesafe": rota["distance"] / 1000,
        "toplam_sure": rota["duration"] / 60,
        "rotalar": [
            {
                "polyline": rota["geometry"]
            }
        ]
    }