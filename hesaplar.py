"""Betimsel istatistikler ve beş hipotez testi.

Test istatistikleri derste görülen formüllerle hesaplanır. Teorik dağılımın
kritik değeri ve alanı (tablodan okunan değerler) scipy.stats'tan alınır.
kutuphane_* fonksiyonları yalnızca sonuçları doğrulamak içindir.
"""
from dataclasses import dataclass, field
from math import sqrt

import numpy as np
from scipy import stats
from statsmodels.stats.proportion import proportions_ztest

ALFALAR = (0.01, 0.05, 0.10)
# yön: "iki" -> H1'de ≠ , "sag" -> H1'de > , "sol" -> H1'de <
_SCIPY_YON = {"iki": "two-sided", "sag": "greater", "sol": "less"}
_SM_YON = {"iki": "two-sided", "sag": "larger", "sol": "smaller"}


# ---------------------------------------------------------------- betimsel
def ortalama(x):
    return sum(x) / len(x)


def varyans(x):
    """Örneklem varyansı (payda n - 1)."""
    x = np.asarray(x, dtype=float)
    return ((x - ortalama(x)) ** 2).sum() / (len(x) - 1)


def std(x):
    return sqrt(varyans(x))


def kovaryans(x, y):
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    return ((x - ortalama(x)) * (y - ortalama(y))).sum() / (len(x) - 1)


def ceyrek(x, oran):
    """Sıralı veride oran * (n + 1) konumundaki değer.

    Konum kesirliyse iki komşu değer arasında ara değer alınır.
    """
    x = np.sort(np.asarray(x, dtype=float))
    konum = min(max(oran * (len(x) + 1), 1), len(x))
    sira = int(konum)                        # 1'den başlayan sıra numarası
    alt, ust = x[sira - 1], x[min(sira, len(x) - 1)]
    return alt + (konum - sira) * (ust - alt)


def carpiklik_yorumu(c):
    if abs(c) < 0.2:
        return "yaklaşık simetrik"
    yon = "sağa çarpık" if c > 0 else "sola çarpık"
    return yon if abs(c) >= 0.5 else "hafif " + yon


def carpiklik(x):
    x = np.asarray(x, dtype=float)
    fark = x - ortalama(x)
    return (fark ** 3).mean() / ((fark ** 2).mean() ** 1.5)


def betimsel(x):
    x = np.asarray(x, dtype=float)
    q1, q2, q3 = (ceyrek(x, o) for o in (0.25, 0.50, 0.75))
    iqr = q3 - q1
    alt, ust = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    return {
        "Gözlem sayısı": len(x), "Aritmetik ortalama": ortalama(x), "Medyan (Q2)": q2,
        "Varyans": varyans(x), "Standart sapma": std(x),
        "Minimum": x.min(), "Maksimum": x.max(), "Q1": q1, "Q3": q3, "IQR": iqr,
        "Aykırı değer alt sınırı": alt, "Aykırı değer üst sınırı": ust,
        "Aykırı değer sayısı": int(((x < alt) | (x > ust)).sum()),
        "Çarpıklık": carpiklik(x),
    }


# ---------------------------------------------------------------- testler
@dataclass
class Sonuc:
    sembol: str            # "t" veya "z"
    istatistik: float
    yon: str
    sd: float = None       # serbestlik derecesi (z testinde yok)
    ara: dict = field(default_factory=dict)   # ara değerler

    @property
    def dagilim(self):
        return stats.norm() if self.sd is None else stats.t(self.sd)

    @property
    def p(self):
        d, s = self.dagilim, self.istatistik
        if self.yon == "sag":
            return d.sf(s)
        if self.yon == "sol":
            return d.cdf(s)
        return 2 * d.sf(abs(s))

    def kritik(self, alfa):
        """Ret bölgesinin sınırı ya da sınırları."""
        d = self.dagilim
        if self.yon == "sag":
            return (d.ppf(1 - alfa),)
        if self.yon == "sol":
            return (d.ppf(alfa),)
        k = d.ppf(1 - alfa / 2)
        return (-k, k)

    def ret_kritik(self, alfa):
        """Kritik değer yöntemiyle karar."""
        k = self.kritik(alfa)
        if self.yon == "sag":
            return self.istatistik > k[0]
        if self.yon == "sol":
            return self.istatistik < k[0]
        return abs(self.istatistik) > k[1]

    def ret_p(self, alfa):
        """p-değeri yöntemiyle karar."""
        return self.p < alfa


