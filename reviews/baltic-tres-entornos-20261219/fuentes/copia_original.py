from pathlib import Path
import collections,json,os,zipfile,stat,time,datetime
e=Path(__file__).resolve().parents[1]/'evidencia'
def load(p):return json.loads(Path(p).read_text('utf-8-sig'))
def save(p,v):
 assert p.parent==e and not p.exists()
 with p.open('x',encoding='utf8')as o:json.dump(v,o,indent=2,ensure_ascii=False)
a=Path('E:/DayZ-Baltic-Archive');b=Path('E:/DayZ-Baltic-Build')
partial=load(e/'estado_retiros_pendientes.json')
d=load(e/'inventario_recientes_E.json')
def valid(p):
 return p.is_dir()and not p.is_symlink()and not p.is_junction()and p.resolve()==p.absolute()
def regular(f):
 s=f.lstat()
 assert not s.st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT and stat.S_ISREG(s.st_mode),f
 return s
def mirar():
 h=a/'build-archive-20261127';assert valid(a) and valid(b) and valid(h)
 info={}
 for n,m in partial['incompletos'].items():
  assert len(m['resto'])==1 and m['origen'] and not m['zip0']
  e0=m['resto'][0];path=Path(m['nombre']);assert path==Path(e0['path'])and path.is_relative_to(b) and valid(path)
  q=h/n;s=regular(q);assert s.st_size==m['bytes']and not q.with_suffix('').exists()and q.name.endswith('.zip.partial')
  pld=[path];cnt=0;size=0;rep=0;newest=0
  while pld:
   here=pld.pop()
   for entry in os.scandir(here):
    st=entry.stat(follow_symlinks=False)
    if st.st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT:rep+=1;continue
    if entry.is_dir(follow_symlinks=False):pld.append(Path(entry.path));continue
    if entry.is_file(follow_symlinks=False):cnt+=1;size+=st.st_size;newest=max(newest,st.st_mtime)
  r=dict(original=path.as_posix(),files=cnt,bytes=size,enlaces=rep,nuevo=newest,copia=e0,parcial=q.name,longitud=s.st_size,links=s.st_nlink,mt=s.st_mtime_ns,zip=zipfile.is_zipfile(q))
  r['estable']=cnt==e0['files']and size==e0['bytes']and rep==e0['reparse']and abs(newest-e0['newest'])<1
  info[n]=r;print(n,cnt,size,rep,'estable',r['estable'],'zip',r['zip'],flush=True)
 save(e/'origenes_incompletos.json',info)
def inspect():
 info={};groups=collections.Counter()
 for root in (a/'limpieza-20261213',b):
  assert valid(root)
  children=partial['paquetes'] if root!=b else {k:0 for k,row in d.items()if row['grandes']}
  for case in sorted(children):
   p=root/case/'package'
   assert valid(p.parent)and valid(p)
   names={};sums={};zips={};wrps={}
   for t in sorted(p.iterdir()):
    if t.suffix.lower() not in ('.json','.zip','.wrp'):continue
    g=regular(t)
    names[t.name]=g.st_size
    if t.suffix.lower()=='.json'and g.st_size<1200000:
     try:
      o=load(t)
      if isinstance(o,dict):sums[t.name]={n:x for n,x in o.items()if type(x)in(str,int,bool)and len(str(x))<290}
     except Exception:continue
    elif t.suffix.lower()in('.zip','.wrp')and g.st_size>2**25:
     x=dict(bytes=g.st_size,links=g.st_nlink,mtime=g.st_mtime_ns,fecha=datetime.datetime.fromtimestamp(g.st_mtime).isoformat()[:19],id=str(g.st_ino))
     if t.suffix.lower()=='.zip':
      with zipfile.ZipFile(t)as cf:x.update(tabla={m.filename:[m.file_size,m.CRC]for m in cf.infolist()})
      zips[t.name]=x
     else:wrps[t.name]=x
   info[case]=dict(paquete=p.as_posix(),contenido=names,numeros=sums,zip=zips,wrp=wrps)
   if zips:groups[' '.join(sorted(sums.get('verified.json',{})))]+=1
 print('ramas',len(info),'zip',sum(len(t['zip'])for t in info.values()),'wrp',sum(len(t['wrp'])for t in info.values()),'firmas',groups.most_common(5),flush=True)
 save(e/'oferta_historica.json',info)
if __name__=='__main__':mirar();inspect()
