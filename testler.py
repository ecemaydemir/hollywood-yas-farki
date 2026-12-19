"""Beş araştırma sorusu: hipotezler, gerekçeler, varsayımlar ve yorumlar."""
from dataclasses import dataclass

import hesaplar as h
from veri import film_ortalamalari

ISARET = {"iki": "≠", "sag": ">", "sol": "<"}
YON_ADI = {"iki": "Çift yönlü", "sag": "Tek yönlü (sağ kuyruk)", "sol": "Tek yönlü (sol kuyruk)"}

ADLAR = {
    1: "Tek örneklem ortalama t-testi",
    2: "Tek örneklem oran z-testi",
    3: "Bağımsız iki örneklem ortalama t-testi",
    4: "Bağımlı iki örneklem ortalama t-testi",
    5: "İki örneklem oran z-testi",
}
# Raporda kullanılan ayarlar. "deger": sınanan değer (1 ve 2) ya da dönem sınırı (3 ve 5)
VARSAYILAN = {
    1: {"deger": 10.0, "yon": "iki"},
    2: {"deger": 0.75, "yon": "sag"},
    3: {"deger": 2000, "yon": "iki", "esit_varyans": False},
    4: {"yon": "iki"},
    5: {"deger": 2010, "yon": "iki"},
}


def tr(x, hane=2):
    """Sayıyı Türkçe biçimde yazar: 1234.5 -> 1.234,50"""
    return f"{x:,.{hane}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def p_yaz(p):
    return "0,001'den küçük" if p < 0.001 else tr(p, 4)


def p_esit(p):
    return "p " + p_yaz(p) if p < 0.001 else "p = " + p_yaz(p)


@dataclass
class Calisma:
    no: int
    soru: str
    h0: str
    h1: str
    neden: str
    formul: str
    varsayimlar: list      # (ad, açıklama, sağlanıyor mu)
    sonuc: h.Sonuc
    kutuphane: tuple
    bulgu: str             # sayıların sözlü özeti
    iddia: str             # H1'in sözlü hali
    ek_kontrol: str = ""
    diger_yontem: str = ""


def _buyukluk(ad, n):
    return (f"Örneklem büyüklüğü ({ad})", f"n = {n}. 30'dan büyük olduğu için Merkezi Limit "
            "Teoremi'ne göre ortalamanın dağılımı yaklaşık normaldir.", n >= 30)


def _bagimsizlik():
    return ("Gözlemlerin bağımsızlığı", "Bazı filmlerde birden fazla çift var ve aynı oyuncu birden "
            "fazla filmde oynayabiliyor. Varsayım tam sağlanmıyor, sınırlılık olarak belirtilmelidir.", False)


def _normallik(x):
    b = h.betimsel(x)
    return ("Dağılım ve aykırı değerler", f"Çarpıklık {tr(b['Çarpıklık'])}, aykırı değer sayısı "
            f"{b['Aykırı değer sayısı']}. Veri tam normal değil, ancak örneklem büyük olduğu için "
            "t-testi uygulanabilir.", len(x) >= 30)


def _beklenen(ad, n, p):
    a, b = n * p, n * (1 - p)
    return (f"Yeterli evet ve hayır sayısı ({ad})", f"Beklenen evet {tr(a, 1)}, beklenen hayır "
            f"{tr(b, 1)}. İkisinin de en az 5 olması gerekir.", min(a, b) >= 5)


def _yonlu(yon, iki, sag, sol):
    return {"iki": iki, "sag": sag, "sol": sol}[yon]


