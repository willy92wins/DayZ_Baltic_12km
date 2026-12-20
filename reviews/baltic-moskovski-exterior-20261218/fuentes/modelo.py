from cubiertas import *
from ajuste import filtrar
from encuentros import revestir
from aligerar import sin_traseras,interiores_ocultos,lunas
from sala import interiores
from ajuar import ajuar
from intemperie import remates
from distancia import lejano
from pathlib import Path
import sys,json,os
WORK=Path(os.environ.get('M01_WORK','E:/codex-tmp/baltic-moskovski-1812'))/'taller'
def construir(i):
 m=Mesh(i)
 if i==5:
  lejano(m);return revestir(filtrar(m))
 base(m)
 techos(m)
 interiores(m)
 ajuar(m)
 remates(m)
 m=filtrar(m)
 if i==1:m=interiores_ocultos(lunas(sin_traseras(m)))
 return revestir(m)
def datos(t,i=1):
 t.mkdir(exist_ok=True,parents=True)
 m=construir(i)
 p=t/('nivel%d.json'%i)
 p.write_text(json.dumps(dict(**m.bundle(),atlas={s:atlas(s) for s in sorted({k for _,k,a,v in m.faces})}),ensure_ascii=False,separators=(',',':')),encoding='utf8')
 print(p,i,m.counts()['tris'],len(m.solids),len(m.shadows),flush=True)
if __name__=='__main__':
 for i in sys.argv[2:] or ['1']:datos(WORK/sys.argv[1],int(i))
