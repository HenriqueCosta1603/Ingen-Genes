"""
InGen Genes — model DSL.
Single source of truth for entity geometry: the SAME spec drives
  (a) the generated Java LayerDefinitions (DinoModelDefs.java),
  (b) the UV atlas packing,
  (c) the per-species pixel textures,
  (d) the software preview renders used for QA.

Conventions (authoring space, "intuitive"):
  x = lateral, y = UP from the ground, z = FORWARD (toward the snout).
  Part pivots are relative to the parent pivot, expressed in the parent's local frame
  (root-level parts: relative to the ground origin).
  Rotations are Minecraft Euler degrees (rx>0 = front goes DOWN, ry = yaw, rz = roll).
Cubes: min-corner (x,y,z) relative to the part pivot + integer size (w=x, h=y, d=z).
"""
import math
from dataclasses import dataclass, field

import numpy as np


@dataclass
class Cube:
    key: str
    x: float
    y: float
    z: float
    w: int
    h: int
    d: int
    role: str = "skin"
    mirror: bool = False
    inflate: float = 0.0
    uv: tuple = None


@dataclass
class Part:
    name: str
    parent: str
    pivot: tuple
    rot: tuple = (0.0, 0.0, 0.0)
    cubes: list = field(default_factory=list)


class Model:
    def __init__(self, sid, target_height_blocks, shadow=0.6):
        self.id = sid
        self.target_h = target_height_blocks
        self.shadow = shadow
        self.parts = {}
        self.order = []
        self.tex_w = 64
        self.tex_h = 64
        self.scale = 1.0

    # ---- authoring -------------------------------------------------------
    def add(self, name, parent, pivot, rot=(0, 0, 0), cubes=()):
        assert name not in self.parts, f"duplicate part {name}"
        assert parent is None or parent in self.parts, f"{name}: unknown parent {parent}"
        self.parts[name] = Part(name, parent, tuple(float(v) for v in pivot), tuple(float(v) for v in rot), list(cubes))
        self.order.append(name)
        return name

    def children(self, parent):
        return [n for n in self.order if self.parts[n].parent == parent]

    def path(self, name):
        out = []
        while name:
            out.append(name)
            name = self.parts[name].parent
        return "/".join(reversed(out))

    # ---- UV atlas ----------------------------------------------------------
    def regions(self):
        regs = {}
        for n in self.order:
            for c in self.parts[n].cubes:
                dims = (c.w, c.h, c.d)
                if c.key in regs:
                    assert regs[c.key] == dims, f"{self.id}: uv key {c.key} used with different sizes"
                else:
                    regs[c.key] = dims
        return regs

    def pack(self):
        regs = self.regions()
        items = sorted(regs.items(), key=lambda kv: (-(kv[1][2] + kv[1][1]), -(2 * kv[1][2] + 2 * kv[1][0]), kv[0]))
        best = None
        for W in (64, 128, 256, 512):
            x = y = shelf_h = 0
            pos = {}
            ok = True
            for key, (w, h, d) in items:
                rw, rh = 2 * d + 2 * w, d + h
                if rw > W:
                    ok = False
                    break
                if x + rw > W:
                    x, y, shelf_h = 0, y + shelf_h, 0
                pos[key] = (x, y)
                x += rw
                shelf_h = max(shelf_h, rh)
            if not ok:
                continue
            H = y + shelf_h
            Hp = 1
            while Hp < H:
                Hp *= 2
            Hp = max(Hp, 32)
            area = W * Hp
            if best is None or area < best[0]:
                best = (area, W, Hp, pos)
        assert best, f"{self.id}: could not pack"
        _, self.tex_w, self.tex_h, pos = best
        self.uvpos = pos
        for n in self.order:
            for c in self.parts[n].cubes:
                c.uv = pos[c.key]
        return self.tex_w, self.tex_h

    # ---- forward kinematics (model space: x, y-down, z-back; ground at y=0) --
    @staticmethod
    def _rot(rx, ry, rz):
        rx, ry, rz = (math.radians(v) for v in (rx, ry, rz))
        Rx = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
        Ry = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
        Rz = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]])
        return Rz @ Ry @ Rx  # Minecraft: rotationZYX

    def world(self, name, pose_delta=None):
        """returns (R, t) of the part in model space (ground y=0, y down)."""
        chain = []
        n = name
        while n:
            chain.append(n)
            n = self.parts[n].parent
        R = np.eye(3)
        t = np.zeros(3)
        for n in reversed(chain):
            p = self.parts[n]
            off = np.array([p.pivot[0], -p.pivot[1], -p.pivot[2]])
            t = t + R @ off
            rx, ry, rz = p.rot
            if pose_delta and n in pose_delta:
                dx, dy, dz = pose_delta[n]
                rx, ry, rz = rx + dx, ry + dy, rz + dz
            R = R @ self._rot(rx, ry, rz)
        if name in getattr(self, "bone_scale", {}):      # 2.0.39: leaf bones squeezed by an animation
            R = R @ np.diag(self.bone_scale[name])
        return R, t

    def cube_corners(self, part, cube, pose_delta=None):
        R, t = self.world(part, pose_delta)
        x0, x1 = cube.x - cube.inflate, cube.x + cube.w + cube.inflate
        ym0, ym1 = -(cube.y + cube.h) - cube.inflate, -cube.y + cube.inflate
        zm0, zm1 = -(cube.z + cube.d) - cube.inflate, -cube.z + cube.inflate
        pts = {}
        for ix, X in enumerate((x0, x1)):
            for iy, Y in enumerate((ym0, ym1)):
                for iz, Z in enumerate((zm0, zm1)):
                    pts[(ix, iy, iz)] = R @ np.array([X, Y, Z]) + t
        return pts

    def bounds(self):
        mn = np.array([1e9] * 3)
        mx = np.array([-1e9] * 3)
        for n in self.order:
            for c in self.parts[n].cubes:
                for p in self.cube_corners(n, c).values():
                    mn = np.minimum(mn, p)
                    mx = np.maximum(mx, p)
        # to intuitive: x, y-up, z-forward
        return (mn[0], -mx[1], -mx[2]), (mx[0], -mn[1], -mn[2])

    def finalize(self):
        self.pack()
        (x0, y0, z0), (x1, y1, z1) = self.bounds()
        self.bbox = dict(x=(x0, x1), y=(y0, y1), z=(z0, z1))
        self.design_h = y1
        # 2.0.15: the detail pass may add crests/feathers above the old top; the render scale stays the one of
        # the base silhouette (height_ref) so the animal keeps its real size
        self.scale = (self.target_h * 16.0) / max(1.0, getattr(self, "height_ref", y1))
        return self


