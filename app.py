"""Arayüz. Çalıştırmak için: streamlit run app.py"""
import pandas as pd
import streamlit as st

import grafikler as g
import hesaplar as h
import testler as t
from testler import p_esit, p_yaz, tr
from veri import KAYNAK, NICEL, ham_veri, hazirla

st.set_page_config(page_title="Hollywood'da Yaş Farkı", layout="wide")


@st.cache_data
def yukle():
    ham = ham_veri()
    return ham, hazirla(ham)


ham, d = yukle()
alfa_yaz = {a: tr(a) for a in h.ALFALAR}


def tablo(veri):
    st.dataframe(veri, hide_index=True, width="stretch", height="content")


def veri_sayfasi():
    st.title("Hollywood'da yaş farkı")
    st.write("Filmlerde sevgili ya da eş oynayan oyuncuların yaşlarını karşılaştıran veri seti. Her satır bir çift.")
    a, b, c, e = st.columns(4)
    a.metric("Ham veri", f"{tr(len(ham), 0)} çift")
    b.metric("Analize giren", f"{tr(len(d), 0)} çift")
    c.metric("Boş hücre", int(ham.isna().sum().sum()))
    e.metric("Yıllar", f"{ham['release_year'].min()}-{ham['release_year'].max()}")
    st.markdown(f"**Kaynak:** [Hollywood Age Gaps, TidyTuesday]({KAYNAK})")

    st.subheader("Kullanılan değişkenler")
    tablo(pd.DataFrame([
        ("Yaş farkı", "Nicel", "İki oyuncunun yaşları arasındaki fark (yıl)"),
        ("Erkeğin yaşı", "Nicel", "Film çıktığında erkek karakteri oynayan oyuncunun yaşı"),
        ("Kadının yaşı", "Nicel", "Film çıktığında kadın karakteri oynayan oyuncunun yaşı"),
        ("Filmin yılı", "Nicel", "Filmin vizyona girdiği yıl"),
        ("Dönem", "Kategorik", "Filmin yılından oluşturuldu (önce / sonra)"),
        ("Erkek daha mı büyük?", "Kategorik", "Yaşlardan oluşturuldu (evet / hayır)"),
    ], columns=["Değişken", "Tür", "Açıklama"]))

    st.subheader("Ön işleme")
    st.markdown(
        f"1. Boş hücre ve tekrar eden satır arandı, bulunmadı.\n"
        f"2. Bağımlı testte kadın ve erkek yaşı karşılaştırıldığı için kadın-erkek çiftler seçildi. "
        f"{len(ham) - len(d)} çift analize girmedi.\n"
        f"3. Yaşlar, erkeğin ve kadının yaşı olarak iki sütuna ayrıldı.\n"
        f"4. Erkeğin daha büyük olup olmadığını gösteren sütun eklendi.")

    st.subheader("Veri")
    goster = d.rename(columns={"film": "Film", **NICEL, "erkek_buyuk": "Erkek daha büyük"})
    goster["Erkek daha büyük"] = goster["Erkek daha büyük"].map({True: "Evet", False: "Hayır"})
    st.dataframe(goster, hide_index=True, width="stretch", height=320,
                 column_config={"Filmin yılı": st.column_config.NumberColumn(format="%d")})


