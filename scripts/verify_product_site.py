"""Publish only HTML and API discovery belonging to one tested product ZIP."""
import argparse,hashlib,json
from pathlib import Path
import zipfile

def verified_site(archive,html,output,expected_engine):
    html=Path(html).read_bytes()
    with zipfile.ZipFile(archive) as z:
        manifest=json.loads(z.read('ONEOWNER-MANIFEST.json'))
        if manifest['upstream_commit']!=expected_engine:raise ValueError('Unexpected tested engine pin')
        if hashlib.sha256(html).hexdigest()!=manifest['standalone_sha256']:raise ValueError('HTML differs from tested ZIP')
        selected={name:z.read(name) for name in ['OneOwner.html','ONEOWNER-API.json','ONEOWNER-LLMS.txt']}
        for name,data in selected.items():
            if hashlib.sha256(data).hexdigest()!=manifest['files'].get(name):raise ValueError('Selected artifact hash mismatch: '+name)
        if selected['OneOwner.html']!=html:raise ValueError('Mixed application artifacts')
        info=json.loads(selected['ONEOWNER-API.json'])
        if info['upstream']['commit']!=expected_engine:raise ValueError('API discovery pin differs from runtime')
    out=Path(output);(out/'.well-known').mkdir(parents=True,exist_ok=True)
    (out/'index.html').write_bytes(html);(out/'.well-known/oneowner.json').write_bytes(selected['ONEOWNER-API.json']);(out/'llms.txt').write_bytes(selected['ONEOWNER-LLMS.txt']);(out/'.nojekyll').touch()
    return {'engine':expected_engine,'html_sha256':hashlib.sha256(html).hexdigest(),'api_sha256':hashlib.sha256(selected['ONEOWNER-API.json']).hexdigest()}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--archive',required=True);p.add_argument('--html',required=True);p.add_argument('--output',required=True);p.add_argument('--expected-engine',required=True);a=p.parse_args();print(json.dumps(verified_site(a.archive,a.html,a.output,a.expected_engine),indent=2))
