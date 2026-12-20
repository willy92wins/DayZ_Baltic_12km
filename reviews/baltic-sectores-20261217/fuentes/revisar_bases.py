from contacto_lagos import *
from extraer_rio import lector_modelos
def seis():
 l=read(D/'D1/reubicadas.json')[-6:];i=np.array([v['ix']for v in l]);p=xz[i].astype(float)
 ids=np.flatnonzero(np.array([n.startswith('baltic_water_v30/')for n in ns])[ob['model']])
 c=xy(ob[ids]);d=cKDTree(p).query(c)[0];jj=ids[d<160]
 f,hd,t,meta=tabla('baltic_water_v30.pbo');contenido=f.read_bytes();assert code(contenido)==A['archivos'][f.name]
 mm=lector_modelos();n0=Counter();r={k:np.full(len(p),-100.)for k in ('vista','agua','grava','gravaV')}
 doc=[]
 for idx in jj:
  n=ns[ob['model'][idx]];item=t[n.split('/',1)[1]];b=contenido[item.offset:item.offset+item.size]
  md=od.ODOL.from_bytes(b,strict=True);assert not md.lod_errors
  v=mm(md,ob['matrix'][idx].reshape(4,3).astype(float),n)
  for k,o in v.items():
   if k not in r or not len(o):continue
   n0[k]+=1
   top=Plano(o).top(p)
   for a in np.flatnonzero(top>-99.):
    doc.append(dict(raiz=l[a]['id'],tipo=k,id=int(ob['ids'][idx]),nombre=n,sha=code(b),cota=top[a]))
   r[k]=np.maximum(r[k],top)
 n=suelo(p,np.load(D/'D1/altura_prueba.npy'))
 for kk,x in r.items():print(kk,x.round(4))
 print('nativo',n.round(4),'modelos',len(jj),n0,flush=True)
 a=np.minimum(np.maximum(n,r['gravaV'])-r['vista'],np.maximum(n,r['grava'])-r['agua'])
 print('distancia',a.round(4))
 save(D/'D1/asientos.json',dict(entrada=p,objetos=doc,alturas=r,libre=a,id=[j['id'] for j in l]))
if __name__=='__main__':seis()
