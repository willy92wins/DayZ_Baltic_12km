from vista import *
from aporte import *
from patina import composicion
from ajuste import borde,marca
@lru_cache(1)
def extras(version='X'):
 a=read(D/version/'piezas.json')
 g=[];ar=[]
 for i,row in a.items():
  if not row['marcas']:continue
  p=pose(int(i))
  with (D/version/'project/tramos'/Path(row['modelo']).name).open('rb') as f:
   f.read(12);a=py.LOD(f)
   q=points(a)+p[3]
   sf=[t for t in a.faces[row['caras_pre']:]if 'gravel'in t.texture.lower()]
   g.extend(q[[w.point_index for w in t.vertices]]for t in sf)
   ar.extend(int(i)for _ in sf)
 return np.array(g),np.array(ar)
@lru_cache(3)
def extra(k,ver='X',N=1001):
 d=mesa(*cuadro(k),N,True)
 g,r=extras(ver)
 ix=clip(g,d['x'],d['z'],20.54)
 e=raster(g[ix],d['x'],d['z'],d['st'],N) if ix.any()else np.zeros_like(d['h'])-90
 d.update(xtra=e,h0=d['h'],h=np.maximum(e,d['h']))
 return d
def ajuste(k):
 f=D/f'fit{k}.json'
 return read(f)if f.exists()else [86.,1.61,0,0]
def examina(k,pix,params=None,ver='X'):
 d=extra(k,ver)
 ps=ray(k,d,pix,*(params or ajuste(k)),groundonly=True)
 x,y,z=ps.T
 def field(t,order=1):return tomar(d,t,x,z,order)
 for j,(u,v)in enumerate(pix):
  if not np.isfinite(y[j]):continue
  old=field('g')[j]-field('terra')[j]
  dy=field('xtra')[j]-field('h0')[j]
  h=field('w')[j]-field('h')[j]
  q='nuevo'if dy>0 else str(field('m',0)[j])+':'+kinds[field('tipo',0)[j]]if old>0 else 'terra'
  soil=composicion(x[j:j+1],z[j:j+1])[0]
  print('%4d %3d %.3f %.3f ' %(u,v,x[j],z[j]),q,'g%+.0f e%+.0f w%+.0f d%.2f soil%i'%(max(-500,old*1000),max(-500,dy*1000),max(-900,h*1000),field('dist')[j],(1.-sum(soil))*100))
borde.update(TN=[(610,377),(656,406),(670,463),(636,522),(588,584),(617,652),(742,364),(794,409),(815,464),(858,517),(954,557),(1022,596),(1148,618),(1309,631),(1451,626),(1562,608),(1020,757),(1298,848)],
 ZLADO=[(15,437),(169,435),(319,425),(521,401),(686,375),(806,340),(927,322),(1115,312),(1307,332),(1420,360),(1517,396),(82,544),(365,551),(523,536),(717,529),(881,540),(1057,565),(1165,610),(1270,680),(1492,808)],
 SB=[(549,305),(555,337),(643,370),(630,421),(642,446),(751,477),(830,491),(944,488),(999,446),(938,403),(823,364),(749,325),(693,302),(734,275)])
xpix={
 'ZALTO':[(1210,457),(1238,478),(1266,490),(1344,519),(1416,530),(1496,555),(1576,571),(831,278),(767,262),(909,361)],
 'ZPUNTA':[(588,427),(617,424),(621,411),(628,398),(629,387),(944,438),(986,448),(1030,459),(622,523)],
 'ZLADO':[(19,419),(76,416),(132,418),(170,405),(223,409),(335,396)],
 'KR':[(156,448),(299,445),(386,422),(483,408),(636,373),(775,351),(884,347),(918,359),(1055,302),(1090,309),(1112,325),(760,448)],
 'TN':[(824,412),(815,423),(968,633),(1028,616),(951,681),(1072,682),(1000,712),(1131,699),(941,613),(884,437),(903,377)],
 'SB':[(152,500),(131,526),(687,274),(710,261),(761,256),(717,301),(518,267),(868,247)]}
if __name__=='__main__':
 for k in sys.argv[1:]:
  if k.endswith('+'):
   k=k[:-1]
   if not (D/f'fit{k}.json').exists():save(D/f'fit{k}.json',marca(k).tolist())
  examina(k,xpix[k]);print('',flush=True)
