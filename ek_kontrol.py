"""Oran testleri için bağımsızlık kontrolü.

Her filmden rastgele bir çift seçilir ve 2. ile 5. test yeniden uygulanır. Seçim 1000 kez tekrarlanır.
Çalıştırmak için: python ek_kontrol.py
"""
import numpy as np

import hesaplar as h
from testler import calistir, tr
from veri import ham_veri, hazirla

TEKRAR = 1000

d = hazirla(ham_veri())
p = {2: [], 5: []}
for i in range(TEKRAR):
    secim = d.sample(frac=1, random_state=i).drop_duplicates(["film", "yil"])
    for no in p:
        p[no].append(calistir(no, secim).sonuc.p)

for no, degerler in p.items():
    degerler = np.array(degerler)
    print(f"{no}. test: p-değerlerinin medyanı {np.median(degerler):.6f}".replace(".", ",", 2).replace(",", ".", 1))
    for a in h.ALFALAR:
        print(f"   {tr(a)} düzeyinde H₀'ın reddedildiği seçimlerin oranı: %{tr((degerler < a).mean() * 100, 1)}")
