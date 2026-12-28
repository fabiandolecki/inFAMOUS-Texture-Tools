"""Stage a developer-map-selected cell and list its native scene records."""
import json
from pathlib import Path
from world_census import ROOT,inspect
from native_scene import parse_records
from infamous_xpp_textures.psarc import extract_entry


def main():
    inventory=json.loads((ROOT/'reports/game-inventory.json').read_text()); entry='/A32.xpp'
    archive=next(Path(a['path']) for a in inventory['archives'] if entry in a['entries'])
    raw=extract_entry(archive,entry); out=ROOT/'staging/v0.3.0/A32/original'; out.mkdir(parents=True,exist_ok=True)
    dest=out/'A32.xpp'
    if dest.exists(): assert dest.read_bytes()==raw
    else: dest.write_bytes(raw)
    names=(ROOT/'staging/disc-files/PS3_GAME/USRDIR/cache/oid_manifest.txt').read_text().splitlines()
    package=inspect(raw,names); parsed,records=parse_records(raw,names,'a32')
    selected=[{'index':r.index,'instance':names[r.instance_oid],'resource':names[r.resource_oid],'position':r.translation,'basis':r.basis} for r in records]
    report={'entry':entry,'archive':str(archive),'package':package,'scene_records':selected,'developer_map_location':'candidate northeast Neon pier from GDC 2010 slide 21; retail binding unverified','runtime_binding_verified':False}
    (ROOT/'reports/v0.3.0/A32-target.json').write_text(json.dumps(report,indent=2)+'\n')
    print('ARCHIVE',archive,'RECORDS',len(records),'SECTIONS',len(package['static_sections']))
    print(json.dumps([r for r in selected if any(s in r['resource'].lower() for s in ('core','hospital','dock','pier','building','warehouse'))],indent=2)[:9500])


if __name__=='__main__': main()
