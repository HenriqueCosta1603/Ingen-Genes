"""InGen Genes 2.0.19 - simple cube models (2.0.11 rigs, no sculpt / HD pass yet) for:
  * 6 new dinosaurs: allosaurus, baryonyx, oviraptor, iguanodon, diplodocus, dimorphodon
  * 6 living gene-donor animals: ostrich, crocodile, komodo_dragon, giant_tortoise, owl, gecko
Real heights (target_h) in blocks, 1 block = 1 m. Every model gets the usual 6 textures
(male/female x forest/desert/arctic) from paint.py, so sex and regional race show on all of them.
Imported at the end of species.py (after the rigs are defined)."""
from model_dsl import C
from species import biped, quad, feather_coat


# ------------------------------------------------------------------ dinosaurs
def allosaurus():
    # Late Jurassic Morrison Fm. apex predator: lighter than T. rex, long low skull with a small horn in front
    # of each eye and a ridge along the snout, three-fingered arms with big claws.
    def head_extra():
        return [C("lacrimal", (2, 2, 3), (-4.5, 4.5, 4), "horn"), C("lacrimal", (2, 2, 3), (2.5, 4.5, 4), "horn", True),
                C("nasalridge", (2, 1, 8), (-1, 4.5, 8), "horn")]
    return biped("allosaurus", 3.0, 1.2, dict(
        leg=dict(thigh=(10, 7, 8), shin=(10, 5, 6), foot=(8, 4, 4), toe=(6, 6, 3), ang=(30, -40, 10), x=4.5),
        body=(11, 13, 24), body_up=4, body_pitch=0,
        neck=[(6, 8, 9, 26), (6, 7, 8, 10)],
        head=dict(skull=(8, 9, 10), snout=(6, 7, 10), jaw=(6, 2, 17), snout_drop=0.3, extra=head_extra()), head_up=-8,
        tail=[(12, 10, 11, 3), (12, 8, 8, 1), (11, 5, 6, -2), (10, 3, 4, -4)],
        arm=dict(upper=(4, 2, 2), fore=(4, 2, 2), claw=(2, 4, 1), pitch=40, bend=-50)))


def baryonyx():
    # Spinosaurid from the Wessex / Weald Clay: crocodile-like snout, low ridge instead of a sail, a huge
    # thumb claw ("heavy claw") for catching fish.
    def extras(m):
        m.add("ridge", "body", (0, 6.5, 0), (0, 0, 0),
              [C("ridge", (1, 3, 18), (-0.5, 0, -9), "sail")])
        for side, sx in (("l", 1), ("r", -1)):
            m.add(f"{side}_bigclaw", f"{side}_hand", (0, -2, 0), (-30, 0, 0),
                  [C("bigclaw", (1, 2, 5), (-0.5, -1, 0), "claw", sx < 0)])
    return biped("baryonyx", 2.6, 1.1, dict(
        leg=dict(thigh=(9, 6, 7), shin=(8, 5, 5), foot=(7, 4, 4), toe=(6, 6, 3), ang=(30, -40, 10), x=4),
        body=(10, 12, 24), body_up=4, body_pitch=-4,
        neck=[(6, 6, 7, 22), (6, 5, 6, 8)],
        head=dict(skull=(6, 6, 7), snout=(4, 4, 14), jaw=(4, 2, 19), snout_drop=0.2), head_up=-6,
        tail=[(12, 8, 9, 3), (11, 6, 7, 1), (10, 4, 5, -2), (9, 3, 3, -4)],
        arm=dict(upper=(5, 3, 3), fore=(5, 3, 3), claw=(2, 3, 1), pitch=40, bend=-50),
        extras=extras))


def oviraptor():
    # Djadokhta Fm. (Gobi): short toothless beak with a tall crest, fully feathered, brooded its eggs like a bird.
    tail = [(5, 4, 4, 8), (5, 3, 3, 4), (5, 2, 2, 0)]
    neck = [(4, 3, 3, 40), (4, 3, 3, 20)]

    def head_extra():
        return [C("crest", (1, 5, 5), (-0.5, 2, 2), "crest")]

    def extras(m):
        feather_coat(m, 6, 7, 10, tail, neck, plume=1.3)
        m.add("tail_fan", "tail_3", (0, 0, -5), (0, 0, 0), [C("tailfan", (9, 1, 5), (-4.5, -0.5, -5), "feather")])
    return biped("oviraptor", 0.9, 0.5, dict(
        leg=dict(thigh=(7, 3, 4), shin=(7, 3, 3), foot=(6, 2, 2), toe=(4, 3, 2), ang=(36, -46, 8), x=2.5),
        body=(6, 7, 10), body_up=3, body_pitch=2,
        neck=neck,
        head=dict(skull=(4, 5, 5), snout=(3, 4, 3), jaw=(3, 2, 5), snout_drop=0.4, extra=head_extra()), head_up=-4,
        tail=tail,
        arm=dict(upper=(3, 2, 2), fore=(3, 2, 2), claw=(1, 3, 1), feather=(1, 4, 6), pitch=50, bend=-55),
        extras=extras))


