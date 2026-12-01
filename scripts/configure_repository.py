"""Update GitHub owner and URLs before publication (no network required)."""
import argparse,json,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("owner",help="Your GitHub username/organization")
p.add_argument("--repo",default="hass-raiffeisen-mortgage-rates")
p.add_argument("--codeowner",help="GitHub user/team; defaults to owner")
a=p.parse_args()
if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}",a.owner):p.error("Invalid GitHub owner")
if not re.fullmatch(r"[A-Za-z0-9_.-]+",a.repo):p.error("Invalid repository name")
owner=(a.codeowner or a.owner).lstrip("@")
if not re.fullmatch(r"[A-Za-z0-9-]+(?:/[A-Za-z0-9_-]+)?",owner):p.error("Invalid codeowner")
f=root/"custom_components/raiffeisen_mortgage_rates/manifest.json"
m=json.loads(f.read_text());old=m["documentation"];new=f"https://github.com/{a.owner}/{a.repo}"
m.update(documentation=new,issue_tracker=new+"/issues",codeowners=["@"+owner])
f.write_text(json.dumps(m,indent=2)+"\n")
for filename in ("README.md","PUBLISHING.md"):
 f=root/filename;f.write_text(f.read_text(encoding="utf-8").replace(old,new),encoding="utf-8")
print("Configured:",new)
