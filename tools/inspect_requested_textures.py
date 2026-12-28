"""Extract labelled texture candidates from cells observed in the file trace."""
import hashlib
import json
import math
import re
import struct
from world_census import ROOT
from native_world_editor import source_for
from infamous_xpp_textures.psarc import extract_entry
from infamous_xpp_textures.xpp import parse_xpp
from infamous_xpp_textures.decode import iter_textures,decode_level
from PIL import Image,ImageDraw


def main():
    names=(ROOT/'staging/disc-files/PS3_GAME/USRDIR/cache/oid_manifest.txt').read_text().splitlines()
    census=json.loads((ROOT/'reports/v0.2.0/world-census.json').read_text())['packages']
    all_records=[]
    for cell in ['C14','C15','C18']:
        archive,entry=source_for(cell); raw=extract_entry(archive,entry)
        expected=next(p['sha256'] for p in census if p['entry']==entry)
        if hashlib.sha256(raw).hexdigest()!=expected: raise ValueError('Original source mismatch')
        out=ROOT/'staging/v0.3.2'/cell/'original';out.mkdir(parents=True,exist_ok=True)
        package=out/f'{cell}.xpp'
        if package.exists() and package.read_bytes()!=raw: raise ValueError('Preserve original staged cell')
        if not package.exists(): package.write_bytes(raw)
        output=ROOT/'exports/v0.3.2/textures'/cell;output.mkdir(parents=True,exist_ok=True)
        selected=[]
        for index,rec,heap in iter_textures(raw,parse_xpp(raw,len(raw))):
            oid=struct.unpack_from('>I',rec.raw,0x20)[0]
            name=names[oid] if oid<len(names) else '(unresolved)'
            row=dict(cell=cell,index=index,oid=oid,name=name,width=rec.width,height=rec.height)
            all_records.append(row)
            if rec.reason or not re.search('sign|board|dock|wood|plank|parking',name,re.I):continue
            w,h,rgba,_=decode_level(rec,heap,0,rec.heap_offset)
            image=Image.frombytes('RGBA',(w,h),bytes(rgba));image.save(output/f'{cell}.{index}.mip0.png')
            selected.append((row,image))
        sheet=Image.new('RGB',(1200,math.ceil(len(selected)/6)*200),'#26323c');draw=ImageDraw.Draw(sheet)
        for i,(row,image) in enumerate(selected):
            x=(i%6)*200;y=(i//6)*200;thumb=image.copy();thumb.thumbnail((190,145));sheet.paste(thumb,(x+(200-thumb.width)//2,y),thumb)
            draw.text((x+4,y+148),str(row['index'])+' '+row['name'][:28],fill='white')
        sheet.save(output/'candidates.png');print(cell,'textures',len(selected),flush=True)
    (ROOT/'reports/v0.3.2/requested-textures.json').write_text(json.dumps(all_records,indent=2))


if __name__=='__main__':main()
