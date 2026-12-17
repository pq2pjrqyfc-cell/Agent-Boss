"""Regn produktkandidater igennem margin-reglerne (D05) med offentlige Printful-priser.

Kilder og antagelser står i docs/beslutninger/leverandoer-kandidater.md.
Alle tal er skøn fra offentlige sider; de skal genbekræftes i Printfuls katalog, når kontoen findes.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from moneymaker.money import order_economics, vat_part, MAX_PURCHASE_ORE

USD_DKK_MILLI = 6949          # 1 USD = 6,9489 DKK (14-12-2026)
FEE_BPS = 99                  # Flatpay Online, EU-kort 0,99 %
RETURN_RESERVE_BPS = 500      # antagelse: 5 % af salgsprisen til fejl/reklamationer
VAT_BPS = 2500                # dansk moms

def usd(c): return c * USD_DKK_MILLI // 1000   # cents -> øre

# navn, vare-cents, fragt-cents, salgspris DKK inkl. moms og fri fragt
KANDIDATER = [
    ("T-shirt (Bella+Canvas 3001)", 1350, 499, 199),
    ("T-shirt (Bella+Canvas 3001)", 1350, 499, 249),
    ("Krus 11 oz", 595, 539, 149),
    ("Krus 11 oz", 595, 539, 179),
    ("Plakat lille", 550, 579, 169),
    ("Plakat lille", 550, 579, 199),
    ("Mobilcover", 1095, 499, 199),   # fragt antaget som t-shirt
    ("Mobilcover", 1095, 499, 229),
    ("Hættetrøje", 2200, 729, 349),
    ("Hættetrøje", 2200, 729, 449),
]

def main():
    print(f"{'Produkt':30} {'Pris':>5} {'Indkøb':>7} {'Fragt':>6} {'DB kr':>7} {'DG %':>6}  Dom")
    for navn, vare, fragt, pris in KANDIDATER:
        gross = pris * 100
        vare_o, fragt_o = usd(vare), usd(fragt)
        fee = -(-gross * FEE_BPS // 10000)
        res = gross * RETURN_RESERVE_BPS // 10000
        e = order_economics(gross, vat_part(gross, VAT_BPS), vare_o, fragt_o, fee, res)
        grunde = []
        if vare_o > MAX_PURCHASE_ORE: grunde.append("indkøb over 100 kr.")
        if not e.ok(): grunde.append("for lav margin")
        dom = "OK" if not grunde else "AFVIST: " + ", ".join(grunde)
        print(f"{navn:30} {pris:>5} {vare_o/100:>7.2f} {fragt_o/100:>6.2f} {e.contribution_ore/100:>7.2f} {e.margin_bps/100:>6.1f}  {dom}")

if __name__ == "__main__":
    main()
