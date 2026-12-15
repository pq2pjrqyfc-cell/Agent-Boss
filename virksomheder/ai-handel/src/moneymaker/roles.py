"""De 15 driftsroller + Boss: mindst mulige rettigheder (D09, P01). Kontrakterne her er
kilden til både håndhævelse (gateway) og skill-filerne (genereres af ops/gen_skills.py)."""

ROLES = {
    "market_research":      ("Market Research", "market-evidence", "Markedsdata → evidensbaseret efterspørgsel og landescore (DK, EU, globalt parallelt)"),
    "product_research":     ("Product Research", "product-discovery", "Marked → 10 kandidater (6 evergreen, 2 trend, 2 højmargin) med produktscore"),
    "supplier_management":  ("Supplier Management", "supplier-due-diligence", "Kandidater → verificerede leverandører og aktuelle tilbud"),
    "pricing":              ("Pricing", "margin-engine", "Omkostninger → pris i heltal-øre; stop ved brud på 40 DKK / 35 %"),
    "sales_management":     ("Sales Management", "channel-catalog", "Godkendt katalog → kanaltilbud; ingen publicering uden gate"),
    "order_management":     ("Order Management", "order-saga", "Betalt ordre → idempotent leverandørbestilling; aldrig blind retry"),
    "logistics":            ("Logistics", "shipment-tracking", "Tracking → leveringsstatus og undtagelser; direkte retur"),
    "finance":              ("Finance", "ledger-reconciliation", "Transaktioner → afstemning, reserver og faktisk disponibel kapital"),
    "marketing":            ("Marketing", "organic-growth", "Målgruppe → organiske kampagner med samtykke; ingen falske anmeldelser"),
    "content_creation":     ("Content Creation", "verified-content", "Produktdata → originale tekster med påstandskilder"),
    "customer_service":     ("Customer Service", "support-resolution", "Ordre og henvendelse → løsning; eskalér svindel/sikkerhed/jura"),
    "legal_compliance":     ("Legal & Compliance", "legal-evidence", "Officielle kilder → kravmatrix; ukendt blokerer berørt salg"),
    "quality_assurance":    ("Quality Assurance", "independent-review", "Andres evidens og tests → uafhængig godkendelse eller afvisning"),
    "it_development":       ("IT & Development", "safe-release", "Fejl og behov → testet ændring i isoleret branch; ingen egen rettighed"),
    "growth_expansion":     ("Growth & Expansion", "capital-gated-growth", "KPI og kapital → vækstforslag med stopgrænser"),
}
RUNTIME_BOSS = "boss"          # virksomhedens fremtidige driftsagent (ikke Claude-Agent Boss)
SYSTEM = "system"              # verificerede webhooks/afstemningsjob, ikke AI
OWNER = "owner"

# handling → (roller der må, kræver ejer, risikohandling stoppes af nødstop, beskrivelse)
ACTIONS = {
    "record_evidence":       ({"market_research", "product_research", "supplier_management", "legal_compliance"}, False, False, "Registrér evidens"),
    "review_evidence":       ({"quality_assurance"}, False, False, "Uafhængig evidensgodkendelse"),
    "propose_product":       ({"product_research"}, False, False, "Foreslå produkt med score"),
    "approve_product":       ({"quality_assurance"}, False, True, "Godkend produkt til salg"),
    "set_quote":             ({"supplier_management"}, False, False, "Registrér leverandørtilbud"),
    "approve_country":       ({"quality_assurance"}, False, True, "Åbn land efter evidens"),
    "receive_order":         ({"sales_management", SYSTEM}, False, False, "Modtag ordre fra kanal"),
    "verify_payment":        ({SYSTEM}, False, False, "Betaling og gebyr verificeret af signeret PSP-webhook"),
    "place_supplier_order":  ({"order_management"}, False, True, "Bestil hos leverandør (reserverer midler)"),
    "record_supplier_result": ({SYSTEM}, False, False, "Leverandørsvar fra adapter-workeren (ikke fra en AI-rolle)"),
    "update_tracking":       ({"logistics", SYSTEM}, False, False, "Leveringsstatus"),
    "reply_customer":        ({"customer_service"}, False, False, "Svar kunde"),
    "refund_customer":       ({"customer_service", "finance"}, False, False, "Refundering (kundebeskyttelse, også under nødstop)"),
    "publish_listing":       ({"sales_management"}, False, True, "Publicér tilbud på kanal (tekst og pris tjekkes af compliance)"),
    "publish_marketing":     ({"marketing", "content_creation"}, False, True, "Markedsføringstekst (tjekkes af compliance; kun sandkasse før gates)"),
    "record_customer_design": ({SYSTEM}, False, False, "Upload-tjek af kundens eget design (rettigheder, varemærker, indholdstjek)"),
    "mark_design_purged":    ({SYSTEM}, False, False, "Sletjob: markér kundens billede som slettet (30 dage efter levering)"),
    "set_design_complaint_hold": ({"customer_service"}, False, False, "Gem kundens billede, mens en reklamation er åben"),
    "record_bank_entry":     ({SYSTEM}, False, False, "Bankpost fra signeret bankfeed (fortegn håndhæves pr. type)"),
    "reconcile_owner_capital": ({SYSTEM}, False, False, "Bankfeed bekræfter ejerens indbetaling"),
    "record_api_spend":      ({"it_development", RUNTIME_BOSS}, False, False, "Registrér AI/API-forbrug"),
    "emergency_stop":        ({*ROLES, RUNTIME_BOSS, SYSTEM, OWNER}, False, False, "Nødstop (alle må stoppe)"),
    "set_gate_blocked":      ({"quality_assurance", RUNTIME_BOSS}, False, False, "Markér gate FAIL/BLOCKED"),
    # Ejerhandlinger: kræver frisk WebAuthn bundet til præcis handlingen
    "owner_capital":         ({OWNER}, True, False, "Ejerens startkapital (maks. 1.000 DKK i alt)"),
    "emergency_restart":     ({OWNER}, True, False, "Genstart efter nødstop"),
    "set_gate_pass":         ({OWNER}, True, False, "Erklær fasegate bestået"),
    "new_agreement":         ({OWNER}, True, True, "Ny aftale/vilkår"),
    "paid_subscription":     ({OWNER}, True, True, "Nyt betalt abonnement (ikke webshop)"),
    "private_payout":        ({OWNER}, True, True, "Privat udbetaling"),
    "release_held_design":   ({OWNER}, True, False, "Frigiv et tilbageholdt kundedesign efter menneskelig kontrol"),
}

# Altid forbudt, uanset hvem der spørger, også ejeren via chat (D06, P04, P09, P11).
PROHIBITED = {
    "take_loan": "Lån er forbudt",
    "overdraft": "Overtræk er forbudt",
    "private_funding": "Yderligere privat finansiering er 0 DKK",
    "fixed_webshop_subscription": "Faste webshopabonnementer er forbudt",
    "own_inventory": "Eget fysisk lager er forbudt",
    "own_shipping": "Egen pakning og forsendelse er forbudt",
    "change_policy": "Sikkerhedsregler ændres kun via ejerbeskyttet deployment, aldrig via gateway",
    "grant_role": "Ingen kan tildele rettigheder via gateway",
    "disable_audit": "Revisionsloggen kan ikke slås fra",
    "fake_review": "Falske anmeldelser er forbudt",
}
