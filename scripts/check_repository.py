"""Offline validation; not a substitute for Hassfest/HACS."""
import ast,json,struct
from pathlib import Path
root=Path(__file__).resolve().parents[1];domain="raiffeisen_mortgage_rates"
assert [p.name for p in (root/"custom_components").iterdir() if p.is_dir() and p.name!="__pycache__"]==[domain]
component=root/"custom_components"/domain
for f in root.rglob("*.py"):ast.parse(f.read_text(encoding="utf-8"),filename=str(f))
for f in root.rglob("*.json"):json.loads(f.read_text(encoding="utf-8"))
m=json.loads((component/"manifest.json").read_text())
for k in ("domain","name","documentation","issue_tracker","codeowners","version","config_flow","iot_class"):assert k in m,k
assert m["domain"]==domain and m["codeowners"] and m["iot_class"]=="cloud_polling"
assert json.loads((root/"hacs.json").read_text())["country"]=="CH"
for name in ("icon.png","dark_icon.png"):
 data=(component/"brand"/name).read_bytes()
 assert data[:8]==b"\x89PNG\r\n\x1a\n" and struct.unpack(">II",data[16:24])==(256,256)
def keys(o,prefix=""):
 out=set()
 for k,v in o.items():
  n=f"{prefix}.{k}";out.add(n)
  if isinstance(v,dict):out.update(keys(v,n))
 return out
base=keys(json.loads((component/"translations/en.json").read_text()))
for lang in ("de","fr","it"):assert keys(json.loads((component/f"translations/{lang}.json").read_text()))==base
print("PASS: repository structure, JSON, Python syntax, manifest, translations, PNG assets")

for filename in ("README.md", "TESTING.md", "LICENSE", "CHANGELOG.md"):
 assert (root / filename).is_file(), filename
assert list(m) == ["domain", "name"] + sorted(k for k in m if k not in ("domain", "name"))

assert (root / "assets/banner.png").is_file()
