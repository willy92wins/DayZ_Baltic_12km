from cuadro_f import *
def medir_vr2():
 (a,T,g),(b,S,h)=[leer(n)for n in ('cauces','acabado')]
 assert np.array_equal(T,S)
 shot=next(r for r in read(D/'rutaY.json') if r['id']=='VR2')
 u,v=np.array(shot['feet'])[::2],np.array(shot['target'])[::2]
 x,z=np.meshgrid(np.linspace(v[0]-38,v[0]+38,761),np.linspace(v[1]+38,v[1]-38,761))
 q=np.stack([x.ravel(),z.ravel()],axis=1)
 d=np.linalg.norm(q-u,axis=1);mid=np.linalg.norm(q-v,axis=1);inview=(q-u)@(v-u)>.60*d*np.linalg.norm(v-u)
 L=[int(i)for i in g if int(i) in (16829719,19395291,19394389,16828130,V1,V2)]
 st=sector(*v,55)
 r1,r2=[sumar(st,{i:objnew(i,group[str(i)])for i in L},L) for group in (g,h)]
 sueloT=suelo(T,*q.T)
 w=lamina(st['vista'][0],q)
 A,B=[np.maximum(lamina(r['gravaV'][0],q),sueloT)for r in (r1,r2)]
 val=abs(A-B)
 assert V2 in L and len(r1['gravaV'][0]) and len(r2['gravaV'][0])
 original=np.maximum(lamina(st['gravaV'][0],q),suelo(G0,*q.T))
 assert np.sum(abs(original-B)>.01)>100
 one,two=[objnew(V2,group[str(V2)])for group in (g,h)]
 print('Referencia',int(np.sum(abs(original-B)>.01)),V2,[(k,len(one[k]),len(two[k]),np.array_equal(one[k],two[k]))for k in one])
 info=dict(pasos=761,metros=76,cambio_desde_W=int(np.sum(abs(original-B)>.01)),max_dif_m=float(val.max()),muestras_grava_Y=int((A>sueloT).sum()),muestras_grava_F=int((B>sueloT).sum()),V2={k:[len(one[k]),len(two[k]),np.array_equal(one[k],two[k])]for k in one})
 for limit in [0.01,.05,.1]:
  mask=val>limit
  print(limit,mask.sum(),np.min(mid[mask],initial=1000.),np.max(val))
  for name,k in [('recodo',mask),('foto',mask&inview),('primer_plano',mask&inview&(d<18))]:
   item=dict(muestras=int(k.sum()),suelo=float(val[k].max(initial=0)),superficie=float(abs(np.maximum(A[k],w[k])-np.maximum(B[k],w[k])).max(initial=0)),cambio_margen=int(((A[k]<w[k])!=(B[k]<w[k])).sum()))
   if limit==.01:print(name,item)
   info[name+str(limit)]=item
 save(D/'vruda_foco.json',info)
if __name__=='__main__':medir_vr2()
