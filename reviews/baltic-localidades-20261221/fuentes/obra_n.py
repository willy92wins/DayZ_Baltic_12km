"""Transacciones de colocación. ID y matriz original de cada planta, sin borrado. Relieve verificado en Síverski."""
from parques_n import *
def equipo(k):
 ref,x,z,a,w,l=EQUIPOS[k][0]
 p=O[k]+[x,z];r=giro(a);g=especial(k)[0];t=elev(p+malla(w,l,.25)@r)
 return dict(ref=ref,k=k,nombre={'GR01':'Báscula de carros de grano','AL01':'Colmenas con tejadillo'}[ref],
  p=p,ancho=w,fondo=l,giro=a,frente=-r[1],retiro=.75,cota=math.ceil((t.max()+.007)*100.)*.01,
  solar=sh.get_coordinates(g)[:-1],huella=sh.get_coordinates(rect(p,a,w,l))[:-1],min=float(t.min()),max=float(t.max()))
def firmas():
 return dict(solares=[encargo(k).ficha()for k in SOL],equipos=[equipo(k)for k in EQUIPOS],
  campo=sha(T/'datos/regional.json'),puestos=sha(T/'datos/postes02.json'))

def reunir(verde):
 l=[read(T/verde/(k+'.json'))for k in BLOQUE]
 return [v for a in l for v in a['altas']],[v for a in l for v in a['cambios']]
def escribir(verde,caja,testigo):
 a=mundo()
 ns,cs=reunir(verde);uid=int(a.obj['ids'].max())+1;tiles=set()
 assert len({d['id']for d in cs})==len(cs)and len({d['ref']for d in ns})==len(ns)
 assert all(d['uso']=='trasplante'and d['path'].startswith('dz/plants')for d in cs)
 ns.sort(key=lambda q:'lindero'in q)
 for i,d in enumerate(ns):d['id']=uid+i
 for d in cs:
  o=a.obj[d['indice']]
  assert o['ids']==d['id'] and np.array_equal(o['matrix'],d['antes'])and a.n[o['model']]==d.get('prevpath',d['path'])
  d['tesela_antes']=int(ens.tile(o['matrix']));tiles.add(d['tesela_antes'])
 for d in ns+cs:
  d['tesela']=int(ens.tile(np.array(d['matrix'],dtype='f4')));tiles.add(d['tesela'])
  assert d['path'].startswith('dz/') and np.isfinite(d['matrix']).all()
 assert MODS(ns+cs)
 assert set(t['k']for t in ns)==set(BLOQUE)
 original=list({d['path'] for d in ns+cs}-set(a.n))
 esc=dict(mapa=MP,origen=WP,terreno=A['alturas'],plantillas=M['plantillas'],config=M['config'],lote=sha(T16/'piezas01/piezas.json'),nodos=[],toca=sorted(tiles),cambios=cs,nuevos=ns,verde=verde,humedad=PROT,incorporados=sorted(original),portales=sha(T/'datos/portales.json'),muebles=sha(T/'datos/objetos.json'),obra=caja,testigo=testigo,**firmas())
 modo=read(T/verde/'plano.json')
 if 'ribera'in modo:
  from ribera_n import terreno_sv,dominio
  h,nd=terreno_sv()
  assert modo['ribera']['nodos']==nd and modo['ribera']['alturas']==code(h.tobytes())
  prev=read(T/'plan01'/'obra.json')
  canon=lambda x:json.dumps(x,default=lambda y:y.tolist(),sort_keys=True,allow_nan=False)
  assert all(canon(esc[k])==canon(prev[k])for k in ('solares','equipos'))
  assert [(q['id'],q['ref'],q['matrix'])for q in prev['nuevos']]==[(q['id'],q['ref'],q['matrix'])for q in ns if 'lindero'not in q]
  pp=dominio()[1]
  mat=modo['placa']['pose']
  for x,z in np.vstack([pp,[mat[3][0],mat[3][2]]]):
   for u,v in [(x-.05,z-.05),(x+.05,z-.05),(x-.05,z+.05),(x+.05,z+.05)]:
    tiles.add(int(u//48)+256*int(v//48))
  for tipo in ['huerta','margen']:
   if tipo not in modo['placa']:continue
   x,_,z=modo['placa'][tipo]['puesto']
   assert int(x//48)+256*int(z//48) in tiles
  esc.update(toca=sorted(tiles),nodos=nd,terreno=code(h.tobytes()),placa=modo['placa'],ribera=modo['ribera'],linderos=modo['linderos'])
  assert np.array_equal(ss.alturas(a,esc),h)
 save(T/caja/'obra.json',esc)
 print('ID inicial',uid,'altas',len(ns),'cambios',len(cs),'nuevos modelos',len(original),'teselas',len(tiles))
 for radio in [0,1,2,3,4]:
  mascara=ens.expandir(esc['toca'],radio)[ens.orden];obj=a.obj[np.repeat(mascara,np.diff(a.limobj))]
  print(radio,int(mascara.sum()),len(obj),len(np.unique(obj['model'])))
 return esc
def MODS(items):
 for n,pin in sorted(set((v['path'],v['sha'])for v in items)):
  assert sha(DZ/n)==pin,n
 return True
if __name__=='__main__':escribir(*sys.argv[1:])
