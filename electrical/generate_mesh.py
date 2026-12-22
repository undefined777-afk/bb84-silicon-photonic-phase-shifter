import gmsh
from pathlib import Path

from config import (
    nm,
    x_min,
    x_max,
    x_rib_left,
    x_rib_right,
    x_junction,
    y_bottom,
    y_slab,
    y_top,
)

# Initialize Gmsh model
gmsh.initialize()
gmsh.model.add("pn_rib_waveguide")

# Geometry vertices (x, y, mesh spacing)
vertices = [
    (x_min, y_bottom, 20 * nm),
    (x_max, y_bottom, 20 * nm),
    (x_max, y_slab, 20 * nm),
    (x_rib_right, y_slab, 5 * nm),
    (x_rib_right, y_top, 5 * nm),
    (x_rib_left, y_top, 5 * nm),
    (x_rib_left, y_slab, 5 * nm),
    (x_min, y_slab, 20 * nm),
]

# Create points and store their tags
points = []

for x, y, spacing in vertices:
    point_tag = gmsh.model.geo.addPoint(x, y, 0, spacing)
    points.append(point_tag)

# Create lines connecting the points
lines = []

for i in range(len(points)):
    startTag = points[i]
    endTag = points[(i + 1) % len(points)]
    line_tag = gmsh.model.geo.addLine(startTag, endTag)
    lines.append(line_tag)

# Create the silicon surface
loop = gmsh.model.geo.addCurveLoop(lines)
surface = gmsh.model.geo.addPlaneSurface([loop])

# Synchronize CAD geometry with Gmsh model
gmsh.model.geo.synchronize()

# Silicon domain
silicon_tag = gmsh.model.addPhysicalGroup(2, [surface])
gmsh.model.setPhysicalName(2, silicon_tag, "silicon")

# Left contact
anode_tag = gmsh.model.addPhysicalGroup(1, [lines[7]])
gmsh.model.setPhysicalName(1, anode_tag, "anode")

# Right contact
cathode_tag = gmsh.model.addPhysicalGroup(1, [lines[1]])
gmsh.model.setPhysicalName(1, cathode_tag, "cathode")

# Create rectangular mesh refinement field
field = gmsh.model.mesh.field.add("Box")

# Mesh spacing inside and outside refinement region
gmsh.model.mesh.field.setNumber(field, "VIn", 1 * nm)
gmsh.model.mesh.field.setNumber(field, "VOut", 20 * nm)

# Horizontal boundaries (50 nm on either side of junction)
gmsh.model.mesh.field.setNumber(field, "XMin", x_junction - 50 * nm)
gmsh.model.mesh.field.setNumber(field, "XMax", x_junction + 50 * nm)

# Vertical boundaries (full silicon thickness)
gmsh.model.mesh.field.setNumber(field, "YMin", y_bottom)
gmsh.model.mesh.field.setNumber(field, "YMax", y_top)

# Z boundaries enclosing the 2D plane
gmsh.model.mesh.field.setNumber(field, "ZMin", -nm)
gmsh.model.mesh.field.setNumber(field, "ZMax", nm)

# Apply mesh refinement field
gmsh.model.mesh.field.setAsBackgroundMesh(field)

# DEVSIM-compatible mesh format (MSH 2.2 ASCII)
gmsh.option.setNumber("Mesh.MshFileVersion", 2.2)
gmsh.option.setNumber("Mesh.Binary", 0)

# Generate 2D triangular mesh
gmsh.model.mesh.generate(2)

# Define output path relative to script location
output = Path(__file__).parent / "pn_rib.msh"

# Export mesh
gmsh.write(str(output))

# Release Gmsh resources
gmsh.finalize()