def calistir(no, d, deger=None, yon=None, esit_varyans=None):
    v = VARSAYILAN[no]
    deger = v.get("deger") if deger is None else deger
    yon = yon or v["yon"]
    i = ISARET[yon]

    if no == 1:
        x = d["yas_farki"].to_numpy(float)
        s = h.tek_orneklem_t(x, deger, yon)
        ort, m = s.ara["Ortalama"], tr(deger, 0 if deger == int(deger) else 1)
        f = film_ortalamalari(d)["yas_farki"].to_numpy(float)
        sf = h.tek_orneklem_t(f, deger, yon)
        return Calisma(
            1, _yonlu(yon, f"Çiftlerin ortalama yaş farkı {m} yıldan farklı mı?",
                      f"Çiftlerin ortalama yaş farkı {m} yıldan büyük mü?",
                      f"Çiftlerin ortalama yaş farkı {m} yıldan küçük mü?"),
            f"μ = {m}", f"μ {i} {m}",
            "Tek bir grubun ortalaması sabit bir değerle karşılaştırılıyor ve kitle standart "
            "sapması bilinmiyor.",
            r"t = \frac{\bar{x} - \mu_0}{s / \sqrt{n}}, \qquad sd = n - 1",
            [_buyukluk("çiftler", len(x)), _normallik(x), _bagimsizlik()],
            s, h.kutuphane_tek_t(x, deger, yon),
            f"Örneklemdeki ortalama yaş farkı {tr(ort)} yıl.",
            _yonlu(yon, f"ortalama yaş farkının {m} yıldan farklı olduğu",
                   f"ortalama yaş farkının {m} yıldan büyük olduğu",
                   f"ortalama yaş farkının {m} yıldan küçük olduğu"),
            _ek(f, sf, tr(h.ortalama(f))))

    if no == 2:
        n, b = len(d), int(d["erkek_buyuk"].sum())
        s = h.tek_oran_z(b, n, deger, yon)
        y = f"%{tr(deger * 100, 0)}"
        return Calisma(
            2, _yonlu(yon, f"Erkeğin daha büyük olduğu çiftlerin oranı {y} değerinden farklı mı?",
                      f"Erkeğin daha büyük olduğu çiftlerin oranı {y} değerinden büyük mü?",
                      f"Erkeğin daha büyük olduğu çiftlerin oranı {y} değerinden küçük mü?"),
            f"p = {tr(deger)}", f"p {i} {tr(deger)}",
            "Değişken evet/hayır türünde ve tek bir grubun oranı sabit bir değerle karşılaştırılıyor.",
            r"z = \frac{\hat{p} - p_0}{\sqrt{p_0 (1 - p_0) / n}}",
            [_beklenen("çiftler", n, deger), _bagimsizlik()],
            s, h.kutuphane_tek_oran(b, n, deger, yon),
            f"{n} çiftin {b} tanesinde (%{tr(b / n * 100, 1)}) erkek daha büyük.",
            _yonlu(yon, f"bu oranın {y} değerinden farklı olduğu",
                   f"bu oranın {y} değerinden büyük olduğu", f"bu oranın {y} değerinden küçük olduğu"))

    if no == 3:
        ev = v["esit_varyans"] if esit_varyans is None else esit_varyans
        yil = int(deger)
        a = d.loc[d["yil"] < yil, "yas_farki"].to_numpy(float)
        b = d.loc[d["yil"] >= yil, "yas_farki"].to_numpy(float)
        s = h.bagimsiz_t(a, b, yon, ev)
        diger = h.bagimsiz_t(a, b, yon, not ev)
        s1, s2 = h.std(a), h.std(b)
        f = film_ortalamalari(d)
        fa = f.loc[f["yil"] < yil, "yas_farki"].to_numpy(float)
        fb = f.loc[f["yil"] >= yil, "yas_farki"].to_numpy(float)
        sf = h.bagimsiz_t(fa, fb, yon, ev)
        return Calisma(
            3, _yonlu(yon, f"Ortalama yaş farkı, {yil} öncesi filmlerle {yil} ve sonrası filmlerde farklı mı?",
                      f"Ortalama yaş farkı {yil} öncesi filmlerde daha mı büyük?",
                      f"Ortalama yaş farkı {yil} öncesi filmlerde daha mı küçük?"),
            "μ₁ = μ₂", f"μ₁ {i} μ₂",
            f"İki ayrı film grubunun ortalaması karşılaştırılıyor (1: {yil} öncesi, 2: {yil} ve sonrası). "
            "Bir çift yalnızca bir grupta yer alıyor.",
            (r"t = \frac{\bar{x}_1 - \bar{x}_2}{\sqrt{s_p^2 (1/n_1 + 1/n_2)}}, \qquad sd = n_1 + n_2 - 2" if ev else
             r"t = \frac{\bar{x}_1 - \bar{x}_2}{\sqrt{s_1^2/n_1 + s_2^2/n_2}}, \qquad "
             r"sd = \frac{(s_1^2/n_1 + s_2^2/n_2)^2}{\frac{(s_1^2/n_1)^2}{n_1-1} + \frac{(s_2^2/n_2)^2}{n_2-1}}"),
            [_buyukluk("grup 1", len(a)), _buyukluk("grup 2", len(b)),
             ("Varyansların durumu", f"Standart sapmalar {tr(s1)} ve {tr(s2)}. " +
              ("Varyanslar eşit kabul edildi." if ev else
               "Varyanslar eşit kabul edilmedi (Welch yöntemi), bu yöntem eşitlik varsayımı gerektirmez."),
              (not ev) or max(s1, s2) / min(s1, s2) < 1.1),
             _bagimsizlik()],
            s, h.kutuphane_bagimsiz_t(a, b, yon, ev),
            f"Ortalama yaş farkı {yil} öncesinde {tr(h.ortalama(a))}, {yil} ve sonrasında {tr(h.ortalama(b))} yıl.",
            _yonlu(yon, "iki dönemin ortalama yaş farkının birbirinden farklı olduğu",
                   f"yaş farkının {yil} öncesinde daha büyük olduğu",
                   f"yaş farkının {yil} öncesinde daha küçük olduğu"),
            _ek(f, sf, f"{tr(h.ortalama(fa))} ve {tr(h.ortalama(fb))}"),
            f"{'Eşit olmayan varyans (Welch)' if ev else 'Eşit varyans (pooled)'} formülüyle t = "
            f"{tr(diger.istatistik, 3)}, sd = {tr(diger.sd, 2 if ev else 0)}, {p_esit(diger.p)}.")

    if no == 4:
        x, y = d["erkek_yasi"].to_numpy(float), d["kadin_yasi"].to_numpy(float)
        s = h.bagimli_t(x, y, yon)
        f = film_ortalamalari(d)
        sf = h.bagimli_t(f["erkek_yasi"], f["kadin_yasi"], yon)
        return Calisma(
            4, _yonlu(yon, "Aynı çiftteki erkek ve kadın oyuncunun yaş ortalaması farklı mı?",
                      "Aynı çiftteki erkek oyuncu ortalamada daha mı büyük?",
                      "Aynı çiftteki erkek oyuncu ortalamada daha mı küçük?"),
            "μ_fark = 0", f"μ_fark {i} 0",
            "Erkek ve kadının yaşı aynı çifte ait, yani ölçümler eşleştirilmiş. Her çift için "
            "fark = erkeğin yaşı − kadının yaşı hesaplanıyor.",
            r"t = \frac{\bar{d}}{s_d / \sqrt{n}}, \qquad sd = n - 1",
            [_buyukluk("çiftler", len(x)), _normallik(x - y), _bagimsizlik()],
            s, h.kutuphane_bagimli_t(x, y, yon),
            f"Yaş ortalaması erkeklerde {tr(h.ortalama(x))}, kadınlarda {tr(h.ortalama(y))}. "
            f"Farkların ortalaması {tr(h.ortalama(x - y))} yıl.",
            _yonlu(yon, "erkek ve kadının ortalama yaşının farklı olduğu",
                   "erkek oyuncunun ortalamada daha büyük olduğu",
                   "erkek oyuncunun ortalamada daha küçük olduğu"),
            _ek(f, sf, f"fark {tr(sf.ara['Farkların ortalaması'])}"))

    yil = int(deger)
    a, b = d.loc[d["yil"] < yil, "erkek_buyuk"], d.loc[d["yil"] >= yil, "erkek_buyuk"]
    b1, n1, b2, n2 = int(a.sum()), len(a), int(b.sum()), len(b)
    s = h.iki_oran_z(b1, n1, b2, n2, yon)
    ortak = s.ara["Ortak oran"]
    return Calisma(
        5, _yonlu(yon, f"Erkeğin daha büyük olduğu çiftlerin oranı, {yil} öncesi filmlerle {yil} ve sonrası filmlerde farklı mı?",
                  f"Erkeğin daha büyük olduğu çiftlerin oranı {yil} öncesi filmlerde daha mı yüksek?",
                  f"Erkeğin daha büyük olduğu çiftlerin oranı {yil} öncesi filmlerde daha mı düşük?"),
        "p₁ = p₂", f"p₁ {i} p₂",
        f"Değişken evet/hayır türünde ve iki ayrı grubun oranı karşılaştırılıyor (1: {yil} öncesi, 2: {yil} ve sonrası).",
        r"z = \frac{\hat{p}_1 - \hat{p}_2}{\sqrt{\hat{p}(1-\hat{p})(1/n_1 + 1/n_2)}}, \qquad "
        r"\hat{p} = \frac{x_1 + x_2}{n_1 + n_2}",
        [_beklenen("grup 1", n1, ortak), _beklenen("grup 2", n2, ortak), _bagimsizlik()],
        s, h.kutuphane_iki_oran(b1, n1, b2, n2, yon),
        f"Erkeğin daha büyük olma oranı {yil} öncesinde %{tr(b1 / n1 * 100, 1)}, "
        f"{yil} ve sonrasında %{tr(b2 / n2 * 100, 1)}.",
        _yonlu(yon, "iki dönemdeki oranların birbirinden farklı olduğu",
               f"oranın {yil} öncesinde daha yüksek olduğu", f"oranın {yil} öncesinde daha düşük olduğu"))