# ------------------------------------------------------------------ helpers
def C(key, size, at, role="skin", mirror=False, inflate=0.0):
    w, h, d = size
    return Cube(key, at[0], at[1], at[2], int(w), int(h), int(d), role, mirror, inflate)


def centered(size, cx=0.0, cy=0.0, cz=0.0):
    w, h, d = size
    return (cx - w / 2.0, cy - h / 2.0, cz - d / 2.0)


def leg_ground(segments, toe_h=2):
    """segments: [(length, abs_angle_deg)] hip->ankle. Returns hip height so the sole touches y=0."""
    h = 0.0
    for L, a in segments:
        h += L * math.cos(math.radians(a))
    return h + toe_h


# ------------------------------------------------------------------ java emit
def _f(v):
    s = ("%.3f" % v).rstrip("0").rstrip(".")
    if s in ("-0", ""):
        s = "0"
    return s + "F"


def emit_java_method(m: Model):
    L = []
    L.append(f"    private static LayerDefinition {m.id}() {{")
    L.append("        MeshDefinition mesh = new MeshDefinition();")
    L.append("        PartDefinition root = mesh.getRoot();")
    for n in m.order:
        p = m.parts[n]
        par = "root" if p.parent is None else p.parent
        if p.parent is None:
            off = (p.pivot[0], 24.0 - p.pivot[1], -p.pivot[2])
        else:
            off = (p.pivot[0], -p.pivot[1], -p.pivot[2])
        cubes = ["CubeListBuilder.create()"]
        for c in p.cubes:
            cubes.append(f".mirror({'true' if c.mirror else 'false'})")
            infl = "CubeDeformation.NONE" if c.inflate == 0 else f"new CubeDeformation({_f(c.inflate)})"
            cubes.append(
                f".texOffs({c.uv[0]}, {c.uv[1]}).addBox({_f(c.x)}, {_f(-(c.y + c.h))}, {_f(-(c.z + c.d))}, "
                f"{_f(c.w)}, {_f(c.h)}, {_f(c.d)}, {infl})")
        pose = (f"PartPose.offsetAndRotation({_f(off[0])}, {_f(off[1])}, {_f(off[2])}, "
                f"{_f(p.rot[0])[:-1]}F * D, {_f(p.rot[1])[:-1]}F * D, {_f(p.rot[2])[:-1]}F * D)")
        L.append(f"        PartDefinition {n} = {par}.addOrReplaceChild(\"{n}\",")
        L.append("                " + "\n                        ".join(cubes) + ",")
        L.append(f"                {pose});")
    L.append(f"        return LayerDefinition.create(mesh, {m.tex_w}, {m.tex_h});")
    L.append("    }")
    return "\n".join(L)


