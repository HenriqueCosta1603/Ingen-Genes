"""
Pipeline de validação e exportação de modelos do Blender para mods de Minecraft:
- NeoForge / Forge OBJ (.obj + .mtl corrigido + model .json + blockstates .json)
- GeckoLib / AzureLib (.geo.json format_version 1.12.0)
- glTF / GLB (.glb)
"""

from __future__ import annotations

import json
import math
import os
import re
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None  # type: ignore


VALID_MC_NAME_RE = re.compile(r"^[a-z0-9_.-]+$")


def sanitize_mc_name(name: str) -> str:
    """Converte qualquer nome para formato válido de resource location no Minecraft."""
    s = name.strip().lower().replace(" ", "_").replace("-", "_")
    s = re.sub(r"[^a-z0-9_.]", "_", s)
    return s.strip("_") or "custom_asset"


def preflight_check(objects: Sequence) -> List[str]:
    """Valida integridade básica antes de exportar."""
    warnings: List[str] = []
    for obj in objects:
        if obj.type != "MESH":
            continue
        if any(abs(s - 1.0) > 1e-4 for s in obj.scale):
            warnings.append(f"{obj.name}: scale != (1,1,1) -> {tuple(round(v, 4) for v in obj.scale)}")
        if not obj.data.uv_layers:
            warnings.append(f"{obj.name}: sem UVMap! Execute blender-mc-texturing antes de exportar.")
        if len(obj.data.polygons) == 0:
            warnings.append(f"{obj.name}: malha sem faces.")
    return warnings


def _select_only(objects: Sequence) -> None:
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    if objects:
        bpy.context.view_layer.objects.active = objects[0]


