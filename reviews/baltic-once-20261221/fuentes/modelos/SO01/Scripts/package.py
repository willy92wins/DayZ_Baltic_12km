"""Create and read back the release ZIP."""
from pathlib import Path
import sys,zipfile,hashlib,json
from PIL import Image
root=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
dest=Path(sys.argv[1])
files=[root/'Ficha.md',root/'qa/verificacion.json']
for name in ['Capturas','Modelo','Referencias','Arte','Scripts','Fuente/blt_once_so01','@blt_once_so01']:
    files+=sorted(p for p in (root/name).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
assert 'REOPEN_OK' in (root/'qa/reopen.log').read_text(encoding='utf-8-sig',errors='replace')
report=json.loads((root/'qa/verificacion.json').read_text(encoding='utf8'))
assert report['PBO_SHA256']==sha((root/'@blt_once_so01/Addons/blt_once_so01.pbo').read_bytes())
for n in ('01-Fachada','02-Patio','03-Interior','04-Detalle'):
    with Image.open(root/'Capturas'/(n+'.jpg')) as im:assert im.size==(1440,810);im.verify()
tmp=dest.with_suffix('.partial')
with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    for p in files:z.write(p,p.relative_to(root).as_posix())
with zipfile.ZipFile(tmp) as z:
    assert not z.testzip() and len(set(z.namelist()))==len(files)
    for p in files:assert z.read(p.relative_to(root).as_posix())==p.read_bytes()
tmp.replace(dest)
print(dest,len(files),sha(dest.read_bytes()))


