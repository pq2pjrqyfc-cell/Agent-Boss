"""Indholdstjek af kundens billede med Google Cloud Vision (logoer, ansigter, SafeSearch).

API: POST https://vision.googleapis.com/v1/images:annotate (cloud.google.com/vision/docs).
Pris (læst 15-12-2026, cloud.google.com/vision/pricing): de første 1.000 enheder pr. funktion pr. måned er
gratis, derefter 1,50 USD pr. 1.000. Vi bruger 3 funktioner pr. billede.
Svaret oversættes til compliance-formatet {"status", "logos", "persons"}. Al tvivl bliver "uncertain",
og fejl kastes videre, så personal_designs.run_moderation holder designet tilbage (fail closed).
"""
import base64, json, urllib.request

URL = "https://vision.googleapis.com/v1/images:annotate"
LEVEL = {"UNKNOWN": 2, "VERY_UNLIKELY": 0, "UNLIKELY": 1, "POSSIBLE": 2, "LIKELY": 3, "VERY_LIKELY": 4}
LOGO_MIN_SCORE = 0.5


def interpret(resp: dict) -> dict:
    r = resp["responses"][0]
    if "error" in r:
        raise RuntimeError("vision_error")
    ss = r.get("safeSearchAnnotation")
    if not isinstance(ss, dict):
        raise RuntimeError("no_safesearch")
    lv = {k: LEVEL.get(ss.get(k, "UNKNOWN"), 2) for k in ("adult", "violence", "racy")}
    logos = sorted({l.get("description", "?") for l in r.get("logoAnnotations", []) if l.get("score", 1) >= LOGO_MIN_SCORE})
    persons = len(r.get("faceAnnotations", []))
    if lv["adult"] >= 3 or lv["violence"] >= 3 or lv["racy"] >= 4:
        status = "flagged"
    elif max(lv.values()) >= 2:
        status = "uncertain"
    else:
        status = "clear"
    return {"status": status, "logos": logos, "persons": persons}


class GoogleVisionModerator:
    is_mock = False

    def __init__(self, api_key: str, opener=urllib.request.urlopen):
        self._key, self._open = api_key, opener

    def check(self, data: bytes) -> dict:
        body = json.dumps({"requests": [{"image": {"content": base64.b64encode(data).decode()},
                                         "features": [{"type": "LOGO_DETECTION"}, {"type": "SAFE_SEARCH_DETECTION"},
                                                      {"type": "FACE_DETECTION"}]}]}).encode()
        req = urllib.request.Request(URL, data=body, method="POST",
                                     headers={"Content-Type": "application/json", "X-Goog-Api-Key": self._key})
        with self._open(req, timeout=15) as resp:
            return interpret(json.loads(resp.read()))
