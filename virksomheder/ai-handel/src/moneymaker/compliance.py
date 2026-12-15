"""Juridiske regler som kode (Mads' ønske 15-12-2026). Rene funktioner uden database.

Gatewayen kalder dem, før en tekst publiceres, et AI-motiv foreslås, eller en kundes
design sendes til tryk. Princippet er "fail closed": det, vi ikke kan vise er lovligt,
stoppes eller holdes til et menneske. Listerne fanger kendte mønstre; de kan ikke
garantere alt (fx et ukendt fotografs billede). Derfor kræves også kundens
rettighedserklæring og et automatisk indholdstjek, og usikre sager holdes tilbage.

Kilder: docs/jura/kilder.md. Ændringer i reglerne kræver PR og Mads' ja (ingen agent må ændre dem).
"""
import re
import unicodedata

# ---------------------------------------------------------------- ophavsret og varemærker
# Kendte varemærker, figurer og klubber, der ikke må trykkes eller nævnes i vores tekster.
# Listen er bevidst bred; et fejlagtigt stop er billigere end et krænkelseskrav.
IP_BLOCKLIST = (
    "nike", "adidas", "puma", "reebok", "new balance", "under armour", "north face", "supreme",
    "gucci", "chanel", "louis vuitton", "prada", "dior", "hermes", "versace", "balenciaga", "rolex",
    "apple", "iphone", "google", "microsoft", "samsung", "tesla", "ferrari", "porsche", "bmw", "mercedes",
    "coca-cola", "coca cola", "pepsi", "red bull", "carlsberg", "tuborg", "heineken", "mcdonalds", "mcdonald's", "starbucks",
    "lego", "disney", "pixar", "marvel", "dc comics", "star wars", "harry potter", "hogwarts", "pokemon", "pikachu",
    "nintendo", "super mario", "zelda", "minecraft", "fortnite", "roblox", "playstation", "xbox", "sonic",
    "mickey mouse", "minnie mouse", "frozen", "elsa", "spider-man", "spiderman", "batman", "superman", "barbie",
    "hello kitty", "peppa pig", "paw patrol", "bluey", "simpsons", "shrek", "minions", "teenage mutant",
    "netflix", "hbo", "spotify", "youtube", "tiktok", "instagram", "facebook",
    "fifa", "uefa", "champions league", "premier league", "superliga", "dbu", "nfl", "nba", "olympic", "ol 20",
    "fck", "f.c. københavn", "fc københavn", "brøndby", "agf", "fc midtjylland", "real madrid", "barcelona fc",
    "manchester united", "liverpool fc", "juventus", "bayern münchen",
    "jägermeister", "playboy", "harley-davidson", "jeep", "nasa",
)
# Formuleringer, der beder en AI om at efterligne en levende kunstner, et værk eller en kendt person.
IMITATION_PATTERNS = (
    r"\bi stil(?:en)? (?:med|af|som)\b", r"\bin the style of\b", r"\bstyle of\b", r"\bà la\b", r"\ba la\b",
    r"\bkopi af\b", r"\bcopy of\b", r"\binspireret af\b", r"\binspired by\b", r"\bportræt af\b",
    r"\bportrait of\b", r"\bfan ?art\b", r"\blogo\b", r"\bofficiel\b", r"\bofficial\b", r"\blicens",
)
# Kendte personer kan ikke listes; ordene her udløser et stop, fordi AI-motiver af virkelige personer kræver samtykke.
REAL_PERSON_WORDS = (r"\bkendt person\b", r"\bcelebrity\b", r"\bkongehuset\b", r"\bdronning\b", r"\bkong frederik\b",
                     r"\bprins\b", r"\bprinsesse\b", r"\bstatsminister\b", r"\bpræsident\b")

# ---------------------------------------------------------------- markedsføring
# Generelle miljøudsagn og klimakompensation er forbudt fra 27-09-2026 (dir. 2024/825, markedsføringsloven).
GREEN_CLAIMS = (
    r"miljøvenlig", r"miljøbevidst", r"miljørigtig", r"\bgrøn(?:t|ne)? (?:valg|omstilling|profil|fremtid|samvittighed|produkt|vare)", r"\bgrønnere\b", r"\bøko\b", r"\beco\b", r"bæredygtig",
    r"sustainable", r"klimavenlig", r"klimaneutral", r"co2[- ]?neutral", r"co₂[- ]?neutral", r"klimakompenser",
    r"nul[- ]?udledning", r"carbon[- ]?neutral", r"naturvenlig", r"bionedbrydelig", r"biodegradable",
    r"genanvendelig", r"genbrugsvenlig", r"plastfri", r"giftfri", r"\bren samvittighed\b",
)
# Falsk hast og knaphed (markedsføringsloven bilag 1 nr. 7) – vi har intet lager, så knaphed er aldrig sand.
URGENCY = (r"kun i dag", r"sidste chance", r"\bfå tilbage\b", r"få på lager", r"udsolgt snart", r"næsten udsolgt",
           r"skynd dig", r"kun \d+ tilbage", r"tilbuddet udløber", r"limited edition", r"begrænset antal", r"nedtælling")
# Prisnedsættelser kræver førpris = laveste pris de seneste 30 dage (prisoplysningsreglerne).
PRICE_CUT = (r"\btilbud\b", r"\bspar\b", r"\budsalg\b", r"\brabat\b", r"\bnedsat\b", r"\bførpris\b", r"\bfør \d",
             r"\bnu kun\b", r"-\s?\d+\s?%", r"\d+\s?% (?:rabat|off)", r"\bsale\b", r"black friday", r"halv pris")
