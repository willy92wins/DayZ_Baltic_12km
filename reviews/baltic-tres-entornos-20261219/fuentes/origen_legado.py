from pathlib import Path
import os,json
root=Path('E:/DayZ-Baltic-Archive')
for q in (root,root/'build-archive-20261127',root/'checkpoint-v29-2026-10-02',root/'limpieza-20261213'):
 assert q.is_dir()and not q.is_junction()and q.resolve()==q.absolute()
for f in (root/'build-archive-20261127/INDEX.md',root/'checkpoint-v29-2026-10-02/README.md'):
 with f.open('r',encoding='utf-8-sig',errors='replace') as a:print(f.name,a.read(1120),flush=True)
d=Path('E:/DayZ-Baltic-Build')
if d.is_dir()and not d.is_symlink()and not d.is_junction()and d.resolve()==d:
 with os.scandir(d)as it:ns=[e.name for e in it if e.is_dir(follow_symlinks=False)]
 print(len(ns),'Cajas',','.join(sorted(ns))[:1626],flush=True)
else:print('directorio E de trabajo ausente o enlazado')
