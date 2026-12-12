---
name: blendergis-geospatial
description: Import and validate georeferenced terrain, OpenStreetMap roads and buildings, DEM/GeoTIFF rasters and Shapefiles into Blender using the pinned BlenderGIS add-on; preserve coordinate reference systems and geospatial provenance. Use for GIS-backed 3D landscapes, physical scale cityscapes and location-correct Blender environments.
---

> Agent Company OS: this is a specialist owned by `developer` (Gate 5). Respect approved architecture, design, research boundaries, QA and publishing controls. This skill does not change existing motion/physics algorithms or create a second review gate.

# BlenderGIS — geospatial 3D environments

BlenderGIS is an external Blender Python add-on (GPLv3), **not** a standalone OS runtime or a proprietary agent skill. The source code is deliberately not vendored into this portable skill pack. See [reviewed source](references/SOURCE.md).

## Scope and dependencies

1. Use BlenderGIS where real geography matters: heightfield meshes from DEM/GeoTIFF/ESRI ASCII grid, Shapefile vector data, geotagged textures, OSM streets/buildings, georeferenced camera/object coordinates and terrain analysis. For purely fictional locations or standalone character modeling, use the core 3D skill instead.
2. Confirm Blender version, addon version and actual environment capabilities. At the reviewed upstream commit, BlenderGIS declares Blender `>=2.83`; version-specific compatibility and optional GDAL, PyProj, Pillow and ImageIO functionality must be checked on the actual host. The OpenTopography elevation provider requires a personal API key. Network map imports require connectivity, attribution and compliance with provider rate limits and licensing. Never commit keys, tokens or confidential coordinates.
3. Pin add-on source to Git commit `2add45ffec547f419cc77563a7fe976fd6c8f0c4` and validate its checksum before local install. Do not auto-update, run unknown setup scripts, or change Blender preferences without an authorized install request. When installed in Blender 5.3, smoke-test addon enablement and the expected `bpy.ops.importgis.osm_file` registration first. No claim about GeoTIFF/GDAL or live OSM without running that specific functional test.
4. For an import, record geographic CRS/EPSG and target Blender scene CRS, vertical datum, pixel-to-unit conversion, coordinate origin, source timestamp and permission. Check axis orientation, elevation range, geometry density, bounding box/area, and spatial alignment against source control points. Compare the Blender mesh to GIS values, not screenshots alone. Keep a georeferenced source and editable `.blend` file plus exported glTF when necessary.
5. Review the final result from at least two cameras and confirm no terrain seams, missing road/building geometry, floating meshes, misaligned map layers or incorrect real-world scale. Note whether the Blender render is a geospatially validated model or a purely visual approximation.

## Verification and handoff

Run headless Blender addon enablement and a local fixture import for supported formats; use separate online tests only where licensed data, valid keys and stable service are available. Mark unexercised dependencies `NOT_RUN` or `BLOCKED`. Deliver pinned source hash, CRS/units, import logs, render evidence and a terrain comparison table to canonical QA. No unsupported claim that all GIS importers are working.