def betimsel_sayfasi():
    st.title("Betimsel istatistikler ve grafikler")
    secilen = st.selectbox("Değişken", list(NICEL), format_func=NICEL.get)
    ad, x = NICEL[secilen], d[secilen]
    b = h.betimsel(x)
    sol, sag = st.columns([1, 2])
    with sol:
        hane = {"Gözlem sayısı": 0, "Aykırı değer sayısı": 0}
        st.dataframe(pd.DataFrame([(k, tr(v, hane.get(k, 2))) for k, v in b.items()],
                                  columns=["İstatistik", "Değer"]),
                     hide_index=True, width="stretch", height="content")
    with sag:
        st.markdown("**Histogram**")
        st.pyplot(g.histogram(x, ad))
        st.markdown("**Kutu grafiği**")
        st.pyplot(g.kutu({"": x}, ad))
    c = b["Çarpıklık"]
    bicim = h.carpiklik_yorumu(c)
    st.info(f"Ortalama {tr(b['Aritmetik ortalama'])}, medyan {tr(b['Medyan (Q2)'])}, çarpıklık {tr(c)}. Dağılım {bicim}. Aykırı değer sınırları "
            f"{tr(b['Aykırı değer alt sınırı'])} ile {tr(b['Aykırı değer üst sınırı'])}; bu sınırların dışında "
            f"{b['Aykırı değer sayısı']} gözlem var. Bunlar gerçek değerler olduğu için veriden silinmedi.")

    st.subheader("Kovaryans matrisi")
    kov = pd.DataFrame([[NICEL[a]] + [tr(h.kovaryans(d[a], d[k])) for k in NICEL] for a in NICEL],
                       columns=[""] + list(NICEL.values()))
    tablo(kov)
    st.caption("Pozitif değer iki değişkenin birlikte arttığını, negatif değer biri artarken diğerinin azaldığını "
               "gösterir. Köşegendeki değerler varyanstır.")

    st.subheader("Kategorik değişkenler")
    sol, sag = st.columns(2)
    evet = int(d["erkek_buyuk"].sum())
    esit = int((d["yas_farki"] == 0).sum())
    sol.pyplot(g.cubuk(["Erkek büyük", "Kadın büyük", "Aynı yaşta"], [evet, len(d) - evet - esit, esit], "Çift sayısı"))
    once = int((d["yil"] < 2000).sum())
    sag.pyplot(g.cubuk(["2000 öncesi", "2000 ve sonrası"], [once, len(d) - once], "Çift sayısı"))

    st.subheader("Dönemlere göre yaş farkı")
    st.pyplot(g.kutu({"2000 öncesi": d.loc[d["yil"] < 2000, "yas_farki"],
                      "2000 ve sonrası": d.loc[d["yil"] >= 2000, "yas_farki"]}, "Yaş farkı"))


