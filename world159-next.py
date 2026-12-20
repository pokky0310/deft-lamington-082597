from pathlib import Path
import shutil,json
BASE_RUN=50570148799
LABEL="Stage201 inspection — exact public startup source (no deployment)"
QA="movement"
out=Path("qa-results");out.mkdir(exist_ok=True)
for n in ["world159-preview.html","world159-game.js","world159-game-mobile.js.gz","world159-assets.js","world159-build.txt"]:
 p=Path("_site")/n
 if p.is_file():shutil.copy2(p,out/n)
(out/"sizes.json").write_text(json.dumps({str(p.relative_to("_site")):p.stat().st_size for p in Path("_site").rglob("*") if p.is_file()},indent=2))
# Intentionally stop here. This inspection must never deploy or change the live game.
raise SystemExit("INSPECTION_ONLY: collected exact startup sources; publication intentionally blocked")
