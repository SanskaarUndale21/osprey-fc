#!/usr/bin/env python3
"""Every link and picture in the documents must exist, and every course picture must be used."""
import glob
import os
import re
import sys

bad, used = [], set()
for doc in glob.glob("**/*.md", recursive=True):
    text = open(doc, encoding="utf8").read()
    for link in re.findall(r"\]\(([^)]+)\)", text):
        path, _, anchor = link.partition("#")
        if link.startswith("http") or not path:
            continue
        full = os.path.normpath(os.path.join(os.path.dirname(doc), path))
        used.add(full)
        if not os.path.exists(full):
            bad.append(f"{doc}: {link}")
        elif anchor:
            heads = [re.sub(r"[^a-z0-9 -]", "", h.lower()).replace(" ", "-") for h in re.findall(r"^#+ (.+)$", open(full, encoding="utf8").read(), re.M)]
            if anchor not in heads:
                bad.append(f"{doc}: no heading {link}")
bad += [f"unused picture: {p}" for p in glob.glob("learn/**/images/*", recursive=True) if p not in used]
print("  [FAIL] documents " + "; ".join(bad) if bad else f"  [ OK ] documents: {len(used)} links and pictures found")
sys.exit(bool(bad))