def tek_orneklem_t(x, mu0, yon="iki"):
    n, ort, s = len(x), ortalama(x), std(x)
    hata = s / sqrt(n)
    return Sonuc("t", (ort - mu0) / hata, yon, n - 1,
                 {"n": n, "Ortalama": ort, "Standart sapma": s, "Standart hata": hata})


def tek_oran_z(basari, n, p0, yon="iki"):
    oran = basari / n
    hata = sqrt(p0 * (1 - p0) / n)          # H0 doğruyken geçerli oran p0'dır
    return Sonuc("z", (oran - p0) / hata, yon, None,
                 {"n": n, "Evet sayısı": basari, "Örneklem oranı": oran, "Standart hata": hata})


def bagimsiz_t(x, y, yon="iki", esit_varyans=False):
    n1, n2 = len(x), len(y)
    o1, o2, v1, v2 = ortalama(x), ortalama(y), varyans(x), varyans(y)
    if esit_varyans:                         # birleştirilmiş (havuzlanmış) varyans
        vp = ((n1 - 1) * v1 + (n2 - 1) * v2) / (n1 + n2 - 2)
        hata, sd = sqrt(vp * (1 / n1 + 1 / n2)), n1 + n2 - 2
    else:                                    # varyanslar eşit değil (Welch)
        a, b = v1 / n1, v2 / n2
        hata = sqrt(a + b)
        sd = (a + b) ** 2 / (a ** 2 / (n1 - 1) + b ** 2 / (n2 - 1))
    return Sonuc("t", (o1 - o2) / hata, yon, sd,
                 {"n₁": n1, "n₂": n2, "Ortalama 1": o1, "Ortalama 2": o2,
                  "Standart sapma 1": sqrt(v1), "Standart sapma 2": sqrt(v2),
                  "Standart hata": hata})


def bagimli_t(x, y, yon="iki"):
    fark = np.asarray(x, dtype=float) - np.asarray(y, dtype=float)
    n, ort, s = len(fark), ortalama(fark), std(fark)
    hata = s / sqrt(n)
    return Sonuc("t", ort / hata, yon, n - 1,
                 {"n (çift)": n, "Farkların ortalaması": ort,
                  "Farkların standart sapması": s, "Standart hata": hata})


def iki_oran_z(b1, n1, b2, n2, yon="iki"):
    p1, p2 = b1 / n1, b2 / n2
    ortak = (b1 + b2) / (n1 + n2)            # H0'a göre oranlar eşit, tek ortak oran
    hata = sqrt(ortak * (1 - ortak) * (1 / n1 + 1 / n2))
    return Sonuc("z", (p1 - p2) / hata, yon, None,
                 {"n₁": n1, "n₂": n2, "Oran 1": p1, "Oran 2": p2,
                  "Ortak oran": ortak, "Standart hata": hata})


# ---------------------------------------------------------------- doğrulama
def kutuphane_tek_t(x, mu0, yon):
    r = stats.ttest_1samp(x, mu0, alternative=_SCIPY_YON[yon])
    return r.statistic, r.pvalue


def kutuphane_tek_oran(basari, n, p0, yon):
    # prop_var verilmezse fonksiyon p0 yerine örneklem oranını kullanır ve z farklı çıkar.
    return proportions_ztest(basari, n, p0, alternative=_SM_YON[yon], prop_var=p0)


def kutuphane_bagimsiz_t(x, y, yon, esit_varyans):
    r = stats.ttest_ind(x, y, equal_var=esit_varyans, alternative=_SCIPY_YON[yon])
    return r.statistic, r.pvalue


def kutuphane_bagimli_t(x, y, yon):
    r = stats.ttest_rel(x, y, alternative=_SCIPY_YON[yon])
    return r.statistic, r.pvalue


def kutuphane_iki_oran(b1, n1, b2, n2, yon):
    return proportions_ztest([b1, b2], [n1, n2], alternative=_SM_YON[yon])
