"""Locate heuristic material references to the edited sign in the A16 mesh data."""

import json
from pathlib import Path
import struct
import sys

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "vendor/infamous-xpp-textures/src"))


def main():
    from infamous_xpp_textures.heap import read_records
    from infamous_xpp_textures.mesh import find_mesh_sections, export_glb
    from infamous_xpp_textures.xpp import parse_xpp

    data = (PROJECT / "staging/A16/original/A16.xpp").read_bytes()
    pkg = parse_xpp(data, len(data))
    names = (PROJECT / "staging/disc-files/PS3_GAME/USRDIR/cache/oid_manifest.txt").read_text(encoding="utf-8", errors="replace").splitlines()
    descriptors = read_records(data, pkg)
    sign = next(r for r in descriptors if r.index == 66)
    sign_oid = struct.unpack_from(">I", sign.raw, 0x20)[0]
    matches = []
    for section in find_mesh_sections(data, pkg):
        end = min(pkg.data_size, section.material_offset + 0x400)
        offsets = [offset for offset in range(section.material_offset, end - 3, 4)
                   if struct.unpack_from(">I", data, pkg.data_offset + offset)[0] == sign_oid]
        if offsets:
            matches.append({"record_offset": hex(section.record_offset), "object_oid": section.oid,
                            "candidate_object_name": names[section.oid] if section.oid < len(names) else None,
                            "material_offset": hex(section.material_offset),
                            "reference_offsets": [hex(o) for o in offsets],
                            "vertex_count": section.vertex_count, "triangles": section.triangle_count,
                            "stored_bounds": section.bounds})
    report = {"texture_index": 66, "texture_oid": sign_oid,
              "candidate_texture_name": names[sign_oid], "material_window_matches": matches,
              "binding_confidence": "heuristic only: matching an OID within 0x400 bytes can include neighboring material records",
              "world_instance_locations_proved": False, "runtime_appearance_verified": False}
    (PROJECT / "reports/sign-material-trace.json").write_text(json.dumps(report, indent=2) + "\n")
    exact_small = [m for m in matches if m["vertex_count"] <= 8 and m["triangles"] <= 4]
    if exact_small:
        out = PROJECT / "exports/sign-diagnostics/candidate-sign-surfaces.glb"
        info = export_glb(data, out, record_offsets={int(m["record_offset"], 16) for m in exact_small},
                          texture_path=PROJECT / "exports/A16/A16.66.mip0.png")
        report["diagnostic_export"] = info
        (PROJECT / "reports/sign-material-trace.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"texture_oid": sign_oid, "candidate_texture_name": names[sign_oid],
                      "material_window_matches": len(matches), "small_candidate_surfaces": exact_small,
                      "runtime_appearance_verified": False}, indent=2))


if __name__ == "__main__":
    main()
