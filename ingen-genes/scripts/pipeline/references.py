#!/usr/bin/env python3
"""InGen Genes 2.0.14 - per-species reference folder: references/<species>/
  * notes.md      anatomy + integument notes used for the 2.0.14 model/texture pass (what the fossils say)
  * palette.png   swatches of the painter palette for every variant (forest/desert/arctic) and sex
  * texture_male_forest_x8.png  the generated texture enlarged 8x (nearest), for review
Reference images from an image generator can be dropped in the same folder later.
Run:  py -3 scripts/pipeline/references.py [species ...]"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import paint as P      # noqa: E402
import species as S    # noqa: E402

ROOT = HERE.parent.parent
REF = ROOT / "references"
KEYS = ("dorsal", "flank", "belly", "dark", "accent", "keratin", "feather", "eye")

NOTES = {
    "velociraptor": "Velociraptor mongoliensis (Late Cretaceous, Mongolia). ~2 m long, ~0.5-0.6 m at the hip. "
                    "Quill knobs on the ulna => wing feathers on the arms; body, tail and arms feathered, lower legs "
                    "and feet scaly (bird-like). Long low snout, stiff tail (ossified tendons), retracted sickle claw "
                    "on toe II. Colour unknown: brown/tan with barring is a ground-bird pattern, not a fact.",
    "deinonychus": "Deinonychus antirrhopus (Early Cretaceous, North America). ~3.4 m long, ~0.9-1.1 m at the hip. "
                   "Close relative of Velociraptor, so feathered the same way (wing feathers, feathered tail and "
                   "thighs, scaly feet). Large sickle claw on toe II, deeper skull, tail stiffened by long rods.",
    "gallimimus": "Gallimimus bullatus (Late Cretaceous, Mongolia). ~6 m long, ~1.9-2 m at the hip. Ornithomimid: "
                  "toothless keratin beak, small head with big eyes, long S-shaped neck, very long shins and "
                  "metatarsals (runner), tail about half the length. Ornithomimus fossils from Alberta show "
                  "feathers on body and arms (wing-like on adults) and bare lower legs.",
    "dilophosaurus": "Dilophosaurus wetherilli (Early Jurassic, Arizona). ~7 m long, ~2 m at the hip. Two thin, "
                     "parallel, arched crests of bone along the top of the snout and skull. No neck frill and no "
                     "venom spit (film inventions). Slender snout with a notch behind the front teeth, long arms "
                     "with four fingers. Scaly skin assumed (no skin impressions).",
    "tyrannosaurus": "Tyrannosaurus rex (Late Cretaceous, North America). ~12.3 m long, ~3.7-4 m at the hip. "
                     "Massive deep skull with forward-facing eyes, bony bosses over the eyes, tiny two-fingered "
                     "arms, thick tail base. Skin impressions (neck, hip, tail) show small pebbly scales: adult "
                     "drawn scaly, no feather coat.",
    "spinosaurus": "Spinosaurus aegyptiacus (Late Cretaceous, North Africa). ~14-15 m long. Long low crocodile-"
                   "like snout with conical teeth, tall sail of neural spines over the back, short hind legs, "
                   "tall paddle-shaped tail with high neural spines and chevrons (2020 Kem Kem specimen): a "
                   "semi-aquatic hunter of large fish.",
    "triceratops": "Triceratops horridus (Late Cretaceous, North America). ~9 m long, ~3 m tall. Two long brow "
                   "horns (~1 m) pointing forward, short nose horn, solid frill rimmed with epoccipital knobs "
                   "rising behind the head, toothless beak in front of cheek teeth. Skin impressions show large "
                   "polygonal scales up to 10 cm.",
    "brachiosaurus": "Brachiosaurus altithorax (Late Jurassic, North America; Giraffatitan is the African "
                     "relative). ~22 m long, ~12 m tall with the neck raised. Front legs longer than hind legs, "
                     "sloping back, neck held up at ~50 deg, small head with an arched nasal crest, relatively "
                     "short tail for a sauropod. Columnar elephant-like feet. Scaly.",
    "stegosaurus": "Stegosaurus stenops (Late Jurassic, North America). ~9 m long, ~4 m to the top of the plates. "
                   "Two alternating rows of 17 thin keratin-covered bone plates, four tail spikes (thagomizer), "
                   "short front legs so the head is held low, tiny head with a beak. Skin with small polygonal "
                   "scales; plates probably colourful (display).",
    "ankylosaurus": "Ankylosaurus magniventris (Late Cretaceous, North America). ~7 m long, ~1.7 m tall, ~1.5 m "
                    "wide. Low wide body covered by osteoderm rows, horn-like squamosal and quadratojugal horns at "
                    "the back of the skull, stiff tail ending in a two-lobed bony club (~60 cm wide).",
    "pteranodon": "Pteranodon longiceps (Late Cretaceous, North America). Wingspan ~6-7 m, ~1.8 m tall on the "
                  "ground. Toothless pointed beak, swept-back crest (bigger in males), membrane wing on the "
                  "fourth finger. On the ground it walked on all fours with the wing finger folded back, "
                  "covered in short pycnofibres (hair-like fuzz).",
    "carnotaurus": "Carnotaurus sastrei (Late Cretaceous, Argentina). ~8 m long, ~3 m tall. Short deep skull with "
                   "two thick horns over the eyes pointing sideways, tiny arms with a stiff stubby forearm, long "
                   "legs. Skin impressions show small scales with rows of larger conical feature scales along the "
                   "flanks.",
    "parasaurolophus": "Parasaurolophus walkeri (Late Cretaceous, North America). ~9.5 m long. Hadrosaur: duck "
                       "bill, long hollow tube crest (~1.8 m) swept back from the snout, walked on four legs and "
                       "ran on two. Hadrosaur skin impressions show small tuberculate scales.",
    "pachycephalosaurus": "Pachycephalosaurus wyomingensis (Late Cretaceous, North America). ~4.5 m long, ~1.8 m "
                          "tall. Thick bony dome (up to 25 cm) ringed by knobs and small spikes at the back of the "
                          "skull, small leaf-shaped teeth behind a beak, bipedal.",
    "compsognathus": "Compsognathus longipes (Late Jurassic, Germany/France). ~1 m long, chicken-sized. Long "
                     "tail, two-fingered hands. Close relative Sinosauropteryx shows a coat of short filaments "
                     "(proto-feathers) and a banded tail (reddish brown and white rings).",
    "microraptor": "Microraptor gui (Early Cretaceous, China). ~0.8 m long. Four wings: long flight feathers on "
                   "the arms and on the legs, tail fan. Melanosomes show glossy iridescent black plumage like a "
                   "crow or starling (blue-black sheen).",
}


def palette_sheet(sid):
    sw = 28
    img = Image.new("RGB", (sw * len(KEYS) + 120, sw * 6 + 20), (240, 240, 240))
    d = ImageDraw.Draw(img)
    for i, k in enumerate(KEYS):
        d.text((120 + i * sw + 2, 2), k[:4], fill=(20, 20, 20))
    row = 0
    for variant in ("forest", "desert", "arctic"):
        for male in (True, False):
            p = P.palette_for(sid, variant, male)
            d.text((4, 20 + row * sw + 8), f"{variant} {'M' if male else 'F'}", fill=(20, 20, 20))
            for i, k in enumerate(KEYS):
                d.rectangle([120 + i * sw, 20 + row * sw, 120 + i * sw + sw - 2, 20 + row * sw + sw - 2],
                            fill=tuple(p.get(k, (0, 0, 0))))
            row += 1
    return img


def main(only):
    fns = {f.__name__: f for f in S.ALL}
    for sid in (only or fns):
        out = REF / sid
        out.mkdir(parents=True, exist_ok=True)
        (out / "notes.md").write_text(f"# {sid}\n\n{NOTES.get(sid, '(no notes yet)')}\n", encoding="utf-8")
        palette_sheet(sid).save(out / "palette.png")
        m = fns[sid]().finalize()
        tex = P.Painter(sid, "forest", True).paint(m)
        tex.resize((tex.width * 8, tex.height * 8), Image.NEAREST).save(out / "texture_male_forest_x8.png")
        print("references:", out)


if __name__ == "__main__":
    main(sys.argv[1:])
