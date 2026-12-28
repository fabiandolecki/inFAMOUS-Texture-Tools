"""Find exact copies of one resource OID in original archives; no engine precedence claim."""
import hashlib
import json
import struct
from world_census import ROOT
from infamous_xpp_textures.psarc import iter_archive_entries
from infamous_xpp_textures.xpp import parse_xpp
from infamous_xpp_textures.heap import read_records


def main():
    reference=(ROOT/'staging/v0.3.2/C18/original/C18.xpp').read_bytes(); parsed=parse_xpp(reference,len(reference))
    rec=next(r for r in read_records(reference,parsed) if r.index==11)
    oid=struct.unpack_from('>I',rec.raw,0x20)[0]
    target_chain=reference[parsed.data_offset+rec.data_addr:parsed.data_offset+rec.data_addr+rec.chain_bytes]
    target_hash=hashlib.sha256(target_chain).hexdigest();matches=[];errors=[]
    archives=[ROOT/'backups/pre-sign-test/archives/infamous1.psarc_s',ROOT/'backups/pre-v03-test/archives/infamous2.psarc_s']
    for archive in archives:
        count=0
        for entry,raw in iter_archive_entries(archive):
            if not raw.startswith(b'PACK'):continue
            try:
                p=parse_xpp(raw,len(raw)); records=read_records(raw,p)
                for r in records:
                    if struct.unpack_from('>I',r.raw,0x20)[0]!=oid:continue
                    chain=raw[p.data_offset+r.data_addr:p.data_offset+r.data_addr+r.chain_bytes]
                    matches.append(dict(archive=archive.name,entry=entry,index=r.index,oid=oid,
                                        chain_bytes=len(chain),sha256=hashlib.sha256(chain).hexdigest(),
                                        exact_original_copy=chain==target_chain))
            except ValueError as exc:
                errors.append(dict(entry=entry,error=str(exc)))
            count+=1
        print(archive.name,'PACK entries inspected',count,flush=True)
    result=dict(oid=oid,resource_name='WF_wood_6000.psd',target_sha256=target_hash,copies=matches,parse_errors=errors,
                registration_order_verified=False)
    (ROOT/'reports/v0.3.2/timber-texture-copies.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
