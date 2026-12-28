"""One captured C18 timber texture diagnostic, restricted to isolated RPCS3 data."""
import gzip
import argparse
import hashlib
import json
from PIL import Image,ImageDraw
from world_census import ROOT
from infamous_xpp_textures.xpp import parse_xpp
from infamous_xpp_textures.decode import iter_textures
from infamous_xpp_textures.heap import chain_size,align_up
from infamous_xpp_textures.pack import pack_replacements
from infamous_xpp_textures.validation import compare_xpp
from infamous_xpp_textures.psarc import extract_entry,rebuild_archive,read_manifest,iter_archive_entries


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def chains(raw):
    return {i:bytes(heap[r.heap_offset:r.heap_offset+align_up(chain_size(r.base_format,r.width,r.height,r.mips))*r.faces])
            for i,r,heap in iter_textures(raw,parse_xpp(raw,len(raw))) if not r.reason}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--texture',type=int,choices=[11,57],default=11)
    parser.add_argument('--name',default='c18-timber-checker-01')
    args=parser.parse_args()
    if not args.name.replace('-','').isalnum():raise ValueError('Simple experiment name required')
    texture_index=args.texture
    out=ROOT/'staging/v0.3.2/experiments'/args.name
    if out.exists():raise ValueError('Preserve existing experiment')
    original=ROOT/'backups/pre-v03-test/archives/infamous2.psarc_s'
    expected='6aa4fc3c1cd6d7c0f6e7c9bddf54bdf9039693bb52fc5dc0fa888c7be60a4c4e'
    if sha(original)!=expected:raise ValueError('Protected source archive mismatch')
    raw=extract_entry(original,'/C18.xpp')
    reference=(ROOT/'staging/v0.3.2/C18/original/C18.xpp').read_bytes()
    if raw!=reference:raise ValueError('Staged source mismatch')
    i,rec,heap=next(t for t in iter_textures(raw,parse_xpp(raw,len(raw))) if t[0]==texture_index)
    original_chain=bytes(heap[rec.heap_offset:rec.heap_offset+chain_size(rec.base_format,rec.width,rec.height,rec.mips)])
    capture_path=ROOT/'staging/v0.3.1/captures/BCUS98119_20261127194942_capture.rrc.gz'
    capture=gzip.decompress(capture_path.read_bytes())
    index=json.loads((ROOT/'reports/v0.3.1/rsx-capture-index.json').read_text())
    prefix_hashes={p['bytes']:hashlib.sha256(original_chain[:p['bytes']]).hexdigest()
                   for p in index['payloads'].values() if 32768<=p['bytes']<=len(original_chain)}
    matches=[(key,p) for key,p in index['payloads'].items() if p['bytes'] in prefix_hashes and p['sha256']==prefix_hashes[p['bytes']]]
    if len(matches)!=1:raise ValueError('Need one exact full captured texture payload')
    key,payload=matches[0]
    if capture[payload['capture_offset']:payload['capture_offset']+payload['bytes']]!=original_chain[:payload['bytes']]:
        raise ValueError('Capture payload mismatch')
    block_ids={int(k) for k,b in index['memory_blocks'].items() if b['data_state']==int(key)}
    commands=[c['index'] for c in index['commands'] if block_ids.intersection(c['memory_refs'])]
    image=Image.new('RGBA',(rec.width,rec.height));draw=ImageDraw.Draw(image)
    for y in range(0,rec.height,32):
        for x in range(0,rec.width,32):
            draw.rectangle((x,y,x+31,y+31),fill=(255,0,255,255) if (x//32+y//32)%2 else (255,255,0,255))
    candidate=pack_replacements(raw,{texture_index:(rec.width,rec.height,image.tobytes())})
    before,after=chains(raw),chains(candidate)
    changed=[i for i in before if before[i]!=after[i]]
    audit=compare_xpp(raw,candidate)
    if changed!=[texture_index] or len(candidate)!=len(raw) or audit['structural_status']!='pass':
        raise ValueError('Single same-size texture contract failed')
    out.mkdir(parents=True);(out/'C18.xpp').write_bytes(candidate);image.save(out/'diagnostic-texture.png')
    result=out/'infamous2.psarc_s'
    rebuild_archive(original,result,{'/C18.xpp':candidate},require_all=True,compression_level=1)
    if read_manifest(original)!=read_manifest(result):raise ValueError('Manifest changed')
    changed_entries=[];count=0
    for (old_name,old),(new_name,new) in zip(iter_archive_entries(original),iter_archive_entries(result),strict=True):
        if old_name!=new_name:raise ValueError('Entry order changed')
        if old!=new:
            if old_name!='/C18.xpp' or new!=candidate:raise ValueError('Unexpected payload change')
            changed_entries.append(old_name)
        count+=1
    if changed_entries!=['/C18.xpp']:raise ValueError('Unexpected changed entries')
    target=ROOT/'staging/v0.3.2/rpcs3-isolated/dev_hdd0/game/BCUS98119/USRDIR/cache/psarc/install2/infamous2.psarc_s'
    if sha(target)!=expected:raise ValueError('Isolated target is not original')
    contract=dict(status='offline-audit-pass',archive_slot=2,source=str(target),backup=str(original),
                  candidate=str(result),original_sha256=expected,candidate_sha256=sha(result),
                  changed_entries=changed_entries,unchanged_entries=count-1,runtime_verified=False)
    (out/'deployment-contract.json').write_text(json.dumps(contract,indent=2))
    receipt=dict(cell='C18',texture_index=texture_index,texture_name='WF_wood_6000.psd' if texture_index==11 else 'WF_sign_0119.psd',
                 source_package_sha256=hashlib.sha256(raw).hexdigest(),candidate_package_sha256=hashlib.sha256(candidate).hexdigest(),
                 source_chain_sha256=hashlib.sha256(original_chain).hexdigest(),capture_sha256=index['capture_sha256'],
                 native_chain_bytes=len(original_chain),full_captured_texture_payload_bytes=payload['bytes'],
                 native_tail_bytes_not_captured=len(original_chain)-payload['bytes'],captured_payload_id=int(key),captured_command_references=commands,
                 changed_texture_indices=changed,structural_validation=audit,
                 interpretation='One captured timber texture changed in isolated archive only; visible surface identity requires runtime confirmation',runtime_verified=False)
    (out/'edit.json').write_text(json.dumps(receipt,indent=2))
    print(json.dumps(contract,indent=2));print('EXACT CAPTURE PAYLOAD',payload['bytes'],'NATIVE CHAIN',len(original_chain),'DRAW REFERENCES',len(commands))


if __name__=='__main__':main()
