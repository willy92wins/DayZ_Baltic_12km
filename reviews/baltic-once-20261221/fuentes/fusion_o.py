"""Fusión incremental. Validar todas las altas y la igualdad del resto de los objetos por ID."""
from sector_o import *
import fusion_n,union_n
def cargar(root):
 esc=read(root/'seleccion.json')
 a=mundo()
 assert esc==dict(plano(a),nuevos=nuevos(a),radio=int(root.name[-1]))
 assert root.parent.parent==T and root.name in('r2','r4')
 def releer(sub):
  p=root/sub;meta=read(p/'sector.json');r=read(p/'recibo.json')
  esperado=esc['plantillas_final'if sub=='intervencion'else'plantillas']
  assert meta['entorno']==esc['radio'] and meta['toca']==esc['toca'] and meta['original']==WP
  assert meta['config']==esperado==sha(p/'project'/WORLD/'config.cpp') and meta['terreno']==A['alturas']
  for n,pin in (meta['configuraciones']|meta['modelos']).items():
   assert valido(n) and sha(p/'project'/n)==pin,n
  assert sha(p/WRP)==r['entrada'] and read(p/'entrada.json')['exe']==sec.PINBIN and r['registro']==sha(p/'binarize.log') and not r['codigo']
  w=ens.Mundo(p/'nativo/output'/WRP)
  assert r['salida']==code(w.buf)and np.array_equal(a.h,w.h)
  return w
 return a,releer('intervencion'),releer('testigo'),esc
def area(caso):
 assert re.fullmatch('zona[0-9]{2}',caso)
 return T/caso/'r4'
def final(caso):
 root=area(caso);meta=read(root/'wrp.json')
 assert meta['base']==WP and meta['altas']==11 and meta['nodos']==meta['xyz']==meta['movidos']==0
 assert meta['alturas']==A['alturas']and meta['red']==A['red'] and meta['vias']==A['vias']
 assert meta['catalogo']==A['catalogo']+11 and meta['clases']==A['clases']+11
 assert vv.LARGE_MODEL_INVENTORIES.setdefault(meta['catalogo'],meta['inventario'])==meta['inventario']
 w=ens.Mundo(root/'final'/WRP)
 assert code(w.buf)==meta['wrp']and code(w.h.tobytes())==A['alturas']and code(w.carretera)==A['red']and len(w.obj)==A['objetos']+11
 return w
def comprobar(caso):
 r=area(caso);w=final(caso);a=mundo()
 # Un segundo contraste ordena todos los registros por ID, independientemente de las teselas de la fusión.
 pre=a.obj[np.argsort(a.obj['ids'])]
 pos=w.obj[np.argsort(w.obj['ids'])]
 assert np.array_equal(pre,pos[:len(pre)]) and pre.tobytes()==pos[:len(pre)].tobytes()
 assert np.array_equal(pos['ids'][-11:],np.arange(pre['ids'][-1]+1,pre['ids'][-1]+12))
 assert w.n[:len(a.n)]==a.n and len(w.n)==len(a.n)+11
 assert w.atributos[:len(a.atributos)]==a.atributos and len(w.atributos)==len(a.atributos)+11
 assert w.secciones['height']==a.secciones['height']and w.carretera==a.carretera
 assert w.secciones['peaks']==a.secciones['peaks']and np.array_equal(w.s['tiles'][1],a.s['tiles'][1])
 extras={u[3]%0x400000:u for u in w.atributos[len(a.atributos):]}
 altos=read(r/'registro.json')
 actual=[]
 for k,row,elem in zip(REFS,pos[-11:],altos,strict=True):
  assert elem['ref']==k and elem['clase'].lower()==clase(k).lower()
  uid=int(row['ids']);m=row['matrix'].astype(float);decl=dato(k)
  assert uid==elem['id'] and w.n[row['model']]==elem['path']==modelo(k) and np.array_equal(m,elem['matrix'])
  nom,ruta,x,*_=extras[uid%0x400000]
  assert nom.lower()==clase(k).lower()and ruta==modelo(k)and np.max(abs(m[9:]-x))<.00005
  ob=forma(k)
  d=medir(decl,ob,w.h,m);aceptar(d)
  origen=m[9:]-ob.c@m[:9].reshape(3,3)
  assert np.max(abs(origen-ficha(k)['origen']))<.00075
  actual.append(dict(**elem,origen_instalado=origen,encaje=d))
 guardar(r/'once.json',dict(antes=WP,mundo=code(w.buf),conservados=len(pre),clases_previas=len(a.atributos),huella_ordenada=code(pre.tobytes()),nuevos=actual))
 print('Mundo releído',len(w.obj),len(w.n),len(w.atributos),code(w.buf),flush=True)
def fusion(caso):
 r=area(caso)
 # Reutilizar la rutina sectorial ya contrastada de Localidades, cambiando únicamente la lectura y el manifiesto.
 init=fusion_n.cargar,union_n.cargar,fusion_n.M
 try:
  fusion_n.cargar=union_n.cargar=cargar;fusion_n.M=M
  fusion_n.fusion(r,r.parent/'r2')
 finally:fusion_n.cargar,union_n.cargar,fusion_n.M=init
 comprobar(caso)
if __name__=='__main__':fusion(sys.argv[1])
