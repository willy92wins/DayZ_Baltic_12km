from biomas import *
from arcenes import resumir
from ensenadas import litoral_total
from olas import ola
def suma(pu,valor):
 x,z=pu.T
 k=(x//3072+4*((12288-z)//3072)).astype(int)
 assert np.all((k>=0)&(k<16))
 return np.bincount(k,weights=valor,minlength=16)
def angulos(d):
 x=read(D/(d+'_litoral.json'))['calidad']
 return [sum(a[k]for a in x)for k in ('visible_m','giros','mayor30','mayor45','mayor60')]
def mediciones(base,tag='hr'):
 world0=read(base/'wrp.json')
 q=np.load(C/(tag+'.npy'));assert code(q.tobytes())==world0['alturas']
 direc=base/'perfiles.json'
 if not direc.exists():
  with np.load(C/'campos.npz')as r:
   p=r['p'];mid=r['borde'];longitud=r['metros']
  r0=p[:,1]-suelo(p[:,::2],h);r1=p[:,1]-suelo(p[:,::2],q)
  inc=np.min(r1-np.minimum(r0,.071));cambios=abs(r1-r0)>.00002
  a=mid[:,1]-suelo(mid[:,::2],h);b=mid[:,1]-suelo(mid[:,::2],q);t=(a-b)>.003
  print('perfil del borde',np.sum(t),np.sum(longitud[t]),np.sum(longitud[b-a>.003]),inc, np.min(r1[cambios]),'nodos',np.sum(cambios),flush=True)
  print('antes',resumir(a,t),'después',resumir(b,t),flush=True)
  if inc<-.000015:
   z=np.where(r1-np.minimum(r0,.071)<-.000015)[0];print(len(z),'revisar apoyos',p[z[:5]],r0[z[:5]],r1[z[:5]],flush=True)
  s=suma(mid[t,::2],longitud[t])
  stats=read((base if (base/'arbolado.json').is_file() else D)/'arbolado.json')
  poses=np.zeros((16,5));ruta=np.zeros((16,3))
  for k,g in caminos().items():
   m=equi(g,1.);dis=leng(np.diff(m,axis=0))
   ruta[:,0 if k.startswith('S')else 1 if k.startswith('N')else 2]+=suma((m[1:]+m[:-1])*.5,dis)
  r18=read(E/'sectores_base.json');por=[]
  for j,sec in enumerate(r18):
   u,v=divmod(j,4);f=np.s_[u*512:(u+1)*512,v*512:(v+1)*512]
   b0=stats['sectores'][j];assert b0['sector']==j+1
   por.append(dict(**sec,longitud_sendas_m=round(ruta[j].sum(),2),desglose_m=ruta[j].round(2),arcenes_m=round(s[j],2),ajustes=b0['ajustes'],traslados=b0['movidas'],relieve=int((h[f]!=q[f]).sum())))
  assert sum(u['relieve']for u in por)==world0['nodos']
  assert sum(u['traslados']for u in por)==stats['traslados']
  assert sum(u['ajustes']for u in por)==world0['xyz']
  p0=read(D/'pendientes.json');slope=[sum(1 for l in p0 if l['tras']-l['antes']<-.002),sum(1 for l in p0 if l['tras']-l['antes']>.002)]
  save(direc,dict(obras=dict(niveles=stats,restricciones=len(p),minimo_cambio_de_margen=inc,menor_separacion_modificada=np.min(r1[cambios]),nodos_controlados=int(cambios.sum()),
       borde=longitud.sum(),mejora_m=longitud[t].sum(),retroceso_m=longitud[b-a>.003].sum(),antes=resumir(a,t),despues=resumir(b,t),percentiles=[0,1,5,10,25,50,75,90,95,99,100]),
       terreno=world0['wrp'],sectores=por,longitudes=ruta.sum(0),desglose=['S','N','otros'],sendas=len(caminos()),pendientes=dict(total=len(p0),mejor=slope[0],peor=slope[1])))
  del p
 destino=D/(tag+'_litoral.json')
 if not destino.exists():
  vasos=None
  if (base/'ribera.json').is_file():
   with np.load(D/read(base/'ribera.json')['carpeta']/'salida.npz')as t:vasos=Plano(np.vstack([t['vista'],t['gravaV']]))
  save(destino,litoral_total(q,vasos))
 destino=D/(tag+'_olas.json')
 if not destino.exists():save(destino,ola(q))
 salida=[]
 for n in ('h',tag):
  z=angulos(n);met=read(D/(n+'_litoral.json'));pe=[a for a in met['picos']if a['giro']>60 and not a['lim']]
  print(n,'litoral',z,'sin etiqueta',len(pe),flush=True)
  o=read(D/(n+'_olas.json'))
  salida.append(dict(orden=['metros','vértices','más de 30°','más de 45°','más de 60°'],total=z,frentes=met['calidad'],fuera_de_mascara=pe,niveles=[dict(nivel=a['nivel'],cambios=a['codos'],componentes=a['componentes'])for a in o]))
 save(base/'litoral.json',dict(entrada=salida[0],final=salida[1]))
if __name__=='__main__':mediciones(D/sys.argv[1],*sys.argv[2:])