def test_sayfasi():
    st.title("Hipotez testleri")
    a, b = st.columns([3, 2])
    no = a.selectbox("Test", list(t.ADLAR), format_func=lambda n: f"{n}. {t.ADLAR[n]}")
    alfa = b.radio("Anlamlılık düzeyi (α)", h.ALFALAR, index=1, format_func=alfa_yaz.get, horizontal=True)

    v = t.VARSAYILAN[no]
    ayar = {}
    with st.expander("Test ayarlarını değiştir"):
        st.caption("Başlangıçtaki ayarlar raporda kullanılan ayarlardır.")
        s1, s2, s3 = st.columns(3)
        ayar["yon"] = s1.selectbox("Testin yönü", list(t.YON_ADI), index=list(t.YON_ADI).index(v["yon"]),
                                   format_func=t.YON_ADI.get, key=f"yon{no}")
        if no == 1:
            ayar["deger"] = s2.number_input("Sınanan ortalama (yıl)", 0.0, 50.0, v["deger"], .5, key="d1")
        elif no == 2:
            ayar["deger"] = s2.number_input("Sınanan oran", .05, .95, v["deger"], .05, key="d2")
        elif no in (3, 5):
            ayar["deger"] = s2.number_input("Dönem sınırı (yıl)", 1980, 2015, v["deger"], 1, key=f"d{no}")
        if no == 3:
            ayar["esit_varyans"] = s3.selectbox("Varyanslar", [False, True], key="ev",
                                                format_func=lambda e: "Eşit kabul et" if e else "Eşit değil (Welch)")
    c = t.calistir(no, d, **ayar)
    s = c.sonuc
    if any(ayar[k] != v.get(k) for k in ayar):
        st.warning("Ayarlar değiştirildi, sonuçlar rapordakinden farklıdır.")

    st.subheader(c.soru)
    a, b, e = st.columns(3)
    a.metric("H₀", c.h0)
    b.metric("H₁", c.h1)
    e.metric("Testin yönü", t.YON_ADI[s.yon])
    st.markdown(f"**Neden bu test?** {c.neden}")

    st.subheader("Varsayımlar")
    for ad, aciklama, tamam in c.varsayimlar:
        st.markdown(f"{'✅' if tamam else '⚠️'} **{ad}:** {aciklama}")

    st.subheader("Hesaplama")
    st.latex(c.formul)
    sol, sag = st.columns([2, 3])
    with sol:
        satir = [(k, tr(x, 0 if isinstance(x, int) else 4)) for k, x in s.ara.items()]
        if s.sd is not None:
            satir.append(("Serbestlik derecesi", tr(s.sd, 2)))
        satir += [("Test istatistiği", f"{s.sembol} = {tr(s.istatistik, 4)}"),
                  ("Kritik değer", " ve ".join(tr(k, 4) for k in s.kritik(alfa))),
                  ("p-değeri", p_yaz(s.p))]
        tablo(pd.DataFrame(satir, columns=["", "Değer"]))
    sag.pyplot(g.dagilim(s, alfa))

    st.subheader("Karar")
    k = [tr(x, 3) for x in s.kritik(alfa)]
    bolge = {"iki": f"{s.sembol} < {k[0]} veya {s.sembol} > {k[-1]}", "sag": f"{s.sembol} > {k[0]}",
             "sol": f"{s.sembol} < {k[0]}"}[s.yon]
    a, b = st.columns(2)
    a.markdown(f"**Kritik değer yöntemi**\n\nRet bölgesi: {bolge}\n\n{s.sembol} = {tr(s.istatistik, 3)}, "
               f"karar: **{t.karar(s.ret_kritik(alfa))}**")
    b.markdown(f"**p-değeri yöntemi**\n\np {'<' if s.ret_p(alfa) else '≥'} {tr(alfa)}\n\n"
               f"{p_esit(s.p)}, karar: **{t.karar(s.ret_p(alfa))}**")
    st.info(t.yorum(c, alfa))
    if c.diger_yontem:
        st.markdown(f"**Diğer varyans varsayımı:** {c.diger_yontem}")
    if c.ek_kontrol:
        st.markdown(f"**Bağımsızlık için ek kontrol:** {c.ek_kontrol}")

    st.subheader("Kütüphaneyle doğrulama")
    ks, kp = c.kutuphane
    tablo(pd.DataFrame([("Test istatistiği", tr(s.istatistik, 6), tr(float(ks), 6)),
                        ("p-değeri", f"{s.p:.6g}".replace(".", ","), f"{float(kp):.6g}".replace(".", ","))],
                       columns=["", "Formülle", "Hazır kütüphaneyle"]))
    if abs(s.istatistik - ks) < 1e-8 and abs(s.p - kp) < 1e-8:
        st.success("İki yöntem aynı sonucu veriyor.")
    else:
        st.error("Sonuçlar farklı, parametreleri kontrol edin.")


def karsilastirma_sayfasi():
    st.title("Anlamlılık düzeylerinin karşılaştırılması")
    calismalar = [t.calistir(n, d) for n in t.ADLAR]
    tablo(pd.DataFrame([
        {"Test": f"{c.no}. {t.ADLAR[c.no]}", "İstatistik": f"{c.sonuc.sembol} = {tr(c.sonuc.istatistik, 3)}",
         "p-değeri": p_yaz(c.sonuc.p),
         **{f"α = {tr(a)}": t.karar(c.sonuc.ret_p(a)) for a in h.ALFALAR}} for c in calismalar]))
    st.caption("Bu tabloda raporda kullanılan ayarlar geçerlidir.")
    for c in calismalar:
        st.markdown(f"**{c.no}. {c.soru}**\n\n{c.bulgu} {t.duzey_yorumu(c)}")
    st.info("Anlamlılık düzeyi, H₀ doğruyken onu yanlışlıkla reddetme olasılığıdır. Düzey 0,10'dan 0,01'e "
            "indikçe ret bölgesi daralır, bu yüzden aynı veriyle H₀'ı reddetmek zorlaşır.")


sayfa = st.navigation([
    st.Page(veri_sayfasi, title="Veri seti", url_path="veri", default=True),
    st.Page(betimsel_sayfasi, title="Betimsel istatistikler", url_path="betimsel"),
    st.Page(test_sayfasi, title="Hipotez testleri", url_path="testler"),
    st.Page(karsilastirma_sayfasi, title="Karşılaştırma", url_path="karsilastirma"),
])
sayfa.run()
