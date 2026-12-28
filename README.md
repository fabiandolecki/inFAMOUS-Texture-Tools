# inFAMOUS · Texture Tools

Inspect texture references and material assignments for BCUS98119. Start with [texture_sheet.py](tools/texture_sheet.py) and the [map research log](https://github.com/fabiandolecki/inFAMOUS-Map-Progress).

## Scope

This snapshot preserves the original tools and tests layout. Shared Python imports are copied into tools. Some scripts depend on local project settings, staged files, Blender or capture data excluded from Git. Review paths before running scripts that write files.

## Primary tools

- [audit_sign_archive.py](tools/audit_sign_archive.py)
- [build_c18_material_test.py](tools/build_c18_material_test.py)
- [build_sign_patch.py](tools/build_sign_patch.py)
- [export_neon_reference.py](tools/export_neon_reference.py)
- [find_texture_copies.py](tools/find_texture_copies.py)
- [inspect_neon_target.py](tools/inspect_neon_target.py)
- [inspect_requested_textures.py](tools/inspect_requested_textures.py)
- [texture_sheet.py](tools/texture_sheet.py)
- [trace_sign_material.py](tools/trace_sign_material.py)

## Local setup

Open PowerShell in the repository root. Create a Python environment with `python -m venv .venv` and activate it with `.\.venv\Scripts\Activate.ps1`. Check the imports of the selected script for optional libraries. Blender scripts require Blender’s Python environment. Keep local inputs in the relative staging layout expected by each script. Generated reports, exports and game data stay outside Git.

### Sign artwork

Install Pillow with `python -m pip install Pillow`. The renderer looks for Arial Bold under the Windows Fonts folder. To choose your own copy, set `$env:AFTERSHOCK_FONT = (Resolve-Path ./local/arialbd.ttf).Path` before running the script. Do not commit font files.
