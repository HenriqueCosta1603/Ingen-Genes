"""Writes the shapes and the coats of the game's own animals into the mod: python3 build.py [cow sheep wolf horse]"""
import sys, os, importlib
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../common/src/main/resources/assets/ingen_genes/textures/entity/vanilla/')
GEOS = dict(cow='G', sheep='G W', wolf='G C A', horse='G D M A')
for n in sys.argv[1:] or GEOS:
    m = importlib.import_module(n)
    for g in GEOS[n].split(): getattr(m, g).save()
    for k, im in m.files().items(): p = OUT + k + '.png'; os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p, optimize=True)
