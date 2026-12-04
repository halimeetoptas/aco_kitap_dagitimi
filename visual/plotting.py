
import folium
import matplotlib.pyplot as plt

from folium.plugins import Fullscreen
from html import escape


# Konya haritasinin baslangic merkezi
KONYA_MERKEZ = (37.8746, 32.4932)

# Tasarim renkleri
ANA_RENK = "#0F5D46"
ROTA_RENGI = "#2AA7A1"
ALTIN_RENK = "#C9A227"
METIN_RENGI = "#1F2937"


# ==========================================
# ETKILESIMLI HARITA
# ==========================================

def yol_gorsellestir(
    yol=None,
    koordinatlar=None,
    rota_koordinatlari=None
):

    harita = folium.Map(
    location=KONYA_MERKEZ,
    zoom_start=8,
    tiles="OpenStreetMap",
    zoom_control=True,
    control_scale=True
)

    # Acik renkli harita katmani
    folium.TileLayer(
        tiles=(
            "https://basemaps.cartocdn.com/"
            "light_all/{z}/{x}/{y}.png"
        ),
        attr="&copy; OpenStreetMap contributors &copy; CARTO",
        name="Sade Harita",
        max_zoom=19
    ).add_to(harita)

   
    # Tam ekran butonu
    Fullscreen(
        position="topright",
        title="Tam ekran",
        title_cancel="Tam ekrandan cik"
    ).add_to(harita)

    # Gercek rota mevcutsa haritada ciz
    if rota_koordinatlari is not None:

        if len(rota_koordinatlari) > 0:

            # Beyaz dis cizgi
            folium.PolyLine(
                locations=rota_koordinatlari,
                color="#FFFFFF",
                weight=9,
                opacity=0.95
            ).add_to(harita)

            # Turkuaz rota
            folium.PolyLine(
                locations=rota_koordinatlari,
                color=ROTA_RENGI,
                weight=5,
                opacity=0.95,
                tooltip="Kitap dağıtım rotası"
            ).add_to(harita)

    # Okul koordinatlari mevcutsa
    if koordinatlar:

        for indeks, (ad, konum) in koordinatlar.items():

            enlem, boylam = konum

            if indeks == 0:

                renk = ALTIN_RENK
                etiket = "M"
                durum = "Dağıtım merkezi"

            else:

                renk = ANA_RENK
                durum = "Okul"

                if yol is not None and indeks in yol:
                    etiket = list(yol).index(indeks)
                else:
                    etiket = indeks

            # Ozel harita isaretcisi
            marker_html = f"""
            <div style="
                background: {renk};
                color: white;
                width: 34px;
                height: 34px;
                border: 3px solid white;
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                font-family: Arial, sans-serif;
                font-size: 13px;
                font-weight: bold;
                box-shadow: 0 3px 12px rgba(0,0,0,0.22);
            ">
                {etiket}
            </div>
            """

            # Okul bilgi karti
            popup_html = f"""
            <div style="
                width: 230px;
                padding: 12px;
                font-family: Arial, sans-serif;
                color: {METIN_RENGI};
            ">

                <div style="
                    color: {ROTA_RENGI};
                    font-size: 11px;
                    font-weight: bold;
                    letter-spacing: 1px;
                    margin-bottom: 8px;
                ">
                    {durum.upper()}
                </div>

                <div style="
                    font-size: 16px;
                    font-weight: bold;
                    line-height: 1.5;
                ">
                    {escape(ad)}
                </div>

                <hr style="
                    border: 0;
                    border-top: 1px solid #E5EAE6;
                ">

                <div style="
                    font-size: 12px;
                    color: #84918A;
                ">
                    Konya Kitap Dağıtım Sistemi
                </div>

                <p style="font-size: 12px;">
                    Enlem: {enlem:.5f}<br>
                    Boylam: {boylam:.5f}
                </p>

            </div>
            """

            folium.Marker(
                location=[enlem, boylam],

                icon=folium.DivIcon(
                    html=marker_html,
                    icon_size=(34, 34),
                    icon_anchor=(17, 17)
                ),

                popup=folium.Popup(
                    popup_html,
                    max_width=280
                ),

                tooltip=ad

            ).add_to(harita)

        # Tum konumlari haritaya sigdir
        sinirlar = [
            konum
            for ad, konum in koordinatlar.values()
        ]

        harita.fit_bounds(
            sinirlar,
            padding=(45, 45)
        )

    # Harita katmanlari arasinda gecis
    folium.LayerControl(
        position="topright"
    ).add_to(harita)

    return harita



def plot_convergence(
    best_distances,
    kaydet=False,
    dosya_yolu=None
):

    fig, ax = plt.subplots(figsize=(10, 4))

    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    iterasyonlar = range(
        1,
        len(best_distances) + 1
    )

    # Mesafe cizgisi
    ax.plot(
        iterasyonlar,
        best_distances,
        color=ROTA_RENGI,
        linewidth=2.8,
        marker="o",
        markersize=3
    )

    # Grafik dolgu rengi
    ax.fill_between(
        iterasyonlar,
        best_distances,
        alpha=0.10,
        color=ROTA_RENGI
    )

    ax.set_xlabel(
        "İterasyon",
        color="#84918A"
    )

    ax.set_ylabel(
        "En iyi mesafe (km)",
        color="#84918A"
    )

    ax.set_title(
        "İterasyon Performansı",
        fontsize=14,
        fontweight="bold",
        color=METIN_RENGI,
        loc="left",
        pad=20
    )

    ax.grid(
        axis="y",
        color="#E5EAE6",
        linestyle="--",
        alpha=0.8
    )

    # Grafik cerceveleri
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color("#E5EAE6")

    ax.tick_params(
        axis="both",
        colors="#84918A",
        length=0
    )

    plt.tight_layout()

    # Grafik dosyasini kaydet
    if kaydet and dosya_yolu:

        fig.savefig(
            dosya_yolu,
            dpi=300,
            bbox_inches="tight"
        )

    return fig
