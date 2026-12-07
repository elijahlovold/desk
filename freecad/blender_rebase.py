"""Re-base the Blender main scene on a derived variant (runs inside Blender). One-off: it rewrites the main design.

Used once (Dec 2026) to move the nominal 1 1/2 x 3 1/2 design to the measured lumber, 2x4 1 11/32 x 3 3/8 and
4x4 3 3/8 x 3 3/8 (freecad/variants.py, variant "actual": sections exact, every other face on 1/16", hanger insets and
short set-backs held, long members and long gaps take up the change). Every main-scene object named in the variant JSON
gets its vertices moved to the variant geometry (world space; the object transform is kept):
  box    each vertex to the new min / max on each axis
  prism  each vertex to the new position of the profile corner it sits on, and to the new extrusion ends
  poly / hardware   vertex for vertex (the export writes them in mesh order)
Then re-export (blender_export.py), which rewrites freecad/model.json and the regular variants from the new base.

Run:  REBASE = "actual"; exec(open("/home/elovold/repos/bench/freecad/blender_rebase.py").read())
"""
import json, os
import bpy, mathutils

PROJ = "/home/elovold/repos/bench"
I = 0.0254
VARIANT = globals().get("REBASE", "actual")


def rebase(variant=VARIANT):
    ns = {"__name__": "__rebase__"}
    exec(open(os.path.join(PROJ, "freecad", "variants.py")).read(), ns)
    base = json.load(open(os.path.join(PROJ, "freecad", "model.json")))
    info = ns["derive"](variant)
    new = json.load(open(info["path"]))
    assert not info["band_misses"] and all(info["monotonic"]), info
    done, problems = 0, []
    for p, q in zip(base["parts"] + base["hardware"], new["parts"] + new["hardware"]):
        assert p["name"] == q["name"]
        o = bpy.data.objects[p["name"]]
        if o.data.users > 1: o.data = o.data.copy()
        W = o.matrix_world; Wi = W.inverted()
        vs = [W @ v.co for v in o.data.vertices]
        out = []
        if "bbmin" not in p or p["kind"] == "poly":
            if len(vs) != len(q["verts"]): problems.append((p["name"], "vertex count")); continue
            out = [mathutils.Vector([c * I for c in w]) for w in q["verts"]]
        elif p["kind"] == "box":
            for v in vs:
                c = []
                for k in range(3):
                    x = v[k] / I
                    c.append(q["bbmin"][k] if abs(x - p["bbmin"][k]) < abs(x - p["bbmax"][k]) else q["bbmax"][k])
                out.append(mathutils.Vector([a * I for a in c]))
        else:                                              # prism
            ax = "xyz".index(p["axis"]); uv = [a for a in range(3) if a != ax]
            corners = [(a, b) for lp_p, lp_q in zip(p["loops"], q["loops"]) for a, b in zip(lp_p, lp_q)]
            for v in vs:
                x = [v[k] / I for k in range(3)]
                (u0, w0), (u1, w1) = min(corners, key=lambda t: (t[0][0] - x[uv[0]]) ** 2 + (t[0][1] - x[uv[1]]) ** 2)
                if (u0 - x[uv[0]]) ** 2 + (w0 - x[uv[1]]) ** 2 > 1e-4: problems.append((p["name"], "vertex off the profile")); break
                c = [0.0, 0.0, 0.0]
                c[ax] = q["lo"] if abs(x[ax] - p["lo"]) < abs(x[ax] - p["hi"]) else q["hi"]
                c[uv[0]], c[uv[1]] = u1, w1
                out.append(mathutils.Vector([a * I for a in c]))
            if len(out) != len(vs): continue
        for v, w in zip(o.data.vertices, out):
            v.co = Wi @ w
        o.data.update(); done += 1
    bpy.context.view_layer.update()
    return {"variant": variant, "objects": done, "problems": problems}


result = rebase()
print(result)
