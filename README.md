# Hollywood'da Yaş Farkı: Hipotez Testleri

BLM2011 İstatistik ve Olasılık Hesapları proje ödevi.

## [Arayüzü aç](https://ecemaydemir.github.io/hollywood-yas-farki/)

Kurulum gerekmez. `index.html` dosyası indirilip çift tıklanarak internetsiz de açılabilir. Test istatistikleri ve
p-değerleri sayfanın içinde formüllerle hesaplanır; SciPy ve statsmodels sonuçları Python kodundan alınmıştır.

## Python sürümünü çalıştırma

Python 3.10 veya üstü gerekir. Yeşil **Code** düğmesinden **Download ZIP** ile depoyu indirip açın.
Terminalde bu klasöre girip sırayla yazın:

```
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Arayüz tarayıcıda açılır. Açılmazsa `http://localhost:8501` adresine gidin.
Mac'te `python` yerine `python3` yazın. Kapatmak için terminalde Ctrl + C'ye basın.

## Sayfalar

| Sayfa | İçerik |
|---|---|
| Veri seti | Kaynak, değişkenler, ön işleme adımları, veri tablosu |
| Betimsel istatistikler | Seçilen değişkenin istatistikleri, histogramı, kutu grafiği, kovaryans matrisi |
| Hipotez testleri | Test ve anlamlılık düzeyi seçilir; hipotezler, varsayımlar, hesap, grafik ve karar görünür |
| Karşılaştırma | Beş testin 0,01 / 0,05 / 0,10 düzeylerindeki kararları |

Hipotez testleri sayfasındaki "Test ayarlarını değiştir" bölümünden sınanan değer ve testin yönü
değiştirilebilir. Başlangıç ayarları raporda kullanılan ayarlardır.

## Dosyalar

| Dosya | Görevi |
|---|---|
| `index.html` | Kurulum gerektirmeyen web arayüzü |
| `app.py` | Python (Streamlit) arayüzü |
| `veri.py` | Verinin okunması ve ön işleme |
| `hesaplar.py` | Formüllerle hesaplama ve hazır kütüphaneyle doğrulama |
| `testler.py` | Araştırma soruları, hipotezler, varsayımlar, yorumlar |
| `grafikler.py` | Grafikler |
| `ek_kontrol.py` | Oran testlerinde bağımsızlık kontrolü (`python ek_kontrol.py`) |
| `data/age_gaps.csv` | Veri seti |

## Veri seti

Hollywood Age Gaps, TidyTuesday (14 Şubat 2023):
https://github.com/rfordatascience/tidytuesday/tree/main/data/2023/2023-02-14
