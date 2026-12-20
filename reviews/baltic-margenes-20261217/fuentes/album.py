from entrega import folio
from tomas import *
from pathlib import Path
import copy
claves=['ZALTO','ZPUNTA','ZS','ZT','ZLADO','ZGIRO','SABA','SB','KR','TI','TN','MGC']
folder=O/(folio+'-Fotos')
def matched(a,b):
 return (a['site']==b['site'] and all(s.get(k)for k in ('feet','target')for s in (a,b)) and math.dist(a['feet'],b['feet'])<.31 and math.dist(a['target'],b['target'])<.12)
def build(lista):
 a=revisar();notas=read(D/'criterio.json')
 data={k:[]for k in claves}
 origen={};duenos={}
 for u in a['items']:
  u['current']=False;u['package_now']=False
  u.update(antigua=u['note'])
  for f in u['frames']:
   origen[f['file']]=old/f['file']
   if f['site']in data:
    k=f['site'];data[k].append(f)
    if k in duenos:assert duenos[k]is u
    duenos[k]=u
 visitas=[];actuales={}
 for version in lista:
  prueba,fs,paths=visita(version)
  visitas.append(prueba)
  for k,f in fs.items():
   assert k in data and f['file']not in origen
   origen[f['file']]=paths[k]
   f['margenes']=True
   u=duenos[k]
   u['frames'].insert(0,f)
   u['current']=True
   data[k].insert(0,f)
   actuales[k]=f
 final=visitas[-1]['paquete']
 assert set(actuales)==set(claves)==set(notas)
 for u in a['items']:
  u['package_now']=any(f['package']==final for f in u['frames'])
  for f in u['frames']:f['paquete_final']=f['package']==final
  u.update(compare=None,paired=False)
  if u['current']:
   text=[titulos[k][1]+' · '+notas[k]for k in claves if duenos[k]is u]
   u['note']=' '.join(text)
  else:u['note']=u['antigua']
  current=u['frames'][0]
  pairs=[f for f in u['frames'][1:]if matched(f,current)]
  if pairs:u['compare']=pairs[0]['file'];u['paired']=True
 views=[]
 for k in claves:
  items=data[k];fresh=actuales[k]
  assert items[0]is fresh
  prev=sorted([f for f in items if not f.get('margenes')and matched(f,fresh)],key=lambda f:f['at'],reverse=True)
  views.append(dict(site=k,group=titulos[k][0],title=titulos[k][1],nota=notas[k],ref=duenos[k]['id'],imagen=fresh['file'],comparar=prev[0]['file']if prev else None,serie=[f['file']for f in items]))
 n0=len(origen)-426
 assert len(set(q['sha'] for u in a['items']for q in u['frames']))==len(origen)
 a.update(date='17 dic 2026',package=final,added=n0,originals=426,total=len(origen),new=len(views),margenes=views,visitas=visitas)
 print('Vistas',len(views),'nuevas',n0,'finales',sum(v['package']==final for v in actuales.values()),'con pareja',sum(bool(v['comparar'])for v in views))
 return a,origen
def vista(a,root,path):
 style=(D/'ver.html').read_text('utf8')
 assert style.count('@@DB@@')==style.count('@@ROOT@@')==1
 data=json.dumps(a,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
 b=style.replace('@@ROOT@@',root).replace('@@DB@@',data).encode('utf-8')
 put(path,b)
def entrega(letras):
 a,src=build(letras)
 for u in a['items']:
  for f in u['frames']:
   file=f['file']
   assert Path(file).name==file
   assert sha(put(folder/file,src[file].read_bytes()))==f['sha']
 save(folder/'indice.json',a);vista(a,'',folder/'Abrir.html')
 vista(a,folder.name+'/',O/(folio+'.html'))
 dst=folder.with_suffix('.zip')
 if not dst.is_file():
  with zipfile.ZipFile(dst,'x')as z:
   for n in ('Abrir.html','indice.json',*sorted(src)):
    p=folder/n
    z.writestr(zipfile.ZipInfo(n,(2026,12,17,0,0,0)),p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED if n.endswith(('.html','.json'))else zipfile.ZIP_STORED)
 with zipfile.ZipFile(dst)as z:
  assert z.namelist()==['Abrir.html','indice.json',*sorted(src)]
  assert all(sha(folder/f)==code(z.read(f))for f in z.namelist())
 print('Galería',a['total'],sha(dst),flush=True)
if __name__=='__main__':entrega(sys.argv[1:])
