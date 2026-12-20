from control_s import *
import ribazos_v,arroyo_v
from vuelta_v import base
def brotes(h,p,pts,seed,amp=.62):
 # Conservar manchas de hierba seca dejando tramos de grava al descubierto.
 # La banda completa termina a ambos lados en alfa vacío. Un recorte en U
 # se apreciaba a contraluz como una línea vertical, sobre todo en el 113.
 rng=np.random.default_rng(seed+4705)
 arroyo=seed==16830419
 n=0
 for x,y,z in pts:
  if len(h.points)>24485:break
  prob=.14 if arroyo else .33
  if rng.random()>prob or y<(2.003 if arroyo else 1.733):continue
  if not arroyo and (np.hypot(x-11451.2,z-6818.8)<2.06 or np.hypot(x-11426.9,z-6802.8)<1.9):continue
  a=rng.uniform(0,6.28)
  r=rng.uniform(.193,.341) if arroyo else rng.uniform(.22,.401)
  for j in range(3):
   angle=a+j*1.047+rng.uniform(-.24,.24)
   right=np.array([np.cos(angle),0,np.sin(angle)])
   d=right*r*rng.uniform(.47,.80)
   perp=np.cross([0,1,0],right)
   lean=perp*r*rng.uniform(-.24,.24)
   at=np.array([x,y-.117,z])-p+lean*.52
   alto=np.array([0,(r+.108)*rng.uniform(.83,1.12),0])+lean
   offset=vertices(h,[at-.65*d,at+.65*d,at+alto-d,at+alto+d])
   uv=[(.002,.395),(.998,.395),(.002,.002),(.998,.002)]
   for ix in [(0,1,2),(1,3,2)]:
    for side in (-1,1):
     v=.8*side*perp+[0,-.6,0]
     face3(h,offset,ix if side==1 else ix[::-1],tuple(v),rush,uv)
  n+=1
 return n
def fabricar(key):
 root=D/key
 ribazos_v.prado=arroyo_v.prado=brotes
 if key=='tallosT':ribazos_v.armar(root)
 elif key=='tallosA':arroyo_v.naturalizar(root)
 else:raise ValueError(key)
def igual(out):
 ref=D/'orillas';base(out)
 cat=catalog('tallosT','salto2','tallosA')
 anterior=read(ref/'grupo.json');assert set(cat)==set(map(int,anterior))
 datos={}
 for i,r in cat.items():
  prev=anterior[str(i)]
  if i==OR:assert r['compiled']==prev['compiled']
  a=objnew(i,prev);b=objnew(i,r)
  checks={}
  for k in ('vista','agua','grava','gravaV'):
   assert np.array_equal(a[k],b[k]),(i,k)
   checks[k]=len(a[k])
  original=py.P3D(io.BytesIO(arch(prev,True).read_bytes()))
  cambiado=py.P3D(io.BytesIO(arch(r,True).read_bytes()))
  for j in [1,2,3]:
   p=original.lods[j]
   t=cambiado.lods[j]
   assert np.array_equal(points(p),points(t))and len(p.faces)==len(t.faces)
  datos[i]=dict(triangulos=checks,matas=r.get('matas'),previas=prev.get('matas'))
 assert sha(out/'baltic_trial.wrp')==sha(ref/'baltic_trial.wrp')
 for k,n in [('tallosT','vegaV'),('tallosA','arroyoV')]:
  save(D/k/'control.json',read(D/n/'control.json'))
 for e in ('vetas.json','islas.json'):save(out/e,read(ref/e))
 save(out/'conservado.json',datos)
 save(out/'grupo.json',cat)
 if not (out/'forma').exists():(out/'forma').mkdir()
 for q in (ref/'forma').iterdir():
  f=out/'forma'/q.name
  if not f.exists():f.hardlink_to(q)
  assert f.samefile(q)
 print('Idénticos terreno, agua y grava',len(datos),sum(t['matas']or 0 for t in datos.values()),sum(t['previas']or 0 for t in datos.values()))
if __name__=='__main__':
 if sys.argv[1]=='igual':igual(D/'prado')
 else:fabricar(sys.argv[1])
