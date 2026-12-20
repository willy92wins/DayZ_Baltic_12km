from pathlib import Path
import os,json,stat,collections,zipfile,datetime
e=Path(__file__).resolve().parents[1]/'evidencia'
b=Path('E:/DayZ-Baltic-Build')
arc=Path('E:/DayZ-Baltic-Archive')
def seguro(p):
 return p.is_dir()and not p.is_symlink()and not p.is_junction()and p.resolve()==p.absolute()
def normal(p):
 for a in os.scandir(p):
  f=a.stat(follow_symlinks=False)
  if f.st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT:continue
  yield a,f
def simple(p,lim=150000000):
 rec={}
 for v,f in normal(p):
  if not v.is_file(follow_symlinks=False)or f.st_size<lim:continue
  rec[v.name]=[f.st_size,datetime.datetime.fromtimestamp(f.st_mtime).isoformat()[:19]]
 return rec
assert seguro(b)and seguro(arc)
for part in ['build-archive-20261127','limpieza-20261213']:
 assert seguro(arc/part)
base=arc/'build-archive-20261127'
lista=json.loads((base/'targets.json').read_text('utf-8-sig'))
partes={}
for q in sorted(base.glob('*.partial')):
 assert q.is_file()and not q.is_junction()and not q.is_symlink()and q.resolve().parent==base
 if q.stat().st_size==0:continue
 rel=q.name.removesuffix('.zip.partial').replace('__','/')
 origin=b/rel
 match=[v for v in lista if Path(v['path'])==origin]
 data0=(base/q.name.removesuffix('.partial')).with_suffix('.zip.estado.json')
 package=q.with_suffix('')
 partes[q.name]=dict(archivo=q.name,horafecha=datetime.datetime.fromtimestamp(q.stat().st_mtime).isoformat(),bytes=q.stat().st_size,resto=match,origen=seguro(origin),nombre=origin.as_posix(),zip0=package.is_file(),status=data0.is_file())
 print(q.name,str(match[0]['fila'] if match else ''),partes[q.name]['origen'],partes[q.name]['zip0'],partes[q.name]['horafecha'],flush=True)
prior=arc/'limpieza-20261213'
rows={}
for i,f in normal(prior):
 if i.is_dir(follow_symlinks=False) and i.name.startswith('rios-'):
  d=Path(i.path)/'package'
  if seguro(d):rows[i.name]=[t.name for t,v in normal(d)if t.is_file(follow_symlinks=False)]
print('Ríos',len(rows),[(k,rows[k]) for k in ('rios-L','rios-ZD','rios-N')if k in rows],flush=True)
(e/'estado_retiros_pendientes.json').write_text(json.dumps(dict(paquetes=rows,incompletos=partes),ensure_ascii=False,indent=2),'utf8')
fund={}
for u,v in normal(b):
 if not u.is_dir(follow_symlinks=False):continue
 if not (u.name.startswith('baltic-')and ('202611'in u.name or '202612'in u.name)):continue
 d=Path(u.path)
 roots=[a.name for a,f in normal(d)if a.is_dir(follow_symlinks=False)]
 files=simple(d)
 for n in roots:
  if n.lower()in('package','packages','salida','mod','preview','out','private','privado','addons','build','paquete','result','deploy','output','public','publicado','playable','deployable','build-output'):
   files.update({n+'/'+k:t for k,t in simple(d/n).items()})
 fund[u.name]=dict(grandes=files,raices=roots[:20])
(e/'inventario_recientes_E.json').write_text(json.dumps(fund,ensure_ascii=False,indent=2),'utf8')
stats=collections.Counter();cases=collections.Counter()
for f in fund.values():
 for n,(t,d) in f['grandes'].items():
  name=Path(n).suffix.lower();stats[name]+=t;cases[name]+=1
print('Vistas',len(fund),'principales',dict(cases),'GiB',{n:round(t/2**30,2)for n,t in stats.items()},flush=True)
