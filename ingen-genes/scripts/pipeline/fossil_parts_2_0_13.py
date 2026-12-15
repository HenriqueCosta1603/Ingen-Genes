"""2.0.13: writes data/ingen_genes/fossil_parts/<species>.json (which body parts each species has).

weight  = relative chance of finding that part (higher = more common)
quality = shift of the fossil's quality for that part (omitted = the part's default in BodyPart.java)

Run:  py -3 scripts/pipeline/fossil_parts_2_0_13.py
"""
import json
import os

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "common", "src", "main", "resources",
                    "data", "ingen_genes", "fossil_parts")

# Base weights shared by every species; each species then removes or tweaks parts.
BASE = {"skull": 1, "jaw": 2, "tooth": 6, "spine": 5, "ribcage": 2, "pelvis": 2, "tail": 4,
        "forelimb": 3, "hindlimb": 4, "claw": 3, "skin_feather": 2, "egg": 1}

SPECIES = {
    # theropods
    "velociraptor": {"claw": 5, "skin_feather": 3},                  # sickle claw; quill knobs on the ulna
    "deinonychus": {"claw": 5, "tooth": 7},                          # teeth common at Cloverly
    "gallimimus": {"tooth": None, "hindlimb": 6, "skin_feather": 3},  # toothless beak, long legs
    "dilophosaurus": {"skull": 1, "tooth": 5},
    "tyrannosaurus": {"tooth": 8, "skull": 2, "forelimb": 1},       # shed teeth everywhere, tiny arms rarely found
    "spinosaurus": {"tooth": 8, "spine": 7, "hindlimb": 2, "pelvis": 1},  # conical teeth + sail spines (Kem Kem)
    "carnotaurus": {"skull": 2, "forelimb": 1, "skin_feather": 4},  # holotype has skin impressions
    "compsognathus": {"ribcage": 4, "skin_feather": 1},             # articulated Solnhofen skeleton
    "microraptor": {"skin_feather": 6, "ribcage": 3, "claw": 4},     # Jehol feathers
    # ornithischians
    "triceratops": {"skull": 4, "claw": None, "tooth": 4},          # skulls and horns are the classic find
    "stegosaurus": {"tail": 5, "claw": None, "tooth": 2, "spine": 6},  # thagomizer + plates on the back
    "ankylosaurus": {"tail": 5, "claw": None, "tooth": 2, "skin_feather": 3},  # tail club, osteoderms
    "parasaurolophus": {"skull": 3, "claw": None, "skin_feather": 3},  # crested skull, skin impressions
    "pachycephalosaurus": {"skull": 6, "claw": None, "tooth": 2, "ribcage": 1},  # dome is almost all that survives
    # sauropod
    "brachiosaurus": {"skull": 1, "jaw": 1, "tooth": 2, "spine": 7, "forelimb": 4, "claw": 1},
    # pterosaur
    "pteranodon": {"tooth": None, "skull": 3, "forelimb": 5, "hindlimb": 1, "tail": 1, "skin_feather": 1},
}

REGIONS_NOTE = "Fossil regions are set in FossilRegion.java; add \"regions\" here to put a species in more of them."


def main():
    os.makedirs(ROOT, exist_ok=True)
    for species, tweaks in SPECIES.items():
        parts = dict(BASE)
        for part, weight in tweaks.items():
            if weight is None:
                parts.pop(part, None)
            else:
                parts[part] = weight
        data = {"species": species, "parts": {p: {"weight": w} for p, w in parts.items()}}
        with open(os.path.join(ROOT, species + ".json"), "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
            f.write("\n")
    print("wrote", len(SPECIES), "species to", os.path.normpath(ROOT))


if __name__ == "__main__":
    main()
