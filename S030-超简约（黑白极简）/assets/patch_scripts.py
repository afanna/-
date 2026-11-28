# -*- coding: utf-8 -*-
import os
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for rel in ("lock/base/script.json", "home/base/script.json"):
    p = os.path.join(BASE, rel)
    s = open(p, encoding="utf-8").read()
    s = s.replace('"w": "#w"', '"w": "720"').replace('"h": "#h"', '"h": "1560"')
    s = s.replace('"color": "#8B8B87"', '"color": "#43433E"')
    open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")