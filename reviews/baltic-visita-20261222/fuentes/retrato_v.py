"""Portón doble. Dos posiciones de la misma geometría ODOL para el cuaderno local."""
from lente_v import *
from lote_v import porton,PR,GATE
from paridad_v import odol56
def hoja():
 a=porton()
 folder=T/'narva'/a['version']/'stage'/PR
 gate=folder/GATE
 assert sha(gate)==a['modelo']
 m=odol56(gate,a['lectura'])
 assert [j.anim_source.lower()for j in m.animations.classes]==['doorstwin1']*2
 nx=next(q for q in read(B/'registro_cuatro.json') if q['id']==19402859)
 assert nx['path']==PR+'/'+GATE
 d=RES/'taller'/a['version']
 d.mkdir(exist_ok=True,parents=True)
 assert 'NA01'not in REG
 REG['NA01']=nx
 try:
  for tag,abierto in [('paso',True),('porton',False)]:
   v=Visor('NA01',abierto,externo=(m,folder))
   pic=v.foto((-3.25,-12.1,2.1),(0,0,3.2),62,w=1030,h=625)
   pic.save(d/('NA01-'+tag+'.jpg'),quality=92,subsampling=0)
   print(tag,len(v.tris))
 finally:del REG['NA01']
if __name__=='__main__':hoja()
