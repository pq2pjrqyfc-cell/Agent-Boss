"""Laveste salgspris (hele kroner, inkl. moms, fri fragt), der klarer margin-reglerne (D05).

Bruges til varer med kundens eget tryk. Samme antagelser og kilder som ops/margin_kandidater.py.
Reserve 5 % = almindelig vare med fortrydelsesret. Reserve 2 % = personlig vare, der er undtaget
fortrydelsesret (kun fejl, som leverandøren for det meste dækker). Begge er antagelser.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from moneymaker.money import order_economics, vat_part, MAX_PURCHASE_ORE
from margin_kandidater import usd, FEE_BPS, VAT_BPS

VARER = [  # navn, vare-cents, fragt-cents (Printful, gratis plan, Europa)
    ("T-shirt (Bella+Canvas 3001)", 1350, 499),
    ("Krus 11 oz", 595, 539),
    ("Plakat lille", 550, 579),
    ("Mobilcover", 1095, 499),
    ("Hættetrøje", 2200, 729),
]

def minpris(vare, fragt, reserve_bps):
    for kr in range(50, 2000):
        g = kr * 100
        e = order_economics(g, vat_part(g, VAT_BPS), usd(vare), usd(fragt), -(-g * FEE_BPS // 10000), g * reserve_bps // 10000)
        if e.ok():
            return kr
    return None

if __name__ == "__main__":
    print(f"{'Vare':30} {'Indkøb':>7} {'Min. pris (5 %)':>16} {'Min. pris (2 %)':>16}  Bemærkning")
    for navn, v, f in VARER:
        note = "indkøb over 100 kr. (afvises)" if usd(v) > MAX_PURCHASE_ORE else ""
        print(f"{navn:30} {usd(v)/100:>7.2f} {minpris(v,f,500):>16} {minpris(v,f,200):>16}  {note}")
