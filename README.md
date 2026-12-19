# Hollywood Filmlerinde Çiftlerin Yaş Farkı Üzerine Hipotez Testleri

Yıldız Teknik Üniversitesi, Bilgisayar Mühendisliği Bölümü  
BLM2011 İstatistik ve Olasılık Hesapları, Proje Ödevi, Aralık 2026

**Web arayüzü:** [https://ecemaydemir.github.io/hollywood-yas-farki/](https://ecemaydemir.github.io/hollywood-yas-farki/)

## Projenin Amacı

Bu çalışmada, Hollywood filmlerinde romantik ilişki yaşayan karakterleri canlandıran oyuncuların yaşları incelenmiştir. Veri setine beş hipotez testi uygulanmış, sonuçlar 0,01, 0,05 ve 0,10 anlamlılık düzeylerinde karşılaştırılmıştır.

## Veri Seti

Çalışmada, TidyTuesday projesi kapsamında yayımlanan [Hollywood Age Gaps](https://github.com/rfordatascience/tidytuesday/tree/main/data/2023/2023-02-14) veri seti kullanılmıştır. Veri seti, 1935-2022 yılları arasındaki 830 filmden 1155 çift içermektedir. Analiz, 1132 kadın-erkek çifti üzerinde gerçekleştirilmiştir.

## Araştırma Soruları ve Sonuçlar

Kararlar 0,05 anlamlılık düzeyi için verilmiştir.

| No | Test | Araştırma sorusu | Test istatistiği | p-değeri | Karar |
|---|---|---|---|---|---|
| 1 | Tek örneklem ortalama t-testi | Çiftlerin ortalama yaş farkı 10 yıldan farklı mıdır? | t = 1,456 | 0,1457 | H₀ reddedilemez |
| 2 | Tek örneklem oran z-testi | Erkeğin daha büyük olduğu çiftlerin oranı %75'ten büyük müdür? | z = 4,668 | < 0,001 | H₀ reddedilir |
| 3 | Bağımsız iki örneklem ortalama t-testi | Ortalama yaş farkı, 2000 öncesi filmlerle 2000 ve sonrası filmlerde farklı mıdır? | t = 5,540 | < 0,001 | H₀ reddedilir |
| 4 | Bağımlı iki örneklem ortalama t-testi | Aynı çiftteki erkek ve kadın oyuncunun yaş ortalaması farklı mıdır? | t = 28,070 | < 0,001 | H₀ reddedilir |
| 5 | İki örneklem oran z-testi | Erkeğin daha büyük olduğu çiftlerin oranı, 2010 öncesi filmlerle 2010 ve sonrası filmlerde farklı mıdır? | z = 2,449 | 0,0143 | H₀ reddedilir |

Beşinci testte H₀, 0,01 anlamlılık düzeyinde reddedilememektedir.

## Yöntem

Betimsel istatistikler ve test istatistikleri formüllerle kodlanmıştır. Kritik değerler ve p-değerleri için teorik dağılımlar SciPy kütüphanesinden alınmıştır. Sonuçlar, SciPy ve statsmodels kütüphanelerinin hazır test fonksiyonlarıyla doğrulanmıştır.

## Arayüzün Kullanımı

### Web Arayüzü

Web arayüzü kurulum gerektirmez ve yukarıdaki bağlantıdan açılabilir. `index.html` dosyası indirilerek internet bağlantısı olmadan da kullanılabilir. Bu arayüzde hesaplamalar sayfanın içinde yapılmakta, doğrulama tablosundaki kütüphane sonuçları ise Python kodundan alınmaktadır.

### Python Arayüzü

Kütüphane doğrulaması, Python arayüzünde canlı olarak çalıştırılabilir. Python 3.10 veya üzeri bir sürüm gereklidir. Depo, **Code > Download ZIP** seçeneğiyle indirilip açıldıktan sonra proje klasöründe aşağıdaki komutlar çalıştırılır:

```
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Arayüz `http://localhost:8501` adresinde açılır. macOS işletim sisteminde `python` yerine `python3` komutu kullanılmalıdır.

### Arayüz Bölümleri

| Bölüm | İçerik |
|---|---|
| Veri seti | Veri kaynağı, değişkenler, ön işleme adımları ve veri tablosu |
| Betimsel istatistikler | Değişkenlere ait istatistikler, histogram, kutu grafiği ve kovaryans matrisi |
| Hipotez testleri | Hipotezler, varsayımlar, hesaplama, dağılım grafiği, karar ve doğrulama |
| Karşılaştırma | Beş testin üç anlamlılık düzeyindeki kararları |

## Dosya Yapısı

| Dosya | Açıklama |
|---|---|
| `index.html` | Web arayüzü |
| `app.py` | Python arayüzü |
| `veri.py` | Verinin okunması ve ön işlenmesi |
| `hesaplar.py` | Betimsel istatistikler, test istatistikleri ve kütüphane doğrulaması |
| `testler.py` | Araştırma soruları, hipotezler, varsayımlar ve yorumlar |
| `grafikler.py` | Grafiklerin oluşturulması |
| `ek_kontrol.py` | Oran testleri için bağımsızlık varsayımı kontrolü |
| `requirements.txt` | Gerekli Python kütüphaneleri |
| `data/age_gaps.csv` | Veri seti |
