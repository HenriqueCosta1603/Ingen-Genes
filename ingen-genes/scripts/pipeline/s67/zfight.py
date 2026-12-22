import importlib, sys
from kit67 import *
print(sys.argv[1], [(a.key, b.key, round(float(s), 1)) for a, b, s in coplanar(importlib.import_module(sys.argv[1]).fit()[0])])
