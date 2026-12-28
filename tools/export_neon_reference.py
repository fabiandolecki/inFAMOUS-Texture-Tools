"""Export the chosen A32 building as local diagnostic geometry, not integration."""
import json
from PIL import Image
from world_census import ROOT
from infamous_xpp_textures.mesh import export_glb

data=json.loads((ROOT/'reports/v0.3.0/A32-target.json').read_text()); raw=(ROOT/'staging/v0.3.0/A32/original/A32.xpp').read_bytes()
wrappers=data['package']['identity_wrappers']; owner=next(w for w in wrappers if w['name']=='WF_BFP_G_1001'); end=min(w['offset'] for w in wrappers if w['offset']>owner['offset'])
sections=[s for s in data['package']['static_sections'] if owner['offset']<=s['record_offset']<end]
out=ROOT/'exports/v0.3.0'; out.mkdir(parents=True,exist_ok=True); Image.new('RGBA',(4,4),(160,160,160,255)).save(out/'neutral.png')
export_glb(raw,out/'A32-WF_BFP_G_1001.glb',record_offsets={s['record_offset'] for s in sections},texture_path=out/'neutral.png')
print('REFERENCE SECTIONS',len(sections))
