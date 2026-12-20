from fuentes import *
from pathlib import Path
import shutil
R=W/'reviews/baltic-cierre-20261215'
assert R.name=='baltic-cierre-20261215' and R.parent==W/'reviews'
def archive(a,b):
 assert a.is_file() and not a.is_symlink() and not a.is_junction()
 b.parent.mkdir(parents=True,exist_ok=True)
 if not b.exists():
  with a.open('rb') as f,b.open('xb') as g:shutil.copyfileobj(f,g,1<<20)
 assert sha(a)==sha(b)
def backup():
 for n in ('abrir.py','fuentes.py','entornos.py','perfilT.py','canalT.py','medir.py','canal.py','piezas.py','releer.py','autor_final.py','sellar_final.py','revalidar.py','mundo_final.py','inspeccion_tigoda.py','paquete_norte.py','previa.py','atlas.py','atlas.html','comprobar.cjs','comparar.cjs','archivar.py','reproducir.ps1','sujetos.py','banco13.py','malla13.py','cauce13.py','ensayo13.py','grafo13.py','sedan13.py','prueba13.py','seguimiento.py'):
  archive(P/n,R/'fuentes'/n)
 for n in ['real.json','soportes15.json','cauces.json','reporte.json','perfiles.json','prueba_atlas.json','zip3.json','pbo3.json']:
  archive(P/n,R/'evidencia'/n)
 for n in ['relectura.json','autor.json','inputs.json','obra.npz','plantas.npz','native/result.json']:
  archive(P/'obra04'/n,R/'evidencia/terreno'/n)
 for n in ('models.json','author.json'):archive(P/'final'/n,R/'evidencia'/n)
 for r in read(P/'final/models.json'):
  name=Path(r['name']).name
  for k,rel,field in [('mlod','project/tramos','source'),('odol','native/output','compiled')]:
   f=P/'final'/rel/name;assert sha(f)==r[field];archive(f,R/k/name)
  archive(P/'final'/(str(r['oid'])+'.npy'),R/'evidencia'/(str(r['oid'])+'.npy'))
 for k in ['inicio_atlas','zonas','seccion','vista_A0','vista_A1']+[a+str(j) for a in ('suelo','bajo','perfil')for j in range(7)]:
  archive(P/(k+'.png'),R/'vistas'/(k+'.png'))
 for n in ['Baltic-Cauce.png','Baltic-Cauce.html']:
  archive(P/n,O/n);archive(P/n,R/n)
 archive(P/'obra04/previa/Baltic-Tigoda.json',R/'evidencia/Baltic-Tigoda.json')
 archive(P/'terrenoT.npy',R/'evidencia/terreno/terrenoT.npy')
 for k in ('A','B','S'):
  for j in ('0','1'):archive(P/(k+j+'.wkb'),R/'evidencia'/(k+j+'.wkb'))
 table={f.relative_to(R).as_posix():dict(sha256=sha(f),bytes=f.stat().st_size)for f in R.rglob('*')if f.is_file() and f.name!='resguardo.json'}
 save(R/'resguardo.json',table)
 print(len(table),sum(k['bytes']for k in table.values()))
if __name__=='__main__':backup()
