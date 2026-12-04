# Konya Kitap Dağıtım Rotası Optimizasyonu

## Öğrenci Bilgileri

- Ad Soyad: Halime Toptaş
- Öğrenci Numarası: 2312721079
- Senaryo: 9
- Algoritma: Karınca Kolonisi Optimizasyonu (ACO)

## Projenin Amacı

Konya İl Millî Eğitim Müdürlüğünden farklı ilçelerde bulunan 15 okula kitap dağıtımı yapılması için toplam karayolu mesafesini azaltan bir rota oluşturulması amaçlanmıştır. Dağıtım tamamlandıktan sonra başlangıç noktasına geri dönülmektedir.

## Kullanılan Teknolojiler

- Python
- NumPy
- Pandas
- Streamlit
- Google Maps Geocoding API
- Google Maps JavaScript API
- Google Maps Routes API
- OSRM
- Matplotlib

## Yöntem

Dağıtım noktalarının koordinatları Google Maps Geocoding API kullanılarak elde edilmiştir. Google Maps Routes API bağlantısı başarıyla test edilmiş ancak günlük sorgu kotası nedeniyle mesafe matrisinin tamamı alınamamıştır. Bu nedenle 16×16 karayolu mesafe matrisi OSRM kullanılarak oluşturulmuştur.

Karınca Kolonisi Optimizasyonu algoritmasında feromon miktarı, mesafe, geçiş olasılığı, rulet tekerleği seçimi ve feromon buharlaşması kullanılmıştır.

## Uygulamanın Özellikleri

- 16 dağıtım konumunun harita üzerinde gösterilmesi
- Karayolu mesafe matrisi
- Rota optimizasyonu
- Karınca sayısı ve iterasyon sayısının değiştirilmesi
- Alpha, beta ve buharlaşma parametrelerinin ayarlanması
- Yakınsama grafiği
- Ziyaret sırasının gösterilmesi

## Kurulum

```bash
pip install -r requirements.txt
```

Proje ana dizininde `.env` dosyası oluşturulmalıdır.

```env
GOOGLE_MAPS_API_KEY=API_ANAHTARINIZ
```

## Çalıştırma

```bash
python -m streamlit run main.py
```

## API Güvenliği

Google Maps API anahtarı `.env` dosyasında saklanmaktadır. Bu dosya `.gitignore` aracılığıyla GitHub deposuna yüklenmemektedir.