def rewrite_mtl_for_minecraft(mtl_path: str, texture_slot_var: str = "#texture0") -> None:
    """
    Substitui caminhos locais do Windows no arquivo .mtl gerado pelo Blender por `#texture0`,
    exigido pelo loader OBJ do Forge/NeoForge.
    """
    if not os.path.exists(mtl_path):
        return
    with open(mtl_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    out_lines: List[str] = []
    has_map_kd = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("map_Kd "):
            out_lines.append(f"map_Kd {texture_slot_var}\n")
            has_map_kd = True
        elif stripped.startswith("newmtl "):
            if len(out_lines) > 0 and not has_map_kd:
                out_lines.append(f"map_Kd {texture_slot_var}\n")
            has_map_kd = False
            out_lines.append(line)
        else:
            out_lines.append(line)

    if not has_map_kd:
        out_lines.append(f"map_Kd {texture_slot_var}\n")

    with open(mtl_path, "w", encoding="utf-8") as f:
        f.writelines(out_lines)


def export_neoforge_obj(
    objects: Sequence,
    resources_root: str,
    modid: str,
    asset_name: str,
    kind: str = "block",
    is_neoforge: bool = True,
    texture_name: Optional[str] = None,
) -> Dict[str, str]:
    """
    Exporta .obj triangulado + .mtl limpo + model wrapper .json + blockstate .json
    prontos para `src/main/resources/`.
    """
    modid = sanitize_mc_name(modid)
    asset_name = sanitize_mc_name(asset_name)
    tex_name = sanitize_mc_name(texture_name or asset_name)
    sub = "block" if kind == "block" else "item"

    models_dir = os.path.join(resources_root, "assets", modid, "models", sub)
    os.makedirs(models_dir, exist_ok=True)
    obj_path = os.path.join(models_dir, f"{asset_name}.obj")
    mtl_path = os.path.join(models_dir, f"{asset_name}.mtl")
    model_json_path = os.path.join(models_dir, f"{asset_name}.json")

    mesh_objs = [o for o in objects if o.type == "MESH"]
    _select_only(mesh_objs)

    bpy.ops.wm.obj_export(
        filepath=obj_path,
        export_selected_objects=True,
        export_triangulated_mesh=True,
        export_uv=True,
        export_normals=True,
        export_materials=True,
        forward_axis="NEGATIVE_Z",
        up_axis="Y",
        path_mode="STRIP",
    )

    rewrite_mtl_for_minecraft(mtl_path, "#texture0")

    loader_id = "neoforge:obj" if is_neoforge else "forge:obj"
    model_json = {
        "loader": loader_id,
        "model": f"{modid}:models/{sub}/{asset_name}.obj",
        "flip_v": True,
        "textures": {
            "texture0": f"{modid}:{sub}/{tex_name}",
            "particle": f"{modid}:{sub}/{tex_name}",
        },
    }
    with open(model_json_path, "w", encoding="utf-8") as f:
        json.dump(model_json, f, indent=2)

    out_files = {
        "obj": obj_path,
        "mtl": mtl_path,
        "model_json": model_json_path,
    }

    if kind == "block":
        bs_dir = os.path.join(resources_root, "assets", modid, "blockstates")
        os.makedirs(bs_dir, exist_ok=True)
        bs_path = os.path.join(bs_dir, f"{asset_name}.json")
        bs_json = {
            "variants": {
                "": {
                    "model": f"{modid}:block/{asset_name}",
                }
            }
        }
        with open(bs_path, "w", encoding="utf-8") as f:
            json.dump(bs_json, f, indent=2)
        out_files["blockstate_json"] = bs_path

    return out_files


def export_mc_glb(objects: Sequence, out_filepath: str) -> str:
    """Exporta GLB (glTF 2.0 binário) compatível com Blockbench e loaders glTF."""
    os.makedirs(os.path.dirname(os.path.abspath(out_filepath)), exist_ok=True)
    _select_only(list(objects))
    bpy.ops.export_scene.gltf(
        filepath=out_filepath,
        export_format="GLB",
        use_selection=True,
        export_materials="EXPORT",
        export_yup=True,
        export_apply=False,
    )
    return out_filepath


def _to_mc_px(vec: Sequence[float]) -> List[float]:
    """Converte Blender (X, Y, Z) em metros para Bedrock/GeckoLib (X, Y_up, Z) em pixels (x16)."""
    return [
        round(float(vec[0]) * 16.0, 4),
        round(float(vec[2]) * 16.0, 4),
        round(float(vec[1]) * 16.0, 4),
    ]


def _extract_cube_per_face_uv(mesh_obj, tex_w: int, tex_h: int) -> Optional[dict]:
    """
    Extrai per_face_uv de um cuboide em formato GeckoLib/Bedrock 1.12.0.
    Mapeia normais locais em Blender: -Y=north, +Y=south, +X=east, -X=west, +Z=up, -Z=down.
    """
    mesh = mesh_obj.data
    if not mesh.uv_layers:
        return None
    uv_data = mesh.uv_layers.active.data
    face_map: Dict[str, dict] = {}
    dirs = {
        "north": Vector((0.0, -1.0, 0.0)),
        "south": Vector((0.0, 1.0, 0.0)),
        "east": Vector((1.0, 0.0, 0.0)),
        "west": Vector((-1.0, 0.0, 0.0)),
        "up": Vector((0.0, 0.0, 1.0)),
        "down": Vector((0.0, 0.0, -1.0)),
    }

    for poly in mesh.polygons:
        best_dir = max(dirs.items(), key=lambda item: poly.normal.dot(item[1]))[0]
        us = [uv_data[li].uv[0] * tex_w for li in poly.loop_indices]
        vs = [(1.0 - uv_data[li].uv[1]) * tex_h for li in poly.loop_indices]
        u0, u1 = min(us), max(us)
        v0, v1 = min(vs), max(vs)
        face_map[best_dir] = {
            "uv": [round(u0, 3), round(v0, 3)],
            "uv_size": [round(max(0.1, u1 - u0), 3), round(max(0.1, v1 - v0), 3)],
        }
    return face_map if face_map else None


def export_geckolib_geo_json(
    root_obj,
    out_filepath: str,
    asset_name: str,
    texture_size: Tuple[int, int] = (128, 128),
) -> str:
    """
    Exporta uma hierarquia de ossos (Empty) + cuboides filhos do Blender diretamente para
    GeckoLib / Bedrock `.geo.json` (`format_version: "1.12.0"`).
    """
    bpy.context.view_layer.update()
    tex_w, tex_h = texture_size
    bones: List[dict] = []

    def visit(obj, parent_name: Optional[str]):
        if obj.type == "EMPTY" or any(c.type == "MESH" for c in obj.children):
            bone_name = sanitize_mc_name(obj.name)
            pivot_mc = _to_mc_px(obj.matrix_world.translation)
            bone_dict = {
                "name": bone_name,
                "pivot": pivot_mc,
            }
            if parent_name:
                bone_dict["parent"] = parent_name

            rx, ry, rz = (math.degrees(a) for a in obj.rotation_euler)
            if abs(rx) > 1e-3 or abs(ry) > 1e-3 or abs(rz) > 1e-3:
                bone_dict["rotation"] = [round(rx, 3), round(rz, 3), round(ry, 3)]

            cubes = []
            mesh_children = [c for c in obj.children if c.type == "MESH"]
            if obj.type == "MESH":
                mesh_children.insert(0, obj)

            for m_obj in mesh_children:
                # Calcula dimensões em repouso (sem inflar AABB pela rotação do osso ou do cubo)
                bone_pivot_w = obj.matrix_world.translation
                if m_obj == obj:
                    rest_pts = [bone_pivot_w + v.co for v in m_obj.data.vertices]
                else:
                    # m_obj.location é relativo ao osso pai; v.co é local ao cubo sem rotação
                    rest_pts = [bone_pivot_w + m_obj.location + v.co for v in m_obj.data.vertices]

                if not rest_pts:
                    continue
                min_x = min(v.x for v in rest_pts)
                max_x = max(v.x for v in rest_pts)
                min_y = min(v.y for v in rest_pts)
                max_y = max(v.y for v in rest_pts)
                min_z = min(v.z for v in rest_pts)
                max_z = max(v.z for v in rest_pts)

                cube_entry: dict = {
                    "origin": [
                        round(min_x * 16.0, 4),
                        round(min_z * 16.0, 4),
                        round(min_y * 16.0, 4),
                    ],
                    "size": [
                        round((max_x - min_x) * 16.0, 4),
                        round((max_z - min_z) * 16.0, 4),
                        round((max_y - min_y) * 16.0, 4),
                    ],
                }
                mr_x, mr_y, mr_z = (math.degrees(a) for a in m_obj.rotation_euler)
                if m_obj != obj and (abs(mr_x) > 1e-3 or abs(mr_y) > 1e-3 or abs(mr_z) > 1e-3):
                    cube_entry["pivot"] = _to_mc_px(bone_pivot_w + m_obj.location)
                    cube_entry["rotation"] = [round(mr_x, 3), round(mr_z, 3), round(mr_y, 3)]

                uv_map = _extract_cube_per_face_uv(m_obj, tex_w, tex_h)
                if uv_map:
                    cube_entry["uv"] = uv_map
                else:
                    cube_entry["uv"] = [0, 0]
                cubes.append(cube_entry)

            if cubes:
                bone_dict["cubes"] = cubes
            bones.append(bone_dict)

            for child in obj.children:
                if child.type == "EMPTY":
                    visit(child, bone_name)

    visit(root_obj, None)

    geo = {
        "format_version": "1.12.0",
        "minecraft:geometry": [
            {
                "description": {
                    "identifier": f"geometry.{sanitize_mc_name(asset_name)}",
                    "texture_width": tex_w,
                    "texture_height": tex_h,
                    "visible_bounds_width": 4,
                    "visible_bounds_height": 4,
                    "visible_bounds_offset": [0, 1.5, 0],
                },
                "bones": bones,
            }
        ],
    }

    os.makedirs(os.path.dirname(os.path.abspath(out_filepath)), exist_ok=True)
    with open(out_filepath, "w", encoding="utf-8") as f:
        json.dump(geo, f, indent=2)
    return out_filepath


def export_vanilla_block_json(
    objects: Sequence,
    resources_root: str,
    modid: str,
    block_name: str,
    texture_size: Tuple[int, int] = (16, 16),
    center_offset_xy: Tuple[float, float] = (0.5, 0.5),
) -> str:
    """
    Exporta blocos cuboidais estáticos para o formato nativo Java Edition (`models/block/*.json`),
    deslocando o centro (0, 0) do Blender para (8, 0, 8) no grid 0..16 do bloco Minecraft.
    """
    modid = sanitize_mc_name(modid)
    block_name = sanitize_mc_name(block_name)
    tex_w, tex_h = texture_size
    ox, oy = center_offset_xy
    elements = []

    for obj in objects:
        if obj.type != "MESH":
            continue
        verts_w = [obj.matrix_world @ v.co for v in obj.data.vertices]
        if not verts_w:
            continue
        fx = round((min(v.x for v in verts_w) + ox) * 16.0, 3)
        tx = round((max(v.x for v in verts_w) + ox) * 16.0, 3)
        fy = round(min(v.z for v in verts_w) * 16.0, 3)
        ty = round(max(v.z for v in verts_w) * 16.0, 3)
        fz = round((min(v.y for v in verts_w) + oy) * 16.0, 3)
        tz = round((max(v.y for v in verts_w) + oy) * 16.0, 3)

        uv_faces = _extract_cube_per_face_uv(obj, tex_w, tex_h) or {}
        faces_json = {}
        for fdir in ("north", "east", "south", "west", "up", "down"):
            if fdir in uv_faces:
                u, v = uv_faces[fdir]["uv"]
                uw, vh = uv_faces[fdir]["uv_size"]
                # Block JSON usa escala UV normalizada em 0..16
                su = 16.0 / tex_w
                sv = 16.0 / tex_h
                faces_json[fdir] = {
                    "uv": [round(u * su, 3), round(v * sv, 3), round((u + uw) * su, 3), round((v + vh) * sv, 3)],
                    "texture": "#0",
                }
            else:
                faces_json[fdir] = {"uv": [0, 0, 16, 16], "texture": "#0"}

        elements.append({"from": [fx, fy, fz], "to": [tx, ty, tz], "faces": faces_json})

    model = {
        "textures": {
            "0": f"{modid}:block/{block_name}",
            "particle": f"{modid}:block/{block_name}",
        },
        "elements": elements,
    }
    models_dir = os.path.join(resources_root, "assets", modid, "models", "block")
    os.makedirs(models_dir, exist_ok=True)
    out_path = os.path.join(models_dir, f"{block_name}.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(model, f, indent=2)
    return out_path
