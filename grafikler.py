"""Arayüzde ve raporda kullanılan grafikler."""
import matplotlib
matplotlib.use("Agg")
import numpy as np
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from hesaplar import betimsel
from testler import p_esit, tr

MAVI, KIRMIZI, YAZI, SOLUK, IZGARA, EKSEN = "#257de0", "#ec4647", "#191919", "#666666", "#e7e7e7", "#c2c2c2"


def _eksen(en=6.6, boy=3.4):
    fig = Figure(figsize=(en, boy), dpi=150, facecolor="white", layout="constrained")
    ax = fig.add_subplot()
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(EKSEN)
    ax.tick_params(colors=SOLUK, length=0, labelsize=9)
    ax.set_axisbelow(True)
    return fig, ax


def histogram(x, ad):
    x = np.asarray(x, float)
    fig, ax = _eksen()
    genislik = max(1, round((x.max() - x.min()) / 25))
    ax.hist(x, bins=np.arange(x.min(), x.max() + genislik + 1, genislik), color=MAVI,
            edgecolor="white", linewidth=1.2)
    ax.set_ylim(0, ax.get_ylim()[1] * 1.14)
    ort, med = x.mean(), np.median(x)
    ust, h = ax.get_ylim()[1], 0 if ad == "Filmin yılı" else 1
    for deger, metin, stil in ((ort, "Ortalama", "--"), (med, "Medyan", ":")):
        ax.axvline(deger, color=YAZI, lw=1.5, ls=stil)
        sagda = deger >= (med if metin == "Ortalama" else ort)
        yazi = f"{deger:.0f}" if h == 0 else tr(deger, 1)
        ax.annotate(f"{metin} {yazi}", (deger, ust), xytext=(5 if sagda else -5, -4),
                    textcoords="offset points", ha="left" if sagda else "right", va="top",
                    color=YAZI, fontsize=9)
    ax.grid(axis="y", color=IZGARA, lw=.8)
    ax.set_xlabel(ad, color=SOLUK)
    ax.set_ylabel("Çift sayısı", color=SOLUK)
    return fig


def kutu(gruplar, ad):
    """gruplar: {etiket: değerler}"""
    fig, ax = _eksen(6.6, 1.4 + .75 * len(gruplar))
    kutular = []
    for x in gruplar.values():               # çeyrekler hesaplar.py'deki yöntemle bulunur
        x, b = np.asarray(x, float), betimsel(x)
        alt, ust = b["Aykırı değer alt sınırı"], b["Aykırı değer üst sınırı"]
        ic = x[(x >= alt) & (x <= ust)]
        kutular.append(dict(q1=b["Q1"], med=b["Medyan (Q2)"], q3=b["Q3"], whislo=ic.min(),
                            whishi=ic.max(), fliers=x[(x < alt) | (x > ust)]))
    ax.bxp(kutular, orientation="horizontal", widths=.45, patch_artist=True,
               boxprops=dict(facecolor="#cce3fd", edgecolor=MAVI), whiskerprops=dict(color=MAVI),
               capprops=dict(color=MAVI), medianprops=dict(color=YAZI, lw=2),
               flierprops=dict(marker="o", markersize=5, markerfacecolor=KIRMIZI,
                               markeredgecolor="white", alpha=.7))
    ax.set_yticks(range(1, len(gruplar) + 1), gruplar.keys(), color=YAZI)
    ax.invert_yaxis()
    ax.grid(axis="x", color=IZGARA, lw=.8)
    ax.set_xlabel(f"{ad} (kırmızı noktalar aykırı değerler)", color=SOLUK)
    return fig


def cubuk(etiketler, degerler, ad, yuzde=False):
    fig, ax = _eksen(5, .9 + .45 * len(etiketler))
    ax.barh(etiketler, degerler, color=MAVI, height=.5)
    ax.invert_yaxis()
    for i, v in enumerate(degerler):
        ax.annotate(f"%{tr(v, 1)}" if yuzde else tr(v, 0), (v, i), xytext=(5, 0),
                    textcoords="offset points", va="center", color=YAZI, fontsize=10)
    ax.set_xlim(0, max(degerler) * 1.12)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="y", labelcolor=YAZI, labelsize=10)
    ax.set_xlabel(ad, color=SOLUK)
    return fig


def dagilim(s, alfa):
    """Teorik dağılım: ret bölgesi (kırmızı), p-değeri alanı (mavi çizgili), test istatistiği."""
    fig, ax = _eksen(6.4, 4.4)
    ist, d = s.istatistik, s.dagilim
    sinir = 4.6 if abs(ist) > 6 else max(4.6, abs(ist) + .6)
    x = np.linspace(-sinir, sinir, 1500)
    y, tepe = d.pdf(x), d.pdf(0)
    ax.plot(x, y, color=YAZI, lw=2)

    k = s.kritik(alfa)
    ret = {"sag": x >= k[0], "sol": x <= k[0], "iki": np.abs(x) >= k[-1]}[s.yon]
    p_alani = {"sag": x >= ist, "sol": x <= ist, "iki": np.abs(x) >= abs(ist)}[s.yon]
    ax.fill_between(x, y, where=ret, color=KIRMIZI, alpha=.4, lw=0)
    ax.fill_between(x, y, where=p_alani, facecolor="none", edgecolor=MAVI, hatch="////", lw=0)

    for deger in k:
        ax.plot([deger, deger], [0, tepe * .42], color=KIRMIZI, lw=1.5, ls="--")
        ax.text(deger, tepe * .44, f"kritik\n{tr(deger, 3)}", ha="center", color=YAZI, fontsize=9)

    ad = f"{s.sembol} = {tr(ist, 3)}"
    if abs(ist) <= sinir:
        ax.plot([ist, ist], [0, tepe * .72], color=MAVI, lw=2)
        ax.text(ist, tepe * .74, ad, ha="center", color=YAZI, fontsize=10, weight="bold")
    else:                                   # istatistik grafiğin çok dışında
        yon = 1 if ist > 0 else -1
        ax.annotate("", (yon * sinir, tepe * .72), (yon * sinir * .72, tepe * .72),
                    arrowprops=dict(arrowstyle="-|>", color=MAVI, lw=2))
        ax.text(yon * sinir * .99, tepe * .77, f"{ad}\n(grafiğin dışında)",
                ha="right" if yon > 0 else "left", color=YAZI, fontsize=10, weight="bold")
    ax.set_ylim(0, tepe * 1.08)
    ax.set_xlim(-sinir * 1.02, sinir * 1.02)
    ax.set_yticks([])
    ad = "Standart normal dağılım" if s.sd is None else f"t dağılımı (sd = {tr(s.sd, 0 if s.sd == int(s.sd) else 1)})"
    ax.set_xlabel(ad, color=SOLUK)
    ek = ", görünmez" if s.p < .001 else ""
    fig.legend(handles=[
        Patch(facecolor=KIRMIZI, alpha=.4, label=f"Ret bölgesi (α = {tr(alfa)})"),
        Patch(facecolor="none", edgecolor=MAVI, hatch="////", label=f"p-değeri alanı ({p_esit(s.p)}{ek})"),
        Line2D([], [], color=MAVI, lw=2, label="Test istatistiği")],
        loc="outside lower center", ncols=2, frameon=False, fontsize=9, labelcolor=YAZI)
    return fig