def emit_java(models):
    species = [m.id for m in models]
    out = []
    out.append("package com.ingen.ingengenes.client.model;\n")
    out.append("import net.minecraft.client.model.geom.builders.CubeDeformation;")
    out.append("import net.minecraft.client.model.geom.builders.CubeListBuilder;")
    out.append("import net.minecraft.client.model.geom.PartPose;")
    out.append("import net.minecraft.client.model.geom.builders.LayerDefinition;")
    out.append("import net.minecraft.client.model.geom.builders.MeshDefinition;")
    out.append("import net.minecraft.client.model.geom.builders.PartDefinition;\n")
    out.append("import java.util.LinkedHashMap;")
    out.append("import java.util.Map;\n")
    out.append("/**")
    out.append(" * GENERATED by scripts/pipeline/build_all.py from scripts/pipeline/species.py — DO NOT EDIT BY HAND.")
    out.append(" * Edit the species spec and re-run the pipeline: geometry, UV atlas and textures stay in sync.")
    out.append(" */")
    out.append("public final class DinoModelDefs {")
    out.append("    private static final float D = (float) (Math.PI / 180.0);")
    out.append("    public static final String[] SPECIES = {" + ", ".join(f'"{s}"' for s in species) + "};")
    out.append("    private static final Map<String, Float> SCALE = new LinkedHashMap<>();")
    out.append("    private static final Map<String, Float> SHADOW = new LinkedHashMap<>();")
    out.append("    private static final Map<String, String[]> PATHS = new LinkedHashMap<>();")
    out.append("    static {")
    for m in models:
        out.append(f'        SCALE.put("{m.id}", {_f(m.scale)});')
        out.append(f'        SHADOW.put("{m.id}", {_f(m.shadow)});')
        paths = ", ".join(f'"{m.path(n)}"' for n in m.order)
        out.append(f'        PATHS.put("{m.id}", new String[]{{{paths}}});')
    out.append("    }\n")
    out.append("    private DinoModelDefs() {}\n")
    out.append("    public static float renderScale(String species) { return SCALE.getOrDefault(species, 1.0F); }")
    out.append("    public static float shadow(String species) { return SHADOW.getOrDefault(species, 0.6F); }")
    out.append("    public static String[] paths(String species) { return PATHS.get(species); }\n")
    out.append("    public static LayerDefinition create(String species) {")
    out.append("        switch (species) {")
    for s in species:
        out.append(f'            case "{s}": return {s}();')
    out.append('            default: throw new IllegalArgumentException("Unknown InGen species: " + species);')
    out.append("        }")
    out.append("    }\n")
    for m in models:
        out.append(emit_java_method(m))
        out.append("")
    out.append("}")
    return "\n".join(out)
