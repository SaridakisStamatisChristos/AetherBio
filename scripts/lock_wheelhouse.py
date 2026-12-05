"""Derive hash locks and wheel license inventory from actual resolved native wheels."""
from __future__ import annotations
import argparse,email,json,hashlib,platform,sys,zipfile
from pathlib import Path

def main():
    p=argparse.ArgumentParser();p.add_argument('wheelhouse',type=Path);p.add_argument('output',type=Path);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True);records={}
    for path in sorted(a.wheelhouse.glob('*.whl')):
        with zipfile.ZipFile(path) as z:
            name=next(k for k in z.namelist() if k.endswith('.dist-info/METADATA'));m=email.message_from_bytes(z.read(name));n=m['Name'].lower().replace('_','-');v=m['Version'];sha=hashlib.sha256(path.read_bytes()).hexdigest()
            if n in records:raise ValueError('wheelhouse must contain exactly one wheel per package: '+n)
            records[n]={'name':m['Name'],'version':v,'wheel':path.name,'sha256':sha,'license_expression':m.get('License-Expression'),'license_metadata':m.get('License'),'license_classifiers':[c for c in m.get_all('Classifier',[]) if c.startswith('License ::')],'license_files':[k for k in z.namelist() if '.dist-info/licenses/' in k or k.endswith('.dist-info/LICENSE')]}
    if not records:raise ValueError('empty wheelhouse')
    label=platform.system().lower()+'-py'+str(sys.version_info.major)+str(sys.version_info.minor)
    lines=['# Actual native wheel hashes; regenerate only via explicit reviewed qualification.']+[f"{n}=={v['version']} --hash=sha256:{v['sha256']}" for n,v in sorted(records.items()) if n!='aetherbio']
    (a.output/(label+'.txt')).write_text('\n'.join(lines)+'\n',encoding='utf-8');(a.output/(label+'-inventory.json')).write_text(json.dumps({'platform':platform.platform(),'python':sys.version,'packages':list(records.values()),'review_status':'machine-extracted metadata; manual redistribution review required'},indent=2)+'\n',encoding='utf-8')
    sbom={'bomFormat':'CycloneDX','specVersion':'1.5','version':1,'components':[{'type':'library','name':v['name'],'version':v['version'],'purl':'pkg:pypi/'+n+'@'+v['version'],'hashes':[{'alg':'SHA-256','content':v['sha256']}],**({'licenses':[{'expression':v['license_expression']}]} if v['license_expression'] else {})} for n,v in sorted(records.items())]}
    (a.output/(label+'-sbom.json')).write_text(json.dumps(sbom,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()
