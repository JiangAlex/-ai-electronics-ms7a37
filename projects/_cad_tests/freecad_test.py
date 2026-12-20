# FreeCAD headless test (spec §11.2 / §15-D): box, boolean cut, STEP/STL export, STEP re-import.
import os
import FreeCAD
import Part
import Mesh

OUT = os.path.dirname(os.path.abspath(__file__))
step_path = os.path.join(OUT, "freecad_box.step")
stl_path = os.path.join(OUT, "freecad_box.stl")

doc = FreeCAD.newDocument("cad_test")
outer = Part.makeBox(60, 35, 12)
inner = Part.makeBox(56.8, 31.8, 12, FreeCAD.Vector(1.6, 1.6, 1.6))
shell = outer.cut(inner)
obj = doc.addObject("Part::Feature", "Shell")
obj.Shape = shell
doc.recompute()

Part.export([obj], step_path)
Mesh.export([obj], stl_path)

reimported = Part.Shape()
reimported.read(step_path)

print("FREECAD_VERSION", ".".join(FreeCAD.Version()[:3]))
print("SHELL_VOLUME_MM3", round(shell.Volume, 2))
print("STEP_BYTES", os.path.getsize(step_path))
print("STL_BYTES", os.path.getsize(stl_path))
print("REIMPORT_VALID", reimported.isValid(), "SOLIDS", len(reimported.Solids), "VOLUME_MM3", round(reimported.Volume, 2))
