# BlenderGIS upstream source

- Repository: https://github.com/domlysz/BlenderGIS
- Reviewed master commit: `2add45ffec547f419cc77563a7fe976fd6c8f0c4`
- Add-on module `__init__.py` SHA-256: `cfdc095101763dce5a62f33b224b04a57b921f1197558935ea7ddfa5e64c2838`
- `LICENSE` SHA-256: `3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986`
- License: GNU GPL v3 (full license in upstream repository). No add-on code is redistributed within this source-only skill pack.
- Declared Blender minimum: 2.83; `bl_info` version: 2.2.14 at this reviewed commit.

Reference documentation: https://github.com/domlysz/BlenderGIS/wiki

Local addon installation (after reviewing the pinned source) uses a repository checkout with `__init__.py` and its adjacent `core/`, `operators/`, `clients/`, `icons/` modules as a single Blender `scripts/addons/BlenderGIS` directory. Installing the skill alone does not make BlenderGIS available inside Blender. Pin external dependencies, and explicitly test each importer required by a task. OpenTopography elevation queries require an API key; requests to any basemap/OSM service must honor source attribution and provider conditions.
