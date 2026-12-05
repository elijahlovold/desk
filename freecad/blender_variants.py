"""Blender side of the design variants (runs inside Blender; blender_export.py calls it after every export).

1. Derives every variant from freecad/model.json (freecad/variants.py).
2. Rebuilds one Blender scene per variant, e.g. "Planed (generated)", from freecad/model_<variant>.json, so the variant
   can be looked at next to the base design. These scenes are output only: they are deleted and rebuilt on every
   export, so never edit them. Edit the main scene and export again.

Run:  exec(open("/home/elovold/repos/bench/freecad/blender_variants.py").read())
"""
import json, os
import bpy, bmesh

PROJ = "/home/elovold/repos/bench"
M = 0.0254                                   # inches -> metres (the main scene is in metres)

ns = {"__name__": "__blender_variants__"}
exec(open(os.path.join(PROJ, "freecad", "variants.py")).read(), ns)


def material(rgb):
    name = "Variant %.2f %.2f %.2f" % tuple(rgb)
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1.0)
    return m


def mesh_from(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata([[c * M for c in v] for v in verts], [], faces)
    me.update()
    return me


def prism_mesh(name, p):
    ax = "xyz".index(p["axis"]); uv = [a for a in range(3) if a != ax]
    bm = bmesh.new()
    edges = []
    for loop in p["loops"]:
        vs = []
        for a, b in loop:
            c = [0.0, 0.0, 0.0]; c[ax] = p["lo"] * M; c[uv[0]] = a * M; c[uv[1]] = b * M
            vs.append(bm.verts.new(c))
        edges += [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=True, edges=edges)    # fills the outline around any holes
    d = [0.0, 0.0, 0.0]; d[ax] = (p["hi"] - p["lo"]) * M
    geom = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))["geom"]
    bmesh.ops.translate(bm, vec=d, verts=[g for g in geom if isinstance(g, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def box_mesh(name, p):
    (x0, y0, z0), (x1, y1, z1) = p["bbmin"], p["bbmax"]
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return mesh_from(name, v, f)


def build_scene(variant):
    path = os.path.join(PROJ, "freecad", f"model_{variant}.json")
    m = json.load(open(path))
    title = f"{variant.capitalize()} (generated)"
    old = bpy.data.scenes.get(title)
    if old:
        for o in list(old.objects): bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.scenes.remove(old)
    sc = bpy.data.scenes.new(title)
    base = bpy.context.window.scene if bpy.context.window else bpy.data.scenes[0]
    sc.unit_settings.system = base.unit_settings.system
    sc.unit_settings.length_unit = base.unit_settings.length_unit
    wood = bpy.data.collections.new(f"{title} wood"); sc.collection.children.link(wood)
    hw = bpy.data.collections.new(f"{title} hardware"); sc.collection.children.link(hw)
    tag = variant[0].upper()
    for p in m["parts"]:
        name = f"{tag}: {p['name']}"
        if p["kind"] == "box": me = box_mesh(name, p)
        elif p["kind"] == "prism": me = prism_mesh(name, p)
        else: me = mesh_from(name, p["verts"], p["faces"])
        o = bpy.data.objects.new(name, me); o.data.materials.append(material(p.get("color", (0.8, 0.7, 0.5))))
        wood.objects.link(o)
    for h in m["hardware"]:
        name = f"{tag}: {h['name']}"
        o = bpy.data.objects.new(name, mesh_from(name, h["verts"], h["faces"]))
        o.data.materials.append(material((0.55, 0.57, 0.6)))
        hw.objects.link(o)
    for mesh in [me for me in bpy.data.meshes if me.users == 0]: bpy.data.meshes.remove(mesh)
    return {"scene": title, "parts": len(m["parts"]), "hardware": len(m["hardware"])}


def run():
    out = {}
    for v in ns["VARIANTS"]:
        out[v] = ns["derive"](v)
        out[v]["blender"] = build_scene(v)
    return out


result = run()
print(result)
