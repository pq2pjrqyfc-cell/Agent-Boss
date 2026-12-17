#!/usr/bin/env python3
"""Hent ordret lovtekst fra retsinformation.dk (ELI-XML) – lovbibliotek, Money Maker.

Brug:
  python hent.py status                     # tjek Status/ændringer for alle love i LOVE
  python hent.py tekst lta/2025/1184 18 20a # skriv ordret tekst af §§ som markdown

Tirsdagstjek: kør "status" og sammenlign med INDEX.md. "Status=Valid" = stadig gældende
(en afløst LBK får en anden status). Nye linjer i ændringslisten = nye ændringslove → AENDRINGSLOG.md.
Tilføj nye love/ændringslove i LOVE nedenfor. Ældre dokumenter (fx LOV 227/2002) har ingen
tekst i XML'en; kun metadata.
Kun kilde: https://www.retsinformation.dk/eli/<type>/<år>/<nr>/xml. Lovtekst er fri (ophavsretslovens § 9).
"""
import sys, re, urllib.request, xml.etree.ElementTree as ET

BASE = "https://www.retsinformation.dk/eli/"
LOVE = {  # navn: ELI (grundlinje i INDEX.md)
    "Forbrugeraftaleloven": "lta/2025/1184", "Forbrugeraftaleloven ændr. (§ 20 a)": "lta/2025/723",
    "Grønne udsagn (ændr.)": "lta/2025/558", "Købeloven": "lta/2021/1853",
    "Markedsføringsloven": "lta/2024/1420", "Markedsføringsloven ændr. (kredit)": "lta/2025/1322",
    "E-handelsloven": "lta/2002/227", "Prismærkning": "lta/2017/1696", "Prismærkning ændr. (§ 9 a)": "lta/2021/2292",
    "Prismærkning ændr. (brændstof)": "lta/2025/1351", "Produktloven": "lta/2026/22",
    "Databeskyttelsesloven": "lta/2024/289", "Ophavsretsloven": "lta/2023/1093", "Ophavsret ændr.": "lta/2024/676",
    "Varemærkeloven": "lta/2019/88", "Momsloven": "lta/2024/209", "Momsloven ændr. (undervisning)": "lta/2025/1783",
    "Bogføringsloven": "lta/2022/700", "Lov om reparation af varer (ændrer købeloven)": "lta/2026/723", "Bogføringssystemer BEK": "lta/2024/205", "Bogføringssystemer ændr.": "lta/2025/303",
}

def hent(eli):
    req = urllib.request.Request(BASE + eli + "/xml", headers={"User-Agent": "lovbibliotek/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return ET.fromstring(r.read())

def meta(root):
    m = root.find("Meta"); g = lambda t: (m.findtext(t) or "").strip()
    # Retsinformations liste over ændringer til dokumentet (journalnr., dato, titel).
    # Journalnr. A<år><nr*10, 7 cifre>… → fx A20260072330 = LOV 723/2026.
    ch = list(zip([t.text for t in m.findall("Ref_Accn")], [t.text for t in m.findall("Ref_Af")], [t.text for t in m.findall("Ref_Text")]))
    return {"titel": g("DocumentTitle"), "nr": g("Number"), "dato": g("DiesSigni"), "status": g("Status"),
            "type": g("DocumentType").split()[0], "aendringer": ch}

def tekst(el):
    """Ordret tekst af et stk.; hvert nr./litra på egen linje (indrykket)."""
    lines = [[0, []]]
    def walk(e, ind):
        for c in e:
            if c.tag == "Nota": continue
            if c.tag == "Indentatio":
                lines.append([ind + 1, []]); walk(c, ind + 1); lines.append([ind, []])
            elif c.tag in ("Explicatus", "Char"):
                s = "".join(c.itertext()).replace("\u200d", "").strip()
                if s and not (c.tag == "Explicatus" and s.startswith("§")): lines[-1][1].append(s)
            else:
                walk(c, ind)
    walk(el, 0)
    return ["  " * i + re.sub(r"\s+", " ", " ".join(w)).strip() for i, w in lines if w]

def norm(x): return re.sub(r"[§.\s]", "", x).lower()

def paragraffer(root):
    d = {}
    for p in root.iter("Paragraf"):
        ex = (p.findtext("Explicatus") or "").strip()
        if not ex.startswith("§"): continue
        key = norm(ex)
        if key in d: continue  # første forekomst = selve loven (ikke ændringsbestemmelser)
        stk = []
        for s in p.findall("Stk"):
            stk.append("\n".join(tekst(s)))
        d[key] = (ex.rstrip("."), stk)
    return d

def som_md(ex, stk):
    out = [f"**{ex}.**", ">"]
    for s in stk:
        for l in s.splitlines():
            n = (len(l) - len(l.lstrip(" "))) // 2
            out.append("> " + ("&nbsp;&nbsp;&nbsp;&nbsp;" * n) + l.strip() + "  ")
        out.append(">")
    return "\n".join(out[:-1])

if __name__ == "__main__":
    if sys.argv[1] == "status":
        for navn, eli in LOVE.items():
            m = meta(hent(eli))
            print(f"{navn}\t{eli}\t{m['type']} {m['nr']} af {m['dato']}\tStatus={m['status']}\tændringer={len(m['aendringer'])}")
            for a in m["aendringer"]: print("    ", *a)
    elif sys.argv[1] == "tekst":
        r = hent(sys.argv[2]); ps = paragraffer(r)
        for a in sys.argv[3:]:
            k = norm(a)
            print(som_md(*ps[k]) if k in ps else f"**§ {a}: IKKE FUNDET i {sys.argv[2]}**"); print()

def aendringer(root):
    """Ændringslove: liste af (paragraf i ændringsloven, nr., instruks, ny tekst)."""
    ud = []
    for p in root.iter("Paragraf"):
        ex = (p.findtext("Explicatus") or "").strip()
        for a in p.iter("Aendring"):
            nr = "".join(a.find("AendringsNummer").itertext()).strip() if a.find("AendringsNummer") is not None else ""
            d = a.find("AendringDefinition"); n = a.find("AendringNyTekst")
            ud.append((ex, nr, " ".join(tekst(d)) if d is not None else "", "\n".join(tekst(n)) if n is not None else ""))
    return ud
