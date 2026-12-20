from brotes16 import *
ens=q.ens
def replantear(piezas,plan):
 assert re.fullmatch('piezas[0-9]+',piezas)
 p=T/piezas;f=read(p/'piezas.json');ff=f['ficheros']
 assert f['bin']==q.sec.PINBIN and set(ff)==set(PIEZAS.values())
 nuevos=[];posiciones=[]
 def ubicar(reg):
  reg['id']=19402941+len(nuevos);nuevos.append(reg)
 d,c,huella,dists=cine()
 for i in range(1,17):
  l=lugar(i);k=l.key;n=PIEZAS[k]
  path=WORLD+'/hitos20/'+n+'.p3d'
  info=ff[n];raw=(p/'native/output'/(n+'.p3d')).read_bytes()
  s=Forma(path,raw)
  assert s.sha==info['odol']and np.linalg.norm(s.c)<1.e-6 and 'G'in s.v and s.pr.get('map')=='hide'
  ma=s.matrix(l.xyz,mat(l.d['rumbo']))
  alta=dict(path=path,sha=s.sha,matrix=ma,uso='entorno',nombre=n,ref=k,origen=l.xyz,rumbo=l.d['rumbo'])
  ubicar(alta)
  plantas=sembrado(i)
  for v in plantas:
   assert sha(DZ/v['path'])==v['sha']
   ubicar(v)
  pz=dict(numero=i,ref=l.d['ref'],localidad=l.d['localidad'],titulo=l.d['nombre'],punto=l.xyz,modelo=path,id=alta['id'],plantas=[v['id']for v in plantas],grupos=list(info['log'][0]['grupos']),tris=[w['tris']for w in info['log']],contactos=info['contactos'],suelo=info['suelo'],bytes=info['bytes'])
  posiciones.append(pz)
  print(i,n,alta['id'],len(plantas),pz['tris'],flush=True)
 toque={int(ens.tile(o['matrix']))for o in nuevos+[c]}|{int(ens.tile(c['antes']))}
 o=dict(origen=WP,mapa=MP,piezas=piezas,lote=sha(p/'piezas.json'),nodos=[],terreno=A['alturas'],toca=sorted(toque),nuevos=nuevos,cambios=[c],cartelera=d,lugares=posiciones)
 save(T/plan/'obra.json',o)
 print('Plan',plan,len(o['nuevos']),len(toque),'celdas',sum(s['bytes']for s in posiciones),'bytes',flush=True)
if __name__=='__main__':replantear(*sys.argv[1:])
