# ACO parametreleri burada tutulur

ACO_CONFIG = {
    "karinca_sayisi": 10, #Her iterasyonda rota oluşturacak karınca sayısı
    "iterasyon_sayisi": 30, # tekrar
    "alpha": 1.0, # Feromonun rota seçimindeki etkisi
    "beta": 2.0, #Mesafenin rota seçimindeki etkisi.
    "buharlasma_orani": 0.5, #Feromonun her iterasyonda %50 azalması
    "feromon_katkisi": 1.0 #Feromon katkısı hesabında kullanılan katsayı
}