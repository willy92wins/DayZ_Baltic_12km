from rural import *
@lru_cache(4)
def plano_agua(tipo='vista'):
 with np.load(C/('rio_'+tipo+'.npz'))as f: return Plano(f['t']),f['i']
def revisar(p,base=None,ver=True):
 if base is None:base=np.load(C/'hi.npy')
 hh=suelo(p,base)
 s,ids=plano_agua()
 y=s.top(p)
 if ver:
  y=np.maximum(y,hidrografia().top(p,.84))
  g=y-hh
  pts=(g>-.125)
  if pts.any():hh[pts]=np.maximum(hh[pts],plano_agua('gravaV')[0].top(p[pts]))
 return hh,y
def punto_mas_alto(p,base):
 hh,y=revisar(p,base)
 ix=np.maximum(y,hh)
 rd=asfaltos().top(p);return np.maximum(ix,rd)
def revision_actual(rutas):
 salida=[]
 for idd,w in rutas.items():
  g=equi(w,.62);s=cum(g)
  a,y=revisar(g)
  sob=plano_agua('agua')[0].top(g)
  piso=suelo(g)
  high=(sob>piso-.1)
  if high.any():piso[high]=np.maximum(piso[high],plano_agua('grava')[0].top(g[high]))
  for b,t in intervalos((y>a+.015)|(sob>piso+.017)):
   if t<=b:continue
   p=np.mean(g[b:t],0)
   med=np.max(y[b:t]-a[b:t])
   zona=celda(*p)
   r=asfaltos().top(g[b:t])
   s0=plano_agua('agua')[0].top(g[b:t])
   s1=np.maximum(suelo(g[b:t],h),plano_agua('grava')[0].top(g[b:t]))
   salto=np.where(s0>-20,s0-s1,0).max()
   if (r>np.maximum(y[b:t],sob[b:t])+.06).all():continue
   salida.append(dict(id=idd,sector=sector(*p)+1,xz=p,m0=s[b],m1=s[t-1],longitud=s[t-1]-s[b]+.62,maximo=med,pisada=salto,h=bool(hum[zona]),canal=bool(campo['navegable'][zona]),tren=float(tren[zona]),cercania=float(vial[zona])))
 return salida
def opciones():
 return {r['id']:np.array(r['p'])for f in ('etapaC','muestras','extension')for r in read(D/(f+'.json'))}
def inventario():
 sal={}
 for tag,k in [('nuevos',opciones()),('viejos',{str(i):p for i,p in ejes.items()})]:
  arr=revision_actual(k)
  sal[tag]=arr
  print(tag,len(arr),Counter(q['id']for q in arr).most_common(10),flush=True)
  for q in sorted(arr,key=lambda d:-d['longitud'])[:25]:print(q['id'],*q['xz'].round().astype(int).tolist(),round(q['m0']),round(q['longitud'],1),round(q['maximo'],2),round(q['pisada'],2),'via',int(q['cercania']),flush=True)
 (D/'cortes_actuales.json').write_bytes(enc(sal))
if __name__=='__main__':inventario()
