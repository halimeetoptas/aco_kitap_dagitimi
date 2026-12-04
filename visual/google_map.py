import json
import streamlit as st
import streamlit.components.v1 as components

from core.google_maps import API_KEY


def google_harita(
    koordinatlar,
    yol=None,
    rota_bilgileri=None
):
    if not API_KEY:
        st.error("Google Maps API anahtarı bulunamadı.")
        return

    noktalar = []

    for indeks, (ad, konum) in koordinatlar.items():

        noktalar.append({
            "id": int(indeks),
            "ad": ad,
            "lat": float(konum[0]),
            "lng": float(konum[1])
        })

    rotalar = []

    if rota_bilgileri:
        rotalar = rota_bilgileri.get("rotalar", [])

    noktalar_json = json.dumps(noktalar).replace(
        "<", "\\u003c"
    )

    rotalar_json = json.dumps(rotalar).replace(
        "<", "\\u003c"
    )

    yol_json = json.dumps(
        [int(i) for i in yol]
        if yol is not None else []
    )

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">

        <style>

            body {{
                margin: 0;
                padding: 0;
                font-family: Arial, sans-serif;
            }}

            #map {{
                width: 100%;
                height: 570px;
                border-radius: 16px;
                overflow: hidden;
            }}

        </style>

    </head>

    <body>

        <div id="map"></div>

        <script>

            const noktalar = {noktalar_json};
            const rotalar = {rotalar_json};
            const yol = {yol_json};

            function initMap() {{

                const map = new google.maps.Map(
                    document.getElementById("map"),
                    {{
                        center: {{
                            lat: 38.1,
                            lng: 32.5
                        }},

                        zoom: 8,
                        mapTypeControl: false,
                        streetViewControl: false,
                        fullscreenControl: true,
                        zoomControl: true
                    }}
                );

                const bounds =
                    new google.maps.LatLngBounds();

                const info =
                    new google.maps.InfoWindow();

                noktalar.forEach(nokta => {{

                    const konum = {{
                        lat: nokta.lat,
                        lng: nokta.lng
                    }};

                    const sira = yol.indexOf(nokta.id);

                    const marker =
                        new google.maps.Marker({{

                            position: konum,

                            map: map,

                            title: nokta.ad,

                            label: {{

                                text: nokta.id === 0
                                    ? "M"
                                    : String(
                                        sira > 0
                                        ? sira
                                        : nokta.id
                                    ),

                                color: "#FFFFFF",

                                fontWeight: "bold"

                            }},

                            icon: {{

                                path:
                                    google.maps.SymbolPath.CIRCLE,

                                scale: 13,

                                fillColor: nokta.id === 0
                                    ? "#C9A227"
                                    : "#0F5D46",

                                fillOpacity: 1,

                                strokeColor: "#FFFFFF",

                                strokeWeight: 2

                            }}

                        }});

                    marker.addListener("click", () => {{

                        const baslik =
                            document.createElement("strong");

                        baslik.textContent = nokta.ad;

                        info.setContent(baslik);

                        info.open(map, marker);

                    }});

                    bounds.extend(konum);

                }});

                rotalar.forEach(rota => {{

                    if (!rota.polyline) return;

                    const path =
                        google.maps.geometry.encoding.decodePath(
                            rota.polyline
                        );

                    new google.maps.Polyline({{

                        path: path,

                        map: map,

                        strokeColor: "#2AA7A1",

                        strokeOpacity: 1,

                        strokeWeight: 5

                    }});

                    path.forEach(
                        nokta => bounds.extend(nokta)
                    );

                }});

                if (noktalar.length > 0) {{

                    map.fitBounds(bounds, 40);

                }}

            }}

            window.gm_authFailure = function() {{

                document.getElementById("map").textContent =
                    "Google Maps API bağlantısı doğrulanamadı.";

            }};

        </script>

        <script
            async
            src="https://maps.googleapis.com/maps/api/js?key={API_KEY}&libraries=geometry&callback=initMap&language=tr&loading=async">
        </script>

    </body>
    </html>
    """

    components.html(
        html,
        height=590,
        scrolling=False
    )