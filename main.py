import streamlit as st
import numpy as np
import pandas as pd

from pathlib import Path

from data.coordinates import okul_adresleri
from core.ant_algorithm import run_aco
from core.google_maps import (
    koordinatlari_yukle,
    mesafe_matrisi_yukle
)

from core.osrm import rota_bilgilerini_al
from visual.google_map import google_harita
from visual.plotting import plot_convergence
from config import ACO_CONFIG


st.set_page_config(
    page_title="Konya Kitap Dağıtım Sistemi",
    page_icon="📚",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent

css_dosyasi = BASE_DIR / "visual/style.css"

if css_dosyasi.exists():
    with open(css_dosyasi, encoding="utf-8") as dosya:
        st.markdown(
            f"<style>{dosya.read()}</style>",
            unsafe_allow_html=True
        )

varsayilanlar = {
    "en_iyi_yol": None,
    "en_iyi_mesafe": None,
    "iterasyon_sonuclari": [],
    "koordinatlar": {},
    "mesafe_matrisi": None,
    "rota_bilgileri": None
}

for anahtar, deger in varsayilanlar.items():
    if anahtar not in st.session_state:
        st.session_state[anahtar] = deger


if (BASE_DIR / "data/koordinatlar.json").exists():
    st.session_state.koordinatlar = koordinatlari_yukle()


if (BASE_DIR / "data/mesafe_matrisi.npy").exists():

    matris = mesafe_matrisi_yukle()
    n = len(okul_adresleri)

    if matris.shape == (n, n):

        maske = ~np.eye(n, dtype=bool)

        if (
            np.all(np.isfinite(matris[maske]))
            and np.all(matris[maske] > 0)
        ):
            np.fill_diagonal(matris, np.inf)
            st.session_state.mesafe_matrisi = matris


def okul_adi(indeks):
    return okul_adresleri[indeks].split(",")[0]


def okul_tablosu():

    satirlar = []

    for indeks, adres in okul_adresleri.items():

        konum = st.session_state.koordinatlar.get(indeks)

        satirlar.append({
            "No": indeks,
            "Kurum": okul_adi(indeks),
            "Enlem": konum[1][0] if konum else None,
            "Boylam": konum[1][1] if konum else None
        })

    return pd.DataFrame(satirlar)


def rota_hesapla(parametreler):

    if st.session_state.mesafe_matrisi is None:
        st.error("Mesafe matrisi henüz oluşturulmadı.")
        return

    st.session_state.rota_bilgileri = None

    with st.spinner("En uygun rota hesaplanıyor..."):

        yol, mesafe, sonuclar = run_aco(
            st.session_state.mesafe_matrisi,
            **parametreler
        )

        st.session_state.en_iyi_yol = [
            int(i) for i in yol
        ]

        st.session_state.en_iyi_mesafe = float(mesafe)

        st.session_state.iterasyon_sonuclari = sonuclar

    st.success("ACO rota hesaplaması tamamlandı.")

    with st.spinner("Gerçek karayolu güzergâhı alınıyor..."):

        try:

            st.session_state.rota_bilgileri = (
                rota_bilgilerini_al(
                    st.session_state.en_iyi_yol,
                    okul_adresleri
                )
            )

        except Exception as hata:
            st.warning(
                f"ACO tamamlandı ancak rota çizilemedi: {hata}"
            )


def rota_tablosu():

    yol = st.session_state.en_iyi_yol

    if yol is None:
        return

    satirlar = []

    for sira, indeks in enumerate(yol):

        satirlar.append({
            "Sıra": sira,
            "Kurum": okul_adi(indeks),
            "Durum": (
                "Başlangıç" if sira == 0
                else "Dönüş" if sira == len(yol) - 1
                else "Dağıtım"
            )
        })

    st.dataframe(
        pd.DataFrame(satirlar),
        use_container_width=True,
        hide_index=True
    )


with st.sidebar:

    st.title("KONYA")
    st.caption("Akıllı Kitap Dağıtım Sistemi")

    sayfa = st.radio(
        "Menü",
        [
            "Genel Bakış",
            "Rota Planlama",
            "Dağıtım Noktaları",
            "ACO Analizi",
            "Mesafe Matrisi",
            "Proje Hakkında"
        ],
        index=1
    )

    st.divider()

    st.caption("SİSTEM DURUMU")

    if st.session_state.koordinatlar:
        st.success("Koordinatlar hazır")
    else:
        st.warning("Koordinatlar eksik")

    if st.session_state.mesafe_matrisi is not None:
        st.success("Mesafe matrisi hazır")
    else:
        st.warning("Mesafe matrisi bekleniyor")

    st.divider()

    st.caption("Karınca Kolonisi Optimizasyonu")
    st.caption("2026 | Konya")


if sayfa == "Genel Bakış":

    st.title("Genel Bakış")

    st.write(
        "Konya İl Millî Eğitim Müdürlüğü kitap "
        "dağıtım rotası optimizasyon sistemi."
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Dağıtım Merkezi", 1)
    c2.metric("Toplam Okul", 15)
    c3.metric("Toplam Konum", 16)

    mesafe = st.session_state.en_iyi_mesafe

    c4.metric(
        "En İyi Mesafe",
        f"{mesafe:.2f} km" if mesafe is not None else "—"
    )

    st.subheader("Dağıtım Ağı")

    google_harita(
        st.session_state.koordinatlar,
        st.session_state.en_iyi_yol,
        st.session_state.rota_bilgileri
    )


elif sayfa == "Rota Planlama":

    st.title("Rota Planlama")

    st.caption(
        "Karınca Kolonisi Optimizasyonu ile "
        "kitap dağıtım güzergâhının belirlenmesi."
    )

    c1, c2, c3, c4 = st.columns(4)

    mesafe = st.session_state.en_iyi_mesafe
    rota = st.session_state.rota_bilgileri

    c1.metric("Dağıtım Noktası", 15)

    c2.metric(
        "Toplam Mesafe",
        f"{mesafe:.2f} km" if mesafe is not None else "—"
    )

    c3.metric(
        "Tahmini Süre",
        f"{rota['toplam_sure'] / 60:.2f} saat"
        if rota else "—"
    )

    c4.metric(
        "Rota Durumu",
        "Hazır" if rota else "Bekleniyor"
    )

    sol, sag = st.columns([1, 3])

    with sol:

        st.subheader("Dağıtım Noktaları")

        arama = st.text_input(
            "Okul ara",
            placeholder="Okul adı..."
        )

        with st.container(height=430):

            for indeks in okul_adresleri:

                ad = okul_adi(indeks)

                if arama.lower() not in ad.lower():
                    continue

                if indeks == 0:
                    st.markdown(f"**🏢 {ad}**")
                else:
                    st.markdown(f"**{indeks}. {ad}**")

                st.caption(
                    okul_adresleri[indeks].split(",")[-2]
                    .strip()
                )

                st.divider()

        if st.button(
            "Rotayı Hesapla",
            type="primary",
            use_container_width=True,
            disabled=(
                st.session_state.mesafe_matrisi is None
            )
        ):

            rota_hesapla(ACO_CONFIG)
            st.rerun()

    with sag:

        st.subheader("Dağıtım Haritası")

        google_harita(
            st.session_state.koordinatlar,
            st.session_state.en_iyi_yol,
            st.session_state.rota_bilgileri
        )

    if st.session_state.mesafe_matrisi is None:

        st.warning(
            "Rotanın hesaplanabilmesi için gerçek "
            "mesafe matrisi oluşturulmalıdır."
        )

    if st.session_state.en_iyi_yol is not None:

        st.subheader("Optimize Edilmiş Ziyaret Sırası")

        rota_tablosu()


elif sayfa == "Dağıtım Noktaları":

    st.title("Dağıtım Noktaları")

    st.caption(
        "Konya İl Millî Eğitim Müdürlüğü ve "
        "15 farklı ilçedeki okul."
    )

    st.dataframe(
        okul_tablosu(),
        use_container_width=True,
        hide_index=True
    )

    google_harita(
        st.session_state.koordinatlar
    )


elif sayfa == "ACO Analizi":

    st.title("Karınca Kolonisi Analizi")

    st.caption(
        "Algoritma parametrelerinin rota üzerindeki "
        "etkisinin incelenmesi."
    )

    sol, sag = st.columns([1, 2])

    with sol:

        st.subheader("Algoritma Parametreleri")

        karinca_sayisi = st.slider(
            "Karınca Sayısı", 1, 100, 10
        )

        iterasyon_sayisi = st.slider(
            "İterasyon Sayısı", 1, 200, 30
        )

        alpha = st.slider(
            "Alpha (Feromon Etkisi)",
            0.0, 5.0, 1.0, 0.1
        )

        beta = st.slider(
            "Beta (Mesafe Etkisi)",
            0.0, 10.0, 2.0, 0.1
        )

        buharlasma_orani = st.slider(
            "Feromon Buharlaşma Oranı",
            0.01, 0.99, 0.50, 0.01
        )

        feromon_katkisi = st.number_input(
            "Feromon Katkısı",
            min_value=0.1,
            value=1.0
        )

        parametreler = {
            "karinca_sayisi": karinca_sayisi,
            "iterasyon_sayisi": iterasyon_sayisi,
            "alpha": alpha,
            "beta": beta,
            "buharlasma_orani": buharlasma_orani,
            "feromon_katkisi": feromon_katkisi
        }

        if st.button(
            "Algoritmayı Çalıştır",
            type="primary",
            use_container_width=True,
            disabled=(
                st.session_state.mesafe_matrisi is None
            )
        ):

            rota_hesapla(parametreler)

    with sag:

        st.subheader("Yakınsama Grafiği")

        sonuclar = st.session_state.iterasyon_sonuclari

        if len(sonuclar) > 0:

            grafik = pd.DataFrame({
                "İterasyon": range(
                    1, len(sonuclar) + 1
                ),
                "En İyi Mesafe (km)": sonuclar
            })

            st.line_chart(
                grafik,
                x="İterasyon",
                y="En İyi Mesafe (km)",
                color="#2AA7A1"
            )

            st.metric(
                "En İyi Rota Mesafesi",
                f"{st.session_state.en_iyi_mesafe:.2f} km"
            )

        else:

            st.info(
                "Grafiği görüntülemek için "
                "algoritmayı çalıştırın."
            )


elif sayfa == "Mesafe Matrisi":

    st.title("Mesafe Matrisi")

    st.caption(
        "Google Maps Routes API üzerinden elde edilen "
        "gerçek karayolu mesafeleri (km)."
    )

    matris = st.session_state.mesafe_matrisi

    if matris is not None:

        etiketler = [
            okul_adi(i)
            for i in range(len(okul_adresleri))
        ]

        gosterilecek_matris = matris.copy()

        np.fill_diagonal(gosterilecek_matris, 0)

        tablo = pd.DataFrame(
            gosterilecek_matris,
            index=etiketler,
            columns=etiketler
        )

        st.dataframe(
            tablo.round(2),
            use_container_width=True
        )

        st.download_button(
            "Mesafe Matrisini İndir",
            tablo.to_csv().encode("utf-8-sig"),
            file_name="mesafe_matrisi.csv",
            mime="text/csv"
        )

    else:

        st.warning(
            "Mesafe matrisi henüz oluşturulmadı."
        )


elif sayfa == "Proje Hakkında":

    st.title("Proje Hakkında")

    st.markdown("""
    ### Konya Kitap Dağıtım Rotası Optimizasyonu

    **Öğrenci No:** 2312721079

    **Senaryo:** 9

    **Yöntem:** Karınca Kolonisi Optimizasyonu (ACO)

    ### Projenin Amacı

    Konya İl Millî Eğitim Müdürlüğünden başlayarak
    farklı ilçelerdeki 15 okula kitap dağıtımı yapılması
    ve başlangıç noktasına geri dönülmesi için toplam
    karayolu mesafesini azaltan bir güzergâhın
    belirlenmesi amaçlanmaktadır.

    ### Kullanılan Teknolojiler

    - Python
    - NumPy
    - Pandas
    - Streamlit
    - Google Maps Geocoding API
    - Google Maps Routes API
    - Google Maps JavaScript API
    """)