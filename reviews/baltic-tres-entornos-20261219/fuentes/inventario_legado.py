from pathlib import Path
import stat,os,json,collections
tree=Path(__file__).resolve().parents[1]/'evidencia'
objetivos={'E:/DayZ-Baltic-Archive':('build-archive-20261127','checkpoint-v29-2026-10-02','checkpoint-v30-delta-2026-10-02','handoff-v30-base-2026-10-02','limpieza-20261213','workspace-variants-2026-10-02'),
 'E:/codex-tmp':('baltic-bordes-1412','baltic-puentes-1412','baltic-relieve-1512','baltic-riberas-1312','baltic-ver-1512','baltic-zhelcha-1412','baltic-zhelcha-visual-1412')}
all0={}
for label,v in objetivos.items():
 d0=Path(label);assert not d0.is_junction()and not d0.is_symlink()and d0.resolve()==d0
 for n in v:
  d=d0/n
  if not d.exists()or not d.is_dir()or d.is_junction()or d.is_symlink()or d.resolve()!=d:print('omitido',n,flush=True);continue
  dirs=[d];count=0;fcount=0;byteCount=0;rep=0;ext=collections.Counter();areas=collections.Counter();large={};refs=[]
  while dirs and count<4800:
   p=dirs.pop();count+=1
   with os.scandir(p) as scan:
    for t in scan:
     q=t.stat(follow_symlinks=False)
     if q.st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT:rep+=1;continue
     fp=Path(t.path)
     if t.is_dir(follow_symlinks=False):dirs.append(fp);continue
     if not t.is_file(follow_symlinks=False):continue
     k=fp.relative_to(d);fcount+=1;sz=q.st_size;byteCount+=sz
     ext[fp.suffix.lower()]+=sz;areas[k.parts[0] if len(k.parts)>1 else '.']+=sz
     if sz>(1<<25):large[k.as_posix()]=sz
     if len(k.parts)<=2 and fp.suffix.lower()in('.md','.txt','.json','.csv') and len(refs)<60:refs.append(k.as_posix())
  all0[n]=dict(d=d.as_posix(),completo=not dirs,archivos=fcount,bytes=byteCount,enlaces=rep,areas=dict(areas),grandes=large,referencias=refs,ext=dict(ext))
  print(n,round(byteCount/2**30,3),fcount,rep,'parcial' if dirs else 'completo',','.join(u+'='+str(round(z/2**20))for u,z in ext.most_common(5)),flush=True)
(tree/'inventario_legado_E.json').write_text(json.dumps(all0,ensure_ascii=False,indent=2),'utf8')