def iguanodon():
    # Early Cretaceous ornithopod (Bernissart, Wealden): heavy body, walks on four legs, conical thumb spike,
    # toothless beak in front of the cheek teeth.
    def extras(m):
        for side, sx in (("l", 1), ("r", -1)):
            if f"f{side}_lower" in m.parts:
                m.add(f"{side}_thumbspike", f"f{side}_lower", (sx * 2, -5, 1), (-60, 0, 0),
                      [C("thumbspike", (1, 1, 4), (-0.5, -0.5, 0), "claw", sx < 0)])
        m.add("beak", "head", (0, -2, 11), (0, 0, 0), [C("beak", (4, 3, 3), (-2, 0, -1), "beak")])
    return quad("iguanodon", 3.2, 1.2, dict(
        body=(13, 15, 26),
        front=dict(upper=(8, 5, 5), lower=(7, 4, 4), foot=(5, 2, 5), ang=(8, -4), x=4.5, z=9),
        rear=dict(upper=(11, 8, 9), lower=(9, 6, 7), foot=(8, 3, 8), ang=(24, -30), x=5, z=-8),
        neck=[(6, 7, 8, 18), (6, 6, 7, 6)],
        head=dict(skull=(6, 7, 9), snout=(5, 4, 6), jaw=(4, 1, 11), snout_drop=0.5), head_up=-8,
        tail=[(11, 9, 11, 4), (11, 7, 9, 1), (10, 5, 6, -2), (9, 3, 4, -4)],
        neck_up=0.25, extras=extras))


def diplodocus():
    # Morrison Fm. sauropod: very long horizontal neck and whip tail, low hips, peg teeth in a long low head.
    return quad("diplodocus", 5.0, 1.8, dict(
        body=(18, 18, 30),
        front=dict(upper=(14, 8, 8), lower=(12, 7, 7), foot=(8, 3, 8), ang=(2, -2), x=6, z=10),
        rear=dict(upper=(17, 9, 9), lower=(14, 8, 8), foot=(9, 3, 9), ang=(6, -8), x=6, z=-10),
        neck=[(14, 9, 10, 10), (14, 8, 8, 12), (13, 7, 7, 12), (12, 5, 6, 10), (11, 4, 5, 6)],
        head=dict(skull=(5, 5, 7), snout=(4, 3, 7), jaw=(4, 1, 10), snout_drop=0.3), head_up=-8,
        tail=[(14, 10, 11, 8), (14, 8, 9, 4), (14, 6, 6, 0), (13, 4, 4, -2), (12, 2, 3, -3), (11, 1, 2, -3)],
        neck_up=0.25))


def dimorphodon():
    # Early Jurassic pterosaur (Lyme Regis): short wings, big deep head with two kinds of teeth, long stiff tail
    # with a small vane. Wing bones named wing_<side>_1/2 so the exporter animates it like the pteranodon.
    from model_dsl import Model, centered
    m = Model("dimorphodon", 0.6, 0.4)
    body_y = 8.3
    m.add("body", None, (0, body_y, 0), (-8, 0, 0), [C("body", (4, 4, 7), centered((4, 4, 7)), "torso")])
    m.add("neck", "body", (0, 1, 3), (-30, 0, 0), [C("neck", (2, 2, 3), (-1, -1, -1), "neck")])
    m.add("head", "neck", (0, 0, 3), (25, 0, 0),
          [C("skull", (3, 4, 4), (-1.5, -2, -1), "head"),
           C("upperbeak", (2, 3, 4), (-1, -1.5, 3), "snout")])
    m.add("jaw", "head", (0, -1.5, 1), (0, 0, 0), [C("lowerbeak", (2, 1, 6), (-1, -1, 0), "jaw")])
    m.add("tail", "body", (0, 0, -3.5), (8, 0, 0),
          [C("tail", (1, 1, 9), (-0.5, -0.5, -9), "tail"), C("tailvane", (1, 3, 2), (-0.5, -1, -11), "wing_membrane")])
    for side, sx in (("l", 1), ("r", -1)):
        mir = sx < 0
        x0 = 0 if sx > 0 else -7
        m.add(f"wing_{side}_1", "body", (sx * 2, 1, 1.5), (0, 0, 0),
              [C("w1_bone", (7, 1, 1), (x0, -0.5, -0.5), "wing_bone", mir),
               C("w1_mem", (7, 1, 5), (x0, -0.5, -5), "wing_membrane", mir)])
        x1 = 0 if sx > 0 else -8
        m.add(f"wing_{side}_2", f"wing_{side}_1", (sx * 7, 0, 0), (0, 0, 0),
              [C("w2_bone", (8, 1, 1), (x1, -0.5, -0.5), "wing_bone", mir),
               C("w2_mem", (8, 1, 3), (x1, -0.5, -3), "wing_membrane", mir)])
        m.add(f"{side}_leg", "body", (sx * 1.5, -2, -2), (10, 0, 0),
              [C("leg", (1, 5, 1), (-0.5, -5, -0.5), "shin", mir)])
        m.add(f"{side}_leg_foot", f"{side}_leg", (0, -5, 0), (-10, 0, 0),
              [C("lfoot", (2, 1, 2), (-1, -1, -0.5), "toe", mir)])
    return m


