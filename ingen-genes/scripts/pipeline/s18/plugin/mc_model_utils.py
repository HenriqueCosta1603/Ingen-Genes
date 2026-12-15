"""
Utilitários de modelagem 3D no Blender (bpy) para mods de Minecraft.
Conversão padrão: 1.0 metro no Blender = 1 bloco do Minecraft = 16 pixels.
Mantém sempre scale == (1, 1, 1) e posiciona o pivô exatamente na articulação.
"""

from __future__ import annotations

import math
from typing import Iterable, Optional, Sequence, Tuple

try:
    import bpy
    import bmesh
    from mathutils import Euler, Matrix, Vector
except ImportError:  # Permite inspeção/importação fora do Blender
    bpy = None  # type: ignore
    bmesh = None  # type: ignore


MC_PIXELS_PER_BLOCK = 16.0


def px(pixels: float) -> float:
    """Converte pixels de Minecraft (16 px = 1 bloco) para metros no Blender."""
    return float(pixels) / MC_PIXELS_PER_BLOCK


def ensure_collection(name: str, parent=None):
    """Obtém ou cria uma coleção limpa na cena ativa."""
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        if parent is None:
            bpy.context.scene.collection.children.link(col)
        else:
            parent.children.link(col)
    return col


def link_exclusively_to_collection(obj, collection) -> None:
    """Garante que o objeto pertença apenas à coleção informada."""
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    collection.objects.link(obj)


def create_empty_bone(
    name: str,
    pivot: Sequence[float],
    parent=None,
    rotation_deg: Sequence[float] = (0.0, 0.0, 0.0),
    collection=None,
):
    """Cria um osso/grupo (Empty) com pivô exato e rotação em graus."""
    empty = bpy.data.objects.new(name, None)
    empty.empty_display_type = "PLAIN_AXES"
    empty.empty_display_size = px(2.0)

    if parent is not None:
        empty.parent = parent
        # Quando há pai, pivot é passado em coordenadas do mundo e convertido para local
        parent_inv = parent.matrix_world.inverted()
        local_pos = parent_inv @ Vector(pivot)
        empty.location = local_pos
    else:
        empty.location = Vector(pivot)

    empty.rotation_mode = "XYZ"
    empty.rotation_euler = Euler(
        (
            math.radians(rotation_deg[0]),
            math.radians(rotation_deg[1]),
            math.radians(rotation_deg[2]),
        ),
        "XYZ",
    )
    empty.scale = (1.0, 1.0, 1.0)

    if collection is not None:
        collection.objects.link(empty)
    else:
        bpy.context.scene.collection.objects.link(empty)

    bpy.context.view_layer.update()
    return empty


