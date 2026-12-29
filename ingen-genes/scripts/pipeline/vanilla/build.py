"""python3 build.py : paints every coat and writes it where the game looks for its own (assets/minecraft wins over the vanilla picture; a resource pack of the player still wins over ours)."""
import os, importlib
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../common/src/main/resources/assets/minecraft/textures/entity/')
ANIMALS = ('cow', 'sheep', 'wolf', 'horse')
if __name__ == '__main__':
    n = 0
    for a in ANIMALS:
        for k, im in importlib.import_module(a).files().items():
            p = OUT + k + '.png'; os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p, optimize=True); n += 1
    print(n, 'pictures')
