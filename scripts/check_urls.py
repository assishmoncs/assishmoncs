import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET


def check_local_assets(readme_path="README.md"):
    with open(readme_path, "r", encoding="utf-8") as f:
        text = f.read()

    local_refs = sorted(set(re.findall(r"(?:\./)?(assets/[a-zA-Z0-9._-]+\.svg)", text)))
    errors = 0
    print(f"Checking {len(local_refs)} local SVG assets referenced in {readme_path}...")
    for path in local_refs:
        if not os.path.exists(path):
            print(f"  MISSING: {path}")
            errors += 1
            continue
        try:
            ET.parse(path)
            print(f"  OK (valid SVG): {path}")
        except ET.ParseError as exc:
            print(f"  INVALID XML ({exc}): {path}")
            errors += 1
    return errors


def check_remote_urls():
    urls = [
        "https://raw.githubusercontent.com/assishmoncs/assishmoncs/output/github-contribution-grid-snake-dark.svg",
        "https://raw.githubusercontent.com/assishmoncs/assishmoncs/output/github-contribution-grid-snake.svg",
        "https://leetcard.jacoblin.cool/assishmoncs?theme=dark&font=Inter",
        "https://leetcard.jacoblin.cool/assishmoncs?theme=light&font=Inter",
        "https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=24&duration=2500&pause=1000&color=58A6FF&center=true&vCenter=true&width=640&lines=Hi+there%2C+I%27m+Assish+%F0%9F%91%8B",
        "https://komarev.com/ghpvc/?username=assishmoncs&label=Profile%20Views&color=58a6ff&style=flat-square",
        "https://skillicons.dev/icons?i=c,cpp,python,java,js,ts,kotlin,go&theme=dark",
    ]
    print(f"\nChecking {len(urls)} external widget URLs...")
    errors = 0
    for u in urls:
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                print(f"  OK ({resp.status}): {u[:72]}")
        except Exception as e:
            print(f"  WARN ({e}): {u[:72]}")
            errors += 1
    return errors


if __name__ == "__main__":
    local_errs = check_local_assets()
    if "--local-only" not in sys.argv:
        check_remote_urls()
    sys.exit(1 if local_errs else 0)
