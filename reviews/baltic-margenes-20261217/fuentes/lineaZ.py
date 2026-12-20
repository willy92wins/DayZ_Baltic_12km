from juntas import *
def medir(etapa):
 estad=[]
 for x,z in [(1429.52,1143.89),(1429.44,1146.79),(1429.97,1149.69),(1430.63,1152.59),(1426.46,1147.02),(1426.26,1149.92),(1425.19,1152.82),(1424.2,1155.72)]:
  L=3.54
  d=mesa(x+.000719,z-.001192,L,939,False)
  visible=(abs(d['w']-d['terra'])<.038)&(d['g']<d['terra']-.001)&(abs(d['X']-x)<.96)
  base=(d['w']>d['h'])
  v0=dict(x=x,z=z,n=base.size,paso=d['st'],orilla=int(visible.sum()))
  for v in ['Y',etapa]:
   t=lectura(v,16830688)
   T=t[clip(t,d['x'],d['z'],.5*L+.02)]
   altura=np.maximum(d['h'],raster(T,d['x'],d['z'],d['st'],d['n']))
   change=(d['w']>altura)!=base
   vivo=visible&(altura<d['terra']+.00015)
   v0[v]=dict(variaciones_costa=int(change.sum()),max_mm=float(1000.*np.max((altura-d['h'])[change],initial=0)),claros=int(vivo.sum()))
  estad.append(v0)
  print(x,z,v0['Y']['claros'],'->',v0[etapa]['claros'],'variaciones',v0[etapa]['variaciones_costa'],round(v0[etapa]['max_mm'],5),flush=True)
  del d,altura,visible,change,base,vivo;gc.collect()
 assert all(i[etapa]['variaciones_costa']==0 for i in estad)
 assert sum(i[etapa]['claros']for i in estad)<.49*sum(i['Y']['claros']for i in estad)
 for fila in estad:fila['versiones']={v:fila.pop(v)for v in ['Y',etapa]}
 save(D/etapa/'linea.json',estad)
if __name__=='__main__':medir(sys.argv[1])
