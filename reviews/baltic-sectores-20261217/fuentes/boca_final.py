from boca_revision import *
from replantar import recolocar
def cerrar(src,root,tag):
 root.mkdir(exist_ok=True)
 t=np.load(src/'terreno.npy')
 assert code(t.tobytes())==next(iter(read(src/'obra.json')['objetos'].values()))['relieve']
 if not (src/'control.json').exists():prueba(src)
 nota=read(src/'control.json')
 with np.load(src/'arena.npz')as f:wet=f['p'];previous=f['prev'];observadas=f['plantas']
 with np.load(src/'salida.npz')as f:lago=f['vista'];ribera=f['gravaV'];fis=f['agua'];fondo=f['grava']
 for a,b in [(lago,fis),(ribera,fondo)]:
  assert (np.max(cKDTree(a.reshape(-1,3)).query(b.reshape(-1,3))[0])<.00005)and len(a)==len(b)
 s=np.arange(-21,32,.05);eje=inv(s,curva(s))
 d=Plano(lago).top(eje,.65);cuna=np.maximum(Plano(ribera).top(eje),suelo(eje,t))
 assert (d-cuna).min()>.30 and abs(np.diff(d)).max()<.011
 for r in nota:
  assert sum(v>.04 for v in r['areas'])==1 and max(r['areas'][1:]+[0])<.025 and r['extremo']<41.,(r['areas'][:9],r['picos'][:3])
 ix=np.array([1044676,1082187,1082191,1082757])
 pos=np.array([[4818.22,5372.68],[4784.73,5385.26],[4788.7,5380.93],[4807.93,5380.31]])
 assert set(observadas)<=set(ix),observadas
 trans=read(D/'nueve_final.json')
 previos={r['ix']:r for r in trans if r['ix']in ix}
 assert set(previos)=={1082187}and previos[1082187]['causas']==['ramas_firme']
 trans=[v for v in trans if v['ix']not in previos]
 a=xz.astype(float);a[[v['ix']for v in trans]]=[v['pos'] for v in trans]
 a[ix]=pos
 near=np.flatnonzero(leng(a-[4800,5376])<39.)
 proximidad=cKDTree(a[near]).query(pos,2)[0][:,1]
 paso=cKDTree(np.vstack([equi(l,.45)for l in list(caminos().values())+list(ejes.values())])).query(pos)[0]
 arbol=cKDTree(wet);seco=arbol.query(pos)[0]
 assert min(proximidad)>2.6 and min(paso)>5.3 and min(seco)>2.3
 assert (vial[celda(*pos.T)]>10.).all()and not vigente()['agua'][grid(*pos.T)].any()
 assert np.all((pos//48.)==(xz[ix]//48.))
 assert np.max(Plano(ribera).top(pos)-suelo(pos,t))<-.04
 for i,p,y in zip(ix,pos,puntos(sel[ix])):
  tray=arbol.query(np.linspace(y[::2],p,30))[0]
  if i in previos:assert np.min(tray)>2.3
  else:assert traj_ok(tray), (i,tray.round(2))
  trans.append(dict(ix=int(i),id=int(ob['ids'][sel[i]]),anterior=y,pos=p,cambio=True,tipo=str(tipos[i]),r=float(cat[str(mi[i])]['radio']),causas=previos.get(i,{}).get('causas',[])+['remanso del Saba']))
 # Huella seca y sin interrupciones en la margen contraria, incluidas las sendas nuevas.
 red0=cKDTree(np.vstack([equi(p,.26)for p in caminos().values()]))
 altura_agua=arbol.query(a[near])[0]
 assert np.all(altura_agua>.18)
 assert min(red0.query(wet)[0])>1.45
 g=t!=np.load(C/'ht.npy');assert not (g&(campo['apoyos']|campo['navegable']|hum|rv|campo['firme']|campo['tren'])).any()
 print('distancia',seco,'diferencia',np.max(abs(t[g]-np.load(C/'ht.npy')[g])),flush=True)
 ruta=C/(tag+'.npy');np.save(ruta,t)
 save(root/'ribera.json',dict(carpeta=src.name,agua=nota,tipo='Saba bajo',modelo=read(src/'obra.json'),terreno=sha(ruta),eje=dict(puntos=len(eje),minimo=float((d-cuna).min()),variacion_en_5cm=max(abs(np.diff(d)))),nodos=int(g.sum()),cambios=trans[-4:],distancia_seco=seco,distancia_vecino=proximidad,paso=paso))
 save(root/'reubicadas.json',trans)
 recolocar(t,trans,root)
def traj_ok(v):return (v[-1]>2.3 and np.min(np.diff(v))>-.04 and np.min(v[6:])>.21)
if __name__=='__main__':cerrar(D/sys.argv[1],D/sys.argv[2],sys.argv[3])
