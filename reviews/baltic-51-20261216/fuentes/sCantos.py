from sBLector import *
def medir(n):
 cambios()
 G=np.vstack([residual(n,0),*[desde(i)[0]for i in nuevos[n]]])
 # Volver a leer únicamente las islas de caras de los cantos decorativos y su posición final.
 pos=[];count=0
 for i in nuevos[n]:
  p=read(sb/f'verificadosODOL/{i}.json')
  count+=p['cantos'].get('piezas',0)
  ob=od.ODOL.from_bytes((sb/'native/output'/Path(nombre(i)).name).read_bytes(),strict=True)
  tt=lados(i,ob.lods[0],lambda k:'stone_tex' in k)
  if len(tt):pos.extend(separa(tt))
 print(n,'cantos',count,len(pos),flush=True)
 assert len(pos)==count
 pt=[np.unique(q.reshape(-1,3),axis=0)for q in pos]
 Q=np.vstack(pt);sizes=np.cumsum([len(p)for p in pt])[:-1]
 altura=Q[:,1]-np.maximum(alturas(Q[:,0],Q[:,2]),calc(G,Q[:,::2]))
 grupos0=np.split(altura,sizes)
 apoyo=min(float(-v.min())for v in grupos0)
 visible=max(float(v.max())for v in grupos0)
 print('mínimo enterrado',apoyo,'máximo sobre suelo',visible)
 assert apoyo>.035
 return dict(piezas=len(pos),minimo_enterrado_m=apoyo,altura_pico_m=visible,separados=0)
if __name__=='__main__':save(sb/'cantos.json',{n:medir(n)for n in ('L','Z')})
