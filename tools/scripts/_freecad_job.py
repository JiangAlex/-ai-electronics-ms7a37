# Executed inside FreeCAD (freecad.cmd) by freecad_check.py. Do not run directly.
# Reads the job JSON named by $AIE_FC_JOB, writes the result JSON next to it.
import json
import os
import traceback

import FreeCAD
import Mesh
import Part

job_path = os.environ["AIE_FC_JOB"]
job = json.load(open(job_path, encoding="utf-8"))
result = {"ok": False, "action": job["action"]}


def load_shape(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in (".step", ".stp"):
        shape = Part.Shape()
        shape.read(path)
        kind = "brep"
    elif ext == ".stl":
        mesh = Mesh.Mesh(path)
        shell = Part.Shape()
        shell.makeShapeFromMesh(mesh.Topology, 0.05)
        try:
            shape = Part.makeSolid(shell)
        except Exception:
            shape = shell
        kind = "mesh"
        if not shape.isValid():
            # Coplanar mesh triangles can fail BRep checks even when the mesh is a
            # closed manifold; ShapeFix repairs the topology without moving geometry.
            fixed = shape.copy()
            fixed.fix(0.01, 0.01, 0.01)
            if fixed.isValid():
                shape = fixed
                kind = "mesh(fixed)"
    else:
        raise ValueError("unsupported format: " + ext)
    return shape, kind


def describe(shape, kind):
    bb = shape.BoundBox
    return {
        "kind": kind,
        "valid": bool(shape.isValid()),
        "solids": len(shape.Solids),
        "volume_mm3": round(shape.Volume, 2),
        "bbox_min": [round(bb.XMin, 3), round(bb.YMin, 3), round(bb.ZMin, 3)],
        "bbox_max": [round(bb.XMax, 3), round(bb.YMax, 3), round(bb.ZMax, 3)],
        "size_mm": [round(bb.XLength, 3), round(bb.YLength, 3), round(bb.ZLength, 3)],
    }


try:
    if job["action"] == "info":
        s, k = load_shape(job["input"])
        result.update(describe(s, k))

    elif job["action"] == "interference":
        enc, ek = load_shape(job["enclosure"])
        part, pk = load_shape(job["part"])
        dx, dy, dz = job.get("offset", [0.0, 0.0, 0.0])
        part.translate(FreeCAD.Vector(dx, dy, dz))
        inter = enc.common(part)
        inter_vol = inter.Volume if not inter.isNull() else 0.0
        dist = enc.distToShape(part)[0]
        eb, pb = enc.BoundBox, part.BoundBox
        result.update({
            "enclosure": describe(enc, ek),
            "part": describe(part, pk),
            "offset": [dx, dy, dz],
            "interference_volume_mm3": round(inter_vol, 3),
            "min_clearance_mm": round(dist, 3),
            "part_outside_enclosure_bbox": bool(
                pb.XMin < eb.XMin or pb.YMin < eb.YMin or pb.ZMin < eb.ZMin
                or pb.XMax > eb.XMax or pb.YMax > eb.YMax or pb.ZMax > eb.ZMax
            ),
        })
        if inter_vol > 0 and not inter.isNull():
            ib = inter.BoundBox
            result["interference_bbox_min"] = [round(ib.XMin, 3), round(ib.YMin, 3), round(ib.ZMin, 3)]
            result["interference_bbox_max"] = [round(ib.XMax, 3), round(ib.YMax, 3), round(ib.ZMax, 3)]

    elif job["action"] == "to-step":
        s, k = load_shape(job["input"])
        s = s.removeSplitter() if hasattr(s, "removeSplitter") else s
        s.exportStep(job["output"])
        back = Part.Shape()
        back.read(job["output"])
        result.update({"input": describe(s, k), "output_step": describe(back, "brep")})

    else:
        raise ValueError("unknown action")
    result["ok"] = True
except Exception as exc:
    result["error"] = str(exc)
    result["trace"] = traceback.format_exc().splitlines()[-5:]

with open(job["result"], "w", encoding="utf-8") as fh:
    json.dump(result, fh, ensure_ascii=False)
