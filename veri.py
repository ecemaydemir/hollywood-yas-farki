"""Veri setinin okunması ve ön işleme adımları."""
from pathlib import Path

import numpy as np
import pandas as pd

DOSYA = Path(__file__).parent / "data" / "age_gaps.csv"
KAYNAK = "https://github.com/rfordatascience/tidytuesday/tree/main/data/2023/2023-02-14"

# Nicel değişkenler: sütun adı -> ekranda görünen ad
NICEL = {
    "yas_farki": "Yaş farkı",
    "erkek_yasi": "Erkeğin yaşı",
    "kadin_yasi": "Kadının yaşı",
    "yil": "Filmin yılı",
}


def ham_veri():
    return pd.read_csv(DOSYA)


def hazirla(ham):
    """Ham tabloyu analizde kullanılacak tabloya çevirir."""
    # 1) Bağımlı testte kadın ve erkek yaşı karşılaştırıldığı için kadın-erkek çiftler seçilir.
    d = ham[ham["character_1_gender"] != ham["character_2_gender"]].copy()

    # 2) Yaşlar "erkeğin yaşı" ve "kadının yaşı" sütunlarına ayrılır.
    birinci_erkek = d["character_1_gender"] == "man"
    sonuc = pd.DataFrame({
        "film": d["movie_name"],
        "yil": d["release_year"],
        "erkek_yasi": np.where(birinci_erkek, d["actor_1_age"], d["actor_2_age"]),
        "kadin_yasi": np.where(birinci_erkek, d["actor_2_age"], d["actor_1_age"]),
        "yas_farki": d["age_difference"],
    })

    # 3) Erkeğin daha büyük olup olmadığını gösteren evet/hayır sütunu eklenir.
    sonuc["erkek_buyuk"] = sonuc["erkek_yasi"] > sonuc["kadin_yasi"]
    return sonuc.reset_index(drop=True)


def film_ortalamalari(d):
    """Aynı filmdeki çiftlerin ortalamasını alır, böylece her film bir kez sayılır."""
    return d.groupby(["film", "yil"], as_index=False)[
        ["erkek_yasi", "kadin_yasi", "yas_farki"]].mean()