# Påstande vi ikke kan dokumentere automatisk (markedsføringsloven § 5 og § 13: påstande skal kunne dokumenteres).
UNPROVEN = (r"\bbedst(?:e)?\b", r"\bbilligst(?:e)?\b", r"\bnr\.? ?1\b", r"\bnummer 1\b", r"\bmarkedets\b", r"\bdanmarks\b",
            r"\bverdens\b", r"\bgaranti\b", r"\bgaranteret\b", r"\b100 ?%", r"\bklinisk\b", r"\btestvinder\b",
            r"\bdansk ?produceret\b", r"\bmade in denmark\b", r"\bhåndlavet\b", r"\bhandmade\b", r"\bøkologisk\b",
            r"\bcertificeret\b", r"\bgodkendt af\b", r"\banbefalet af\b", r"\bhelbred", r"\bkurerer\b", r"\bhelende\b")
# Anmeldelser og stjerner må kun vises, når vi kan dokumentere, at de kommer fra rigtige købere (bilag 1 nr. 23 b-c, § 6 b).
REVIEWS = (r"anmeldelse", r"\breview", r"\bstjerner\b", r"★", r"⭐", r"\b\d[.,]?\d? ?/ ?5\b", r"kunder siger",
           r"tilfredse kunder", r"trustpilot", r"\banbefaler os\b", r"\bratings?\b")
# Vores egne gratis-udsagn er kun sande om fragt (fri fragt indgår i prisen).
FREE = r"\bgratis\b|\bfree\b"
FREE_OK = r"\b(?:gratis|fri) (?:fragt|levering|forsendelse)\b|\bfree shipping\b"
# Udsagn der fratager forbrugeren rettigheder (ugyldige og vildledende).
RIGHTS_DENIAL = (r"ingen fortrydelsesret", r"ingen returret", r"ingen retur", r"bytte ikke", r"kan ikke returneres",
                 r"ingen reklamation", r"no returns", r"non-refundable", r"ingen refusion")

PERSONAL_NOTICE = r"fortrydelsesret"   # personlige varer skal tydeligt nævne undtagelsen før købet (FAL § 18, stk. 2, nr. 3)


def _norm(text: str) -> str:
    return unicodedata.normalize("NFKC", text or "").lower()


def _hits(text: str, patterns) -> list:
    t = _norm(text)
    return [p for p in patterns if re.search(p, t)]


def brand_hits(text: str) -> list:
    t = " " + re.sub(r"[^\wæøåäöü&'.-]+", " ", _norm(text).replace("_", " ")) + " "
    return [b for b in IP_BLOCKLIST if re.search(r"(?<![\wæøå])" + re.escape(b) + r"(?![\wæøå])", t)]


# ---------------------------------------------------------------- offentlige tjek
def check_marketing_text(text: str, *, personal: bool = False, before_price_ok: bool = False,
                         reviews_verified: bool = False) -> list:
    """Returnerer en liste af brud (tom = lovlig efter vores regler). Bruges på produkttekster og markedsføring."""
    v = []
    if brand_hits(text):
        v.append("ip_brand:" + ",".join(brand_hits(text)))
    if _hits(text, GREEN_CLAIMS):
        v.append("green_claim")              # forbudt uden anerkendt dokumentation; vi har ingen
    if _hits(text, URGENCY):
        v.append("false_urgency")
    if _hits(text, PRICE_CUT) and not before_price_ok:
        v.append("price_cut_without_30_day_price")
    if _hits(text, UNPROVEN):
        v.append("unproven_claim")
    if _hits(text, REVIEWS) and not reviews_verified:
        v.append("unverified_reviews")
    t = _norm(text)
    if re.search(FREE, t) and not re.search(FREE_OK, t):
        v.append("free_claim")
    if _hits(text, RIGHTS_DENIAL) and not personal:
        v.append("denies_consumer_rights")
    if personal and not re.search(PERSONAL_NOTICE, t):
        v.append("personal_without_withdrawal_notice")
    return v


def check_ai_motif(title: str, prompt: str = "") -> list:
    """Tjek af vores egne AI-motiver (titel + den prompt, der lavede billedet)."""
    both = f"{title}\n{prompt}"
    v = []
    if brand_hits(both):
        v.append("ip_brand:" + ",".join(brand_hits(both)))
    if _hits(both, IMITATION_PATTERNS):
        v.append("ip_imitation")
    if _hits(both, REAL_PERSON_WORDS):
        v.append("real_person")
    return v


def check_customer_design(d: dict) -> tuple:
    """Kundens eget billede/tekst/logo. Returnerer (status, grunde), status = approved | held | rejected.

    d: rights_confirmed (bool, kunden har krydset af), customer_text, filename,
       moderation: {"status": "clear"|"uncertain"|"flagged", "logos": [...], "persons": int},
       people_consent_confirmed (bool, kræves hvis der er personer på billedet)."""
    reasons = []
    if d.get("rights_confirmed") is not True:
        return "rejected", ["rights_not_confirmed"]
    text = f"{d.get('customer_text', '')}\n{d.get('filename', '')}"
    if brand_hits(text):
        reasons.append("ip_brand:" + ",".join(brand_hits(text)))
    m = d.get("moderation")
    if not isinstance(m, dict) or m.get("status") not in ("clear", "uncertain", "flagged"):
        return "held", ["moderation_missing"]
    if m.get("status") == "flagged":
        reasons.append("content_flagged")
    if m.get("logos"):
        reasons.append("logo_detected")
    if reasons:
        return "rejected", reasons
    persons = m.get("persons", 0)
    if type(persons) is not int or persons < 0:
        return "held", ["moderation_invalid"]
    if persons > 0 and d.get("people_consent_confirmed") is not True:
        return "held", ["persons_without_consent"]
    if m.get("status") == "uncertain":
        return "held", ["moderation_uncertain"]
    return "approved", []
