"""Kører fase 7-simuleringen og gemmer resultatet som evidens. Kør: python ops/run_simulation.py"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tests.helpers import World  # noqa: E402
from moneymaker import simulation  # noqa: E402

w = World()
w.catalog()
w.country("SE", 2500)
r = simulation.run(w, n=120)
out = ROOT / "docs" / "evidence" / f"simulation_seed{r['seed']}.json"
out.write_text(json.dumps(r, indent=2, ensure_ascii=False, sort_keys=True), encoding="utf-8")
print(json.dumps(r, indent=2, ensure_ascii=False, sort_keys=True))
