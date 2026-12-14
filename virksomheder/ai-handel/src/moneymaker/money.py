"""Deterministisk økonomi i heltal-øre (D05, P05). Ingen float i beløb."""
from dataclasses import dataclass

MIN_CONTRIBUTION_ORE = 4000      # mindst 40 DKK dækningsbidrag
MIN_MARGIN_BPS = 3500            # mindst 35 % dækningsgrad
MAX_PURCHASE_ORE = 10000         # indkøb maks. 100 DKK
START_CAPITAL_MAX_ORE = 100000   # startkapital maks. 1.000 DKK


def vat_part(gross_ore: int, vat_rate_bps: int) -> int:
    """Momsandel af et bruttobeløb (fx 2500 bps = 25 %). Rundes op til nærmeste øre (forsigtigt)."""
    if gross_ore < 0 or vat_rate_bps < 0:
        raise ValueError("negativ værdi")
    num = gross_ore * vat_rate_bps
    den = 10000 + vat_rate_bps
    return -(-num // den)


@dataclass(frozen=True)
class Economics:
    net_revenue_ore: int   # ekskl. moms, inkl. fragtbetaling fra kunden
    variable_costs_ore: int  # vare + fragt + gebyrer + told + returreserve + øvrige

    @property
    def contribution_ore(self) -> int:
        return self.net_revenue_ore - self.variable_costs_ore

    @property
    def margin_bps(self) -> int:
        if self.net_revenue_ore <= 0:
            return -10**9
        return (self.contribution_ore * 10000) // self.net_revenue_ore

    def ok(self) -> bool:
        return (self.net_revenue_ore > 0 and self.variable_costs_ore >= 0
                and self.contribution_ore >= MIN_CONTRIBUTION_ORE
                and self.contribution_ore * 10000 >= MIN_MARGIN_BPS * self.net_revenue_ore)


def order_economics(gross_ore, vat_ore, supplier_cost_ore, shipping_cost_ore, fee_ore, return_reserve_ore, duty_ore=0) -> Economics:
    for v in (gross_ore, vat_ore, supplier_cost_ore, shipping_cost_ore, fee_ore, return_reserve_ore, duty_ore):
        if v < 0:
            raise ValueError("negativ værdi")
    return Economics(gross_ore - vat_ore, supplier_cost_ore + shipping_cost_ore + fee_ore + return_reserve_ore + duty_ore)


def product_score(s: dict) -> int:
    """Produktscore efter specifikationens vægte (maks 100). Input er 0..1 pr. kriterium."""
    w = {"demand": 20, "contribution": 20, "competition": 10, "supplier": 10, "delivery": 10,
         "quality": 10, "automation": 10, "return_risk": 5, "upsell": 5}
    if set(s) != set(w):
        raise ValueError("ukendte eller manglende kriterier")
    total = 0
    for k, weight in w.items():
        v = s[k]
        if not 0 <= v <= 1:
            raise ValueError(k)
        total += round(v * weight)
    return total


def score_decision(score: int) -> str:
    return "launch" if score >= 90 else "investigate" if score >= 80 else "observe" if score >= 70 else "reject"
