"""InGen Genes 2.0.17 - colours and pattern of every species, read by eye from the user's sheet
"Ficha de Referencia: Dinossauros Voxel" (main side view + front / back / top views of each panel).

Only the LOOK is taken from the sheet (which colour goes on the back, the flank, the belly, where the blotches,
bands and accents are); nothing is copied pixel by pixel. paint_hd.py paints these rules over the faces of the
model at 4 texture pixels per model pixel.

Keys
  back / flank / belly : countershading (dorsal -> lateral -> ventral)
  dark / light         : pattern colours (blotches, bands, feather bars)
  accent               : sail, frill, crest, plates ...      accent2: second accent (frill rings, plate centres)
  leg_lo / foot        : lower legs and feet;  claw, horn, beak : keratin
  belly_line           : girth (0 = ventral midline .. 1 = dorsal midline) where the light belly ends
  layers               : pattern layers, applied in order, each a dict:
       kind  blotch  -> 3D noise patches          (scale px, thr, color, gmin/gmax girth window)
             bands   -> transverse bands along the spine (period px, width 0..1, gmin, parts)
             stripes -> thin vertical stripes on the flank (period, width, gmin, gmax)
             spots   -> small round spots (scale, thr, color)
  skin   : "scales" (staggered cells with a light top / dark seam), "feathers" (overlapping rows), "smooth"
  feathered : body roles drawn with the feather rows
"""

C = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))       # noqa: E731