def _ek(f, s, deger):
    return (f"Her film bir kez sayılınca (filmdeki çiftlerin ortalaması, {len(f)} film): ortalama {deger}; "
            f"t = {tr(s.istatistik, 3)}, {p_esit(s.p)}.")


def karar(ret):
    return "H₀ reddedilir" if ret else "H₀ reddedilemez"


def yorum(c, alfa):
    duzey = tr(alfa)
    if c.sonuc.ret_p(alfa):
        return f"{c.bulgu} {duzey} anlamlılık düzeyinde {c.iddia} söylenebilir."
    return (f"{c.bulgu} {duzey} anlamlılık düzeyinde {c.iddia} söylenemez; "
            "eldeki veri bunun için yeterli kanıt vermiyor.")


def duzey_yorumu(c):
    kararlar = [c.sonuc.ret_p(a) for a in h.ALFALAR]
    p = p_yaz(c.sonuc.p)
    if all(kararlar):
        return f"p-değeri ({p}) üç düzeyden de küçük. Karar anlamlılık düzeyine göre değişmiyor."
    if not any(kararlar):
        return f"p-değeri ({p}) üç düzeyden de büyük. Karar anlamlılık düzeyine göre değişmiyor."
    ret = " ve ".join(tr(a) for a, k in zip(h.ALFALAR, kararlar) if k)
    kal = " ve ".join(tr(a) for a, k in zip(h.ALFALAR, kararlar) if not k)
    return (f"p-değeri {p}. H₀ {ret} düzeyinde reddediliyor, {kal} düzeyinde reddedilemiyor. "
            "Düzey küçüldükçe H₀'ı reddetmek için daha güçlü kanıt gerekiyor.")
