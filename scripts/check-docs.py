"""Check repository-local Markdown links and parse the bundled diagrams."""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

root = Path(__file__).resolve().parents[1]
errors = []
for document in (root / "README.md", *sorted((root / "docs").glob("*.md")), root / "examples" / "README.md"):
    if not document.is_file():
        errors.append(f"{document.name}: missing document")
        continue
    for target in re.findall(r"\]\(([^ )]+)\)", document.read_text(encoding="utf-8")):
        path = unquote(target.split("#", 1)[0])
        if path and ":" not in path and not (document.parent / path).exists():
            errors.append(f"{document.relative_to(root)}: missing {path}")
for diagram in sorted((root / "assets").glob("*.svg")):
    try:
        svg = ET.parse(diagram).getroot()
        if not svg.findtext("{http://www.w3.org/2000/svg}title"):
            errors.append(f"{diagram.name}: missing title")
    except ET.ParseError as exc:
        errors.append(f"{diagram.name}: {exc}")
if errors:
    sys.exit("\n".join(errors))
print("Documentation links and SVGs passed.")