def create_cuboid(
    name: str,
    center_world: Sequence[float],
    size_m: Sequence[float],
    pivot_world: Optional[Sequence[float]] = None,
    rotation_deg: Sequence[float] = (0.0, 0.0, 0.0),
    inflate_m: float = 0.0,
    parent=None,
    collection=None,
    keep_quads: bool = True,
):
    """
    Cria um cuboide com vértices construídos diretamente no tamanho final (scale sempre 1,1,1)
    e origem posicionada exatamente em `pivot_world`.
    """
    sx, sy, sz = (
        max(0.0005, size_m[0] + 2.0 * inflate_m),
        max(0.0005, size_m[1] + 2.0 * inflate_m),
        max(0.0005, size_m[2] + 2.0 * inflate_m),
    )
    cx, cy, cz = center_world
    px_w = Vector(pivot_world if pivot_world is not None else center_world)

    mesh = bpy.data.meshes.new(f"{name}_mesh")
    obj = bpy.data.objects.new(name, mesh)

    if parent is not None:
        obj.parent = parent
        bpy.context.view_layer.update()
        obj.location = parent.matrix_world.inverted() @ px_w
    else:
        obj.location = px_w

    obj.rotation_mode = "XYZ"
    obj.rotation_euler = Euler(
        (
            math.radians(rotation_deg[0]),
            math.radians(rotation_deg[1]),
            math.radians(rotation_deg[2]),
        ),
        "XYZ",
    )
    obj.scale = (1.0, 1.0, 1.0)

    # Deslocamento do centro em relação ao pivô na orientação local
    rel_center = Vector((cx, cy, cz)) - px_w
    rot_inv = obj.rotation_euler.to_matrix().inverted()
    local_center = rot_inv @ rel_center

    bm = bmesh.new()
    mat = Matrix.Translation(local_center) @ Matrix.Diagonal((sx, sy, sz, 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat)
    if not keep_quads:
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(mesh)
    bm.free()

    if collection is not None:
        collection.objects.link(obj)
    else:
        bpy.context.scene.collection.objects.link(obj)

    bpy.context.view_layer.update()
    return obj


def create_cuboid_from_bounds(
    name: str,
    min_corner: Sequence[float],
    size_m: Sequence[float],
    pivot_world: Optional[Sequence[float]] = None,
    rotation_deg: Sequence[float] = (0.0, 0.0, 0.0),
    inflate_m: float = 0.0,
    parent=None,
    collection=None,
):
    """Cria cuboide a partir do canto mínimo [x, y, z] e dimensões [dx, dy, dz] em metros."""
    center = (
        min_corner[0] + size_m[0] * 0.5,
        min_corner[1] + size_m[1] * 0.5,
        min_corner[2] + size_m[2] * 0.5,
    )
    return create_cuboid(
        name=name,
        center_world=center,
        size_m=size_m,
        pivot_world=pivot_world,
        rotation_deg=rotation_deg,
        inflate_m=inflate_m,
        parent=parent,
        collection=collection,
    )


def create_stepped_body_mass(
    prefix: str,
    center_world: Sequence[float],
    core_size_m: Sequence[float],
    dorsal_inset_x: float = 0.0,
    dorsal_height_m: float = 0.0,
    ventral_inset_x: float = 0.0,
    ventral_height_m: float = 0.0,
    parent=None,
    collection=None,
):
    """
    Evita o efeito 'bloco reto': cria um volume com núcleo + faixa dorsal mais estreita
    + quilha ventral mais estreita, dando seção transversal orgânica em degraus.
    """
    objs = []
    cx, cy, cz = center_world
    sx, sy, sz = core_size_m

    objs.append(
        create_cuboid(
            f"{prefix}_core",
            (cx, cy, cz),
            (sx, sy, sz),
            pivot_world=center_world,
            parent=parent,
            collection=collection,
        )
    )

    if dorsal_height_m > 0.0:
        objs.append(
            create_cuboid(
                f"{prefix}_dorsal",
                (cx, cy, cz + sz * 0.5 + dorsal_height_m * 0.5 - 0.001),
                (max(px(1.0), sx - 2.0 * dorsal_inset_x), sy * 0.92, dorsal_height_m),
                pivot_world=center_world,
                parent=parent,
                collection=collection,
            )
        )

    if ventral_height_m > 0.0:
        objs.append(
            create_cuboid(
                f"{prefix}_ventral",
                (cx, cy, cz - sz * 0.5 - ventral_height_m * 0.5 + 0.001),
                (max(px(1.0), sx - 2.0 * ventral_inset_x), sy * 0.88, ventral_height_m),
                pivot_world=center_world,
                parent=parent,
                collection=collection,
            )
        )
    return objs


def create_tapered_chain(
    prefix: str,
    start_pivot: Sequence[float],
    segments: Sequence[Tuple[Sequence[float], Sequence[float]]],
    overlap_m: float = 0.02,
    parent=None,
    collection=None,
):
    """
    Gera cadeia articulada em degraus (cauda, pescoço, tentáculo).
    Cada item em `segments` é (size_m, rotation_deg) com extensão ao longo de +Y local
    (ou ajuste rotation_deg para apontar para frente/cima/trás).
    Retorna lista de (bone_empty, mesh_obj).
    """
    created = []
    cur_parent = parent
    cur_pivot = Vector(start_pivot)

    for idx, (size_m, rot_deg) in enumerate(segments, start=1):
        bone = create_empty_bone(
            f"{prefix}_{idx}",
            pivot=cur_pivot,
            parent=cur_parent,
            rotation_deg=rot_deg,
            collection=collection,
        )
        # No espaço do osso recém-criado, o segmento avança em +Y a partir do pivô
        bpy.context.view_layer.update()
        local_center = Vector((0.0, size_m[1] * 0.5 - overlap_m * 0.5, 0.0))
        world_center = bone.matrix_world @ local_center

        cube = create_cuboid(
            f"{prefix}_{idx}_geo",
            center_world=world_center,
            size_m=size_m,
            pivot_world=bone.matrix_world.translation,
            rotation_deg=(0.0, 0.0, 0.0),
            parent=bone,
            collection=collection,
        )
        created.append((bone, cube))
        cur_parent = bone
        cur_pivot = bone.matrix_world @ Vector((0.0, size_m[1] - overlap_m, 0.0))

    return created


def create_staggered_plates(
    prefix: str,
    spine_points: Sequence[Sequence[float]],
    base_size_m: Sequence[float],
    x_offset_m: float = 0.05,
    y_stagger_m: float = 0.06,
    tilt_deg: float = 12.0,
    parent=None,
    collection=None,
):
    """
    Cria placas dorsais alternadas em duas fileiras (estilo Stegosaurus / osteodermas).
    """
    plates = []
    for idx, pt in enumerate(spine_points):
        side = -1.0 if idx % 2 == 0 else 1.0
        scale_factor = 1.0 - 0.35 * abs((idx / max(1, len(spine_points) - 1)) - 0.45)
        sz = (
            base_size_m[0],
            base_size_m[1] * scale_factor,
            base_size_m[2] * scale_factor,
        )
        center = (
            pt[0] + side * x_offset_m,
            pt[1] + (y_stagger_m * 0.5 * side),
            pt[2] + sz[2] * 0.45,
        )
        plates.append(
            create_cuboid(
                f"{prefix}_{idx + 1}",
                center_world=center,
                size_m=sz,
                pivot_world=(center[0], center[1], pt[2]),
                rotation_deg=(0.0, side * tilt_deg, 0.0),
                parent=parent,
                collection=collection,
            )
        )
    return plates


def create_feather_fan(
    prefix: str,
    origin_world: Sequence[float],
    count: int = 5,
    length_m: float = 0.45,
    width_m: float = 0.09,
    thickness_m: float = 0.012,
    spread_deg: float = 55.0,
    z_step_m: float = 0.004,
    parent=None,
    collection=None,
):
    """
    Cria um leque de penas ou folhas em camadas com separação em Z anti-Z-fighting.
    """
    feathers = []
    half = spread_deg * 0.5
    for i in range(count):
        t = i / max(1, count - 1)
        angle = -half + t * spread_deg
        feather_len = length_m * (0.78 + 0.22 * math.sin(t * math.pi))
        z_off = i * z_step_m
        pivot = (origin_world[0], origin_world[1], origin_world[2] + z_off)
        rad = math.radians(angle)
        center = (
            pivot[0] + math.sin(rad) * feather_len * 0.5,
            pivot[1] + math.cos(rad) * feather_len * 0.5,
            pivot[2],
        )
        feathers.append(
            create_cuboid(
                f"{prefix}_{i + 1}",
                center_world=center,
                size_m=(width_m, feather_len, thickness_m),
                pivot_world=pivot,
                rotation_deg=(0.0, 0.0, -angle),
                parent=parent,
                collection=collection,
            )
        )
    return feathers


def create_block_frame_with_inset(
    prefix: str,
    frame_thickness_px: float = 2.0,
    inset_depth_px: float = 1.0,
    collection=None,
):
    """
    Cria a base de um bloco 1x1x1m com moldura nas 4 quinas/bordas e núcleo recuado
    para evitar bloco cúbico liso.
    """
    t = px(frame_thickness_px)
    d = px(inset_depth_px)
    core_size = 1.0 - 2.0 * d
    objs = []
    objs.append(
        create_cuboid(
            f"{prefix}_core",
            (0.0, 0.0, 0.5),
            (core_size, core_size, core_size),
            collection=collection,
        )
    )
    # 4 pilares verticais nos cantos
    offset = 0.5 - t * 0.5
    for sx in (-1, 1):
        for sy in (-1, 1):
            objs.append(
                create_cuboid(
                    f"{prefix}_pillar_{'p' if sx > 0 else 'n'}{'p' if sy > 0 else 'n'}",
                    (sx * offset, sy * offset, 0.5),
                    (t, t, 1.0),
                    collection=collection,
                )
            )
    # Aro superior e inferior
    for name, zc in (("top_rim", 1.0 - t * 0.5), ("bottom_rim", t * 0.5)):
        objs.append(
            create_cuboid(
                f"{prefix}_{name}",
                (0.0, 0.0, zc),
                (1.0 - 0.002, 1.0 - 0.002, t),
                collection=collection,
            )
        )
    return objs


def add_steve_scale_reference(location: Sequence[float] = (1.3, 0.0, 0.0)):
    """Adiciona silhueta de referência Steve (1.80 m altura) na coleção `ref_scale`."""
    col = ensure_collection("ref_scale")
    x, y, z = location
    create_cuboid(
        "ref_steve_legs",
        (x, y, z + 0.375),
        (0.5, 0.25, 0.75),
        collection=col,
    )
    create_cuboid(
        "ref_steve_torso",
        (x, y, z + 1.025),
        (0.5, 0.25, 0.55),
        collection=col,
    )
    create_cuboid(
        "ref_steve_head",
        (x, y, z + 1.55),
        (0.5, 0.5, 0.5),
        collection=col,
    )
    return col


def ground_hierarchy_to_zero(root_obj) -> float:
    """Desloca o objeto raiz em Z para que o ponto mais baixo da malha toque Z = 0.0."""
    bpy.context.view_layer.update()
    min_z = float("inf")
    stack = [root_obj]
    while stack:
        cur = stack.pop()
        stack.extend(cur.children)
        if cur.type == "MESH":
            for v in cur.data.vertices:
                wz = (cur.matrix_world @ v.co).z
                if wz < min_z:
                    min_z = wz
    if min_z != float("inf") and abs(min_z) > 1e-5:
        root_obj.location.z -= min_z
        bpy.context.view_layer.update()
    return min_z


def validate_mesh_for_mc(objects: Optional[Iterable] = None) -> dict:
    """
    Executa verificações de saúde da malha antes da texturização/exportação:
    - scale == (1, 1, 1)
    - faces degeneradas
    - normais recalculadas
    - altura mínima em Z
    """
    if objects is None:
        objects = [o for o in bpy.context.scene.objects if o.type == "MESH"]

    report = {
        "mesh_count": 0,
        "non_unit_scale": [],
        "degenerate_faces": [],
        "min_z": float("inf"),
        "max_z": float("-inf"),
    }

    for obj in objects:
        if obj.type != "MESH":
            continue
        report["mesh_count"] += 1
        if any(abs(s - 1.0) > 1e-4 for s in obj.scale):
            report["non_unit_scale"].append(obj.name)

        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bad = sum(1 for f in bm.faces if f.calc_area() < 1e-8)
        if bad > 0:
            report["degenerate_faces"].append((obj.name, bad))
        bm.to_mesh(obj.data)
        bm.free()

        for v in obj.data.vertices:
            wz = (obj.matrix_world @ v.co).z
            report["min_z"] = min(report["min_z"], wz)
            report["max_z"] = max(report["max_z"], wz)

    return report