STYLE = {
    "velociraptor": dict(
        back=C("#2f2427"), flank=C("#4a3836"), belly=C("#d2bba9"), dark=C("#1b1416"), light=C("#d8c3b1"),
        accent=C("#8f5034"), accent2=C("#b9764c"), leg_lo=C("#3a302e"), foot=C("#231c1c"),
        head_top=C("#251c1f"), snout=C("#8a5236"), jaw=C("#c8ae98"), iris=(236, 150, 40), mouth=C("#7a2a26"),
        belly_line=0.36, skin="feathers", feathered=("torso", "neck", "tail", "thigh", "arm", "head"),
        layers=[dict(kind="blotch", scale=5.0, thr=0.58, color="accent", gmin=0.38, gmax=0.86),
                dict(kind="bands", period=6.5, width=0.42, gmin=0.42, parts=("tail",), color="accent2"),
                dict(kind="blotch", scale=3.0, thr=0.66, color="light", gmin=0.3, gmax=0.62)],
        plume=dict(base="flank", bars="light", tip="light")),
    "deinonychus": dict(
        back=C("#4a2420"), flank=C("#6e3329"), belly=C("#d8bba0"), dark=C("#2a1515"), light=C("#e2c9ae"),
        accent=C("#a24c33"), accent2=C("#c27a52"), leg_lo=C("#3c2622"), foot=C("#241818"),
        head_top=C("#3a1c1a"), snout=C("#9a4a34"), jaw=C("#d0b298"), iris=(238, 160, 40), mouth=C("#7a2a26"),
        belly_line=0.34, skin="feathers", feathered=("torso", "neck", "tail", "thigh", "arm", "head"),
        layers=[dict(kind="blotch", scale=5.5, thr=0.57, color="accent", gmin=0.4, gmax=0.9),
                dict(kind="blotch", scale=4.0, thr=0.66, color="dark", gmin=0.5, gmax=1.01)],
        plume=dict(base="light", bars="accent", tip="light")),
    "gallimimus": dict(
        back=C("#7c5238"), flank=C("#b2845e"), belly=C("#e0c8a6"), dark=C("#4c3222"), light=C("#dcc09a"),
        accent=C("#946044"), accent2=C("#c89a70"), leg_lo=C("#8e6a4e"), foot=C("#3e2c22"),
        head_top=C("#6a4430"), snout=C("#a07454"), jaw=C("#dcc4a2"), iris=(214, 150, 40), mouth=C("#6a3a2a"),
        belly_line=0.36, skin="scales", feathered=("torso",),
        layers=[dict(kind="stripes", period=5.0, width=0.34, gmin=0.42, gmax=1.01, color="dark", wob=0.9),
                dict(kind="bands", period=6.0, width=0.45, gmin=0.45, parts=("tail", "neck"), color="dark")],
        plume=dict(base="flank", bars="dark", tip="light")),
    "dilophosaurus": dict(
        back=C("#2f3d29"), flank=C("#46573a"), belly=C("#d2b688"), dark=C("#1c2219"), light=C("#c6a26e"),
        accent=C("#b23c26"), accent2=C("#e0b444"), leg_lo=C("#3c4834"), foot=C("#20241c"),
        head_top=C("#2c3826"), snout=C("#4e5e3e"), jaw=C("#cdb184"), iris=(240, 190, 40), mouth=C("#8a2a24"),
        belly_line=0.37, skin="scales", feathered=(),
        layers=[dict(kind="blotch", scale=5.5, thr=0.6, color="light", gmin=0.3, gmax=0.8),
                dict(kind="blotch", scale=4.5, thr=0.62, color="dark", gmin=0.55, gmax=1.01)],
        crest=dict(base="accent", stripe="accent2")),
    "tyrannosaurus": dict(
        back=C("#6a4a34"), flank=C("#a37a58"), belly=C("#dcc6a8"), dark=C("#3a281c"), light=C("#d2b28c"),
        accent=C("#a26f4a"), accent2=C("#b88a62"), leg_lo=C("#6e5240"), foot=C("#2e221c"),
        head_top=C("#3e2c22"), snout=C("#7e5c44"), jaw=C("#d6c0a2"), iris=(236, 170, 40), mouth=C("#a8392f"),
        belly_line=0.38, skin="scales", feathered=(),
        layers=[dict(kind="blotch", scale=6.5, thr=0.55, color="dark", gmin=0.5, gmax=1.01),
                dict(kind="blotch", scale=5.0, thr=0.64, color="light", gmin=0.36, gmax=0.85),
                dict(kind="bands", period=7.0, width=0.4, gmin=0.5, parts=("tail",), color="dark")]),
    "spinosaurus": dict(
        back=C("#263840"), flank=C("#36505a"), belly=C("#ccaa7e"), dark=C("#18232a"), light=C("#c2a27a"),
        accent=C("#bd4a2e"), accent2=C("#7a2e24"), leg_lo=C("#2c3e48"), foot=C("#1a2228"),
        head_top=C("#223038"), snout=C("#3a5058"), jaw=C("#c8a67c"), iris=(238, 190, 40), mouth=C("#8a2e28"),
        belly_line=0.36, skin="scales", feathered=(),
        layers=[dict(kind="blotch", scale=5.5, thr=0.6, color="light", gmin=0.3, gmax=0.78),
                dict(kind="bands", period=6.5, width=0.38, gmin=0.5, parts=("tail",), color="dark")],
        sail=dict(top="accent", base="dark", rib="accent2")),
    "triceratops": dict(
        back=C("#3c2c2a"), flank=C("#5e4640"), belly=C("#c4a080"), dark=C("#251a1a"), light=C("#b08a6c"),
        accent=C("#8c4430"), accent2=C("#e2d2b8"), leg_lo=C("#4a3834"), foot=C("#2a201e"),
        head_top=C("#3a2a28"), snout=C("#5a4440"), jaw=C("#b4927a"), iris=(214, 150, 40), mouth=C("#5a2a24"),
        belly_line=0.32, skin="scales", feathered=(),
        layers=[dict(kind="blotch", scale=6.0, thr=0.57, color="light", gmin=0.3, gmax=0.8),
                dict(kind="blotch", scale=5.0, thr=0.63, color="dark", gmin=0.6, gmax=1.01)],
        frill=dict(base="accent", rim="dark", knob="accent2")),
    "brachiosaurus": dict(
        back=C("#4a5256"), flank=C("#66706a"), belly=C("#c09e78"), dark=C("#33383a"), light=C("#b89a74"),
        accent=C("#7a8478"), accent2=C("#a89474"), leg_lo=C("#5a605c"), foot=C("#34383a"),
        head_top=C("#454c50"), snout=C("#6a7270"), jaw=C("#b8a080"), iris=(200, 150, 50), mouth=C("#5a2e28"),
        belly_line=0.36, skin="scales", feathered=(),
        layers=[dict(kind="blotch", scale=6.0, thr=0.56, color="light", gmin=0.28, gmax=0.86),
                dict(kind="blotch", scale=5.0, thr=0.64, color="dark", gmin=0.6, gmax=1.01)]),
    "stegosaurus": dict(
        back=C("#3c4a2a"), flank=C("#5a6038"), belly=C("#cca97e"), dark=C("#262c1a"), light=C("#d2b68c"),
        accent=C("#cc5a26"), accent2=C("#e8a43c"), leg_lo=C("#4a4a32"), foot=C("#262619"),
        head_top=C("#36422a"), snout=C("#5a6238"), jaw=C("#c8a87c"), iris=(214, 150, 40), mouth=C("#5a2a24"),
        belly_line=0.36, skin="scales", feathered=(),
        layers=[dict(kind="blotch", scale=5.5, thr=0.57, color="light", gmin=0.28, gmax=0.82),
                dict(kind="blotch", scale=4.5, thr=0.63, color="dark", gmin=0.55, gmax=1.01)],
        plate=dict(base="accent", centre="accent2", edge=C("#8e2e1a"))),
    "ankylosaurus": dict(
        back=C("#2d2526"), flank=C("#403635"), belly=C("#c8ae96"), dark=C("#181314"), light=C("#cbb8a4"),
        accent=C("#6e6662"), accent2=C("#d8ccbc"), leg_lo=C("#3a3030"), foot=C("#1c1617"),
        head_top=C("#3c3434"), snout=C("#5a5250"), jaw=C("#b8a28c"), iris=(214, 150, 40), mouth=C("#4a2422"),
        belly_line=0.4, skin="scales", feathered=(),
        layers=[dict(kind="blotch", scale=5.0, thr=0.62, color="light", gmin=0.3, gmax=0.6),
                dict(kind="osteo", cell=4.0, knob=0.21, density=0.6, color="accent2", gmin=0.55, gmax=1.01)],
        scute=dict(base="flank", knob="accent2")),
    "pteranodon": dict(
        back=C("#5d3428"), flank=C("#8a5440"), belly=C("#cdb08e"), dark=C("#2c1f1d"), light=C("#dcc2a0"),
        accent=C("#b8482a"), accent2=C("#e6d0ae"), leg_lo=C("#3e2a24"), foot=C("#261a17"),
        head_top=C("#6a3a2c"), snout=C("#dcc39c"), jaw=C("#d8bc94"), iris=(236, 170, 40), mouth=C("#9a3024"),
        belly_line=0.42, skin="smooth", feathered=(),
        layers=[dict(kind="blotch", scale=4.0, thr=0.6, color="dark", gmin=0.5, gmax=1.01),
                dict(kind="blotch", scale=3.0, thr=0.66, color="light", gmin=0.3, gmax=0.6)],
        crest=dict(base="accent", stripe="accent2"),
        wing=dict(base="flank", band="light", edge="dark", lead="accent2", rust="accent")),
    "carnotaurus": dict(
        back=C("#562620"), flank=C("#86473a"), belly=C("#d0aa8e"), dark=C("#321918"), light=C("#b4806a"),
        accent=C("#9a5640"), accent2=C("#e0c8b4"), leg_lo=C("#6a3a30"), foot=C("#2e1a18"),
        head_top=C("#4a221e"), snout=C("#8a4a3c"), jaw=C("#d0ae94"), iris=(236, 170, 40), mouth=C("#a8392f"),
        belly_line=0.37, skin="scales", feathered=(),
        layers=[dict(kind="blotch", scale=5.5, thr=0.56, color="dark", gmin=0.5, gmax=1.01),
                dict(kind="blotch", scale=4.5, thr=0.64, color="light", gmin=0.36, gmax=0.8),
                dict(kind="bands", period=6.5, width=0.4, gmin=0.48, parts=("tail",), color="dark")]),
    "parasaurolophus": dict(
        back=C("#36442a"), flank=C("#56603a"), belly=C("#ccaa7e"), dark=C("#232c1c"), light=C("#c8a678"),
        accent=C("#c4532c"), accent2=C("#e8b048"), leg_lo=C("#5a5438"), foot=C("#2a281c"),
        head_top=C("#323e28"), snout=C("#4e5a38"), jaw=C("#c8a87c"), iris=(214, 150, 40), mouth=C("#5a2a24"),
        belly_line=0.36, skin="scales", feathered=(),
        layers=[dict(kind="stripes", period=5.0, width=0.45, gmin=0.38, gmax=1.01, color="dark", wob=1.0),
                dict(kind="blotch", scale=5.0, thr=0.6, color="light", gmin=0.3, gmax=0.72)],
        crest=dict(base="accent", stripe="accent2")),
    "pachycephalosaurus": dict(
        back=C("#5a3c2a"), flank=C("#8a6448"), belly=C("#d6bc9c"), dark=C("#3a281e"), light=C("#c8a07c"),
        accent=C("#e2d4bc"), accent2=C("#bfa27e"), leg_lo=C("#7a5a44"), foot=C("#33241c"),
        head_top=C("#e0d0b4"), snout=C("#7a5844"), jaw=C("#cfb494"), iris=(214, 150, 40), mouth=C("#6a2a24"),
        belly_line=0.37, skin="scales", feathered=(),
        layers=[dict(kind="blotch", scale=5.0, thr=0.57, color="dark", gmin=0.48, gmax=1.01),
                dict(kind="blotch", scale=4.0, thr=0.64, color="light", gmin=0.34, gmax=0.8)]),
    "compsognathus": dict(
        back=C("#6a4632"), flank=C("#9c7050"), belly=C("#d8bea0"), dark=C("#46301f"), light=C("#c8a27e"),
        accent=C("#86583c"), accent2=C("#b48a66"), leg_lo=C("#7a5a44"), foot=C("#3a281e"),
        head_top=C("#5a3a2a"), snout=C("#8a6046"), jaw=C("#d2b698"), iris=(214, 150, 40), mouth=C("#6a2a24"),
        belly_line=0.37, skin="scales", feathered=(),
        layers=[dict(kind="blotch", scale=4.5, thr=0.57, color="dark", gmin=0.48, gmax=1.01),
                dict(kind="blotch", scale=3.5, thr=0.64, color="light", gmin=0.34, gmax=0.8)],
        plume=dict(base="flank", bars="dark", tip="light")),
    "microraptor": dict(
        back=C("#1b1c26"), flank=C("#262836"), belly=C("#4c4856"), dark=C("#101118"), light=C("#ddd0c2"),
        accent=C("#34466a"), accent2=C("#5a6a8e"), leg_lo=C("#24242e"), foot=C("#14141a"),
        head_top=C("#181a24"), snout=C("#2a2c3a"), jaw=C("#8a8090"), iris=(240, 196, 50), mouth=C("#7a2a2a"),
        belly_line=0.32, skin="feathers", feathered=("torso", "neck", "tail", "thigh", "arm", "head"),
        layers=[dict(kind="blotch", scale=4.5, thr=0.6, color="accent", gmin=0.45, gmax=1.01)],
        plume=dict(base="dark", bars="light", tip="light", bar_k=0.38)),
}