# ------------------------------------------------------------------ living gene donors
def ostrich():
    # Largest living bird (theropod): long bare neck, plumed body and wing fans, two-toed feet.
    tail = [(3, 5, 4, 20)]
    neck = [(5, 2, 2, 60), (5, 2, 2, 80), (5, 2, 2, 85)]

    def extras(m):
        m.add("plumage", "body", (0, 0, 0), (0, 0, 0),
              [C("plumage", (11, 9, 13), (-5.5, -3.5, -6.5), "feather")])
        m.add("tailplume", "tail_1", (0, 1, -2), (-20, 0, 0), [C("tailplume", (6, 4, 4), (-3, -1, -4), "feather")])
    return biped("ostrich", 2.5, 0.6, dict(
        leg=dict(thigh=(7, 4, 5), shin=(12, 2, 2), foot=(10, 2, 2), toe=(4, 3, 2), ang=(20, -30, 8), x=2.5),
        body=(9, 8, 12), body_up=3, body_pitch=-6,
        neck=neck,
        head=dict(skull=(3, 3, 3), snout=(2, 1, 3), jaw=(2, 1, 4), snout_drop=0.5), head_up=-20,
        tail=tail,
        arm=dict(upper=(3, 2, 2), fore=(3, 1, 1), claw=(1, 1, 1), feather=(1, 6, 7), pitch=70, bend=-80, out=0),
        extras=extras))


def crocodile():
    # Nile crocodile: low sprawling body, armoured back (osteoderm rows), long flat snout, tall tail crests.
    def extras(m):
        rows = [C("osteo", (2, 1, 2), (x, 0, z), "armor") for x in (-4, -1, 2) for z in (8, 4, 0, -4, -8)]
        m.add("osteoderms", "body", (0, 3, 0), (0, 0, 0), rows)
        m.add("tailcrest", "tail_1", (0, 2, 0), (0, 0, 0),
              [C("tailcrest", (3, 2, 10), (-1.5, 0, -10), "armor")])
    return quad("crocodile", 0.6, 0.9, dict(
        body=(12, 6, 22),
        front=dict(upper=(3, 3, 3), lower=(3, 3, 3), foot=(4, 1, 5), ang=(30, -20), x=6, z=7),
        rear=dict(upper=(4, 3, 3), lower=(3, 3, 3), foot=(5, 1, 6), ang=(30, -20), x=6, z=-7),
        neck=[(3, 8, 5, 0)],
        head=dict(skull=(7, 4, 6), snout=(5, 3, 14), jaw=(5, 1, 19), snout_drop=0.4), head_up=-2,
        tail=[(10, 8, 6, 0), (10, 6, 5, 0), (9, 4, 4, 0), (8, 2, 3, 0)],
        neck_up=0.0, extras=extras))


def komodo_dragon():
    # Largest living lizard: heavy body on bowed legs, long neck and muscular tail, forked tongue.
    def extras(m):
        m.add("tongue", "jaw", (0, 0, 9), (0, 0, 0), [C("tongue", (2, 1, 3), (-1, 0, 0), "mouth")])
    return quad("komodo_dragon", 0.6, 0.8, dict(
        body=(10, 6, 18),
        front=dict(upper=(4, 3, 3), lower=(4, 3, 3), foot=(4, 1, 4), ang=(25, -15), x=5, z=6),
        rear=dict(upper=(4, 3, 3), lower=(4, 3, 3), foot=(5, 1, 5), ang=(25, -15), x=5, z=-6),
        neck=[(5, 5, 5, 6)],
        head=dict(skull=(5, 4, 5), snout=(4, 3, 6), jaw=(4, 1, 9), snout_drop=0.4), head_up=-6,
        tail=[(9, 6, 5, 0), (9, 4, 4, 0), (8, 3, 3, 0), (8, 2, 2, 0)],
        neck_up=0.2, extras=extras))


def giant_tortoise():
    # Galapagos / Aldabra giant tortoise: domed shell, stocky elephant-like legs, long neck, toothless beak.
    def extras(m):
        m.add("shell", "body", (0, 2, 0), (0, 0, 0),
              [C("shell", (16, 7, 18), (-8, 0, -9), "armor"), C("shelltop", (12, 3, 14), (-6, 7, -7), "armor"),
               C("plastron", (14, 2, 16), (-7, -6, -8), "armor")])
    return quad("giant_tortoise", 0.8, 0.8, dict(
        body=(13, 8, 15),
        front=dict(upper=(4, 4, 4), lower=(3, 4, 4), foot=(4, 1, 4), ang=(10, -6), x=6, z=5),
        rear=dict(upper=(4, 4, 4), lower=(3, 4, 4), foot=(4, 1, 4), ang=(10, -6), x=6, z=-5),
        neck=[(4, 3, 3, 20), (3, 3, 3, 10)],
        head=dict(skull=(4, 4, 4), snout=(3, 2, 2), jaw=(3, 1, 3), snout_drop=0.4), head_up=-8,
        tail=[(3, 2, 2, -10)],
        neck_up=0.1, extras=extras))


def owl():
    # Great horned owl: big round head with ear tufts and forward eyes, folded wings, feathered legs.
    tail = [(3, 4, 1, -30)]

    def head_extra():
        return [C("eartuft", (1, 2, 1), (-2.5, 2, 0), "feather"), C("eartuft", (1, 2, 1), (1.5, 2, 0), "feather", True),
                C("facedisc", (5, 4, 1), (-2.5, -2, 3.5), "feather")]

    def extras(m):
        for side, sx in (("l", 1), ("r", -1)):
            m.add(f"{side}_foldedwing", "body", (sx * 3, 1, 0), (10, 0, 0),
                  [C("foldedwing", (1, 6, 7), (-0.5, -5, -4), "feather", sx < 0)])
    return biped("owl", 0.5, 0.35, dict(
        leg=dict(thigh=(2, 2, 2), shin=(2, 2, 2), foot=(2, 1, 1), toe=(2, 2, 1), ang=(10, -10, 0), x=1.5),
        body=(6, 8, 6), body_up=3, body_pitch=-60,
        neck=[(1, 4, 4, 0)],
        head=dict(skull=(5, 5, 5), snout=(1, 2, 1), jaw=(1, 1, 1), snout_drop=0.5, extra=head_extra()), head_up=0,
        tail=tail,
        arm=None,
        extras=extras))


def gecko():
    # Tokay gecko: flat head with big eyes, sprawling legs with toe pads, thick tail that regrows when lost.
    return quad("gecko", 0.15, 0.3, dict(
        body=(4, 2, 7),
        front=dict(upper=(2, 1, 1), lower=(2, 1, 1), foot=(2, 1, 2), ang=(35, -25), x=2.5, z=2.5),
        rear=dict(upper=(2, 1, 1), lower=(2, 1, 1), foot=(2, 1, 2), ang=(35, -25), x=2.5, z=-2.5),
        neck=[(1, 3, 2, 0)],
        head=dict(skull=(4, 2, 3), snout=(3, 2, 2), jaw=(3, 1, 4), snout_drop=0.3), head_up=-4,
        tail=[(3, 2, 2, 0), (3, 2, 1, 0), (3, 1, 1, 0)],
        neck_up=0.0))


NEW_DINOS = [allosaurus, baryonyx, oviraptor, iguanodon, diplodocus, dimorphodon]
NEW_ANIMALS = [ostrich, crocodile, komodo_dragon, giant_tortoise, owl, gecko]
NEW_2_0_19 = NEW_DINOS + NEW_ANIMALS

REAL_LENGTH = {"allosaurus": 9.5, "baryonyx": 9.0, "oviraptor": 1.8, "iguanodon": 10.0, "diplodocus": 26.0,
               "dimorphodon": None, "ostrich": 2.0, "crocodile": 4.5, "komodo_dragon": 2.6,
               "giant_tortoise": 1.3, "owl": None, "gecko": 0.35}
