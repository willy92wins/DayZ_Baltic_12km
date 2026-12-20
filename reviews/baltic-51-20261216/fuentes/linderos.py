from giros import *
from shapely.geometry import shape
ev=w.parents[2]/'evidence'
@lru_cache(None)
def limites():
 p=ev/'v30-offline-followup-2026-10-02/corridors.geojson'
 q=ev/'v30-delta-fairways-2026-10-02/axes-corridors.geojson'
 assert sha(p)=='28866a8cf6ff57f2f825228046164ef939bc22bca9948eb96fe2463da46af343'
 nav=[shape(f['geometry'])for name in (p,q)for f in read(name)['features'] if f.get('properties',{}).get('kind','corridor24m')=='corridor24m']
 islas=[shape(f['geometry'])for f in read(ev/'regional-foundation-v1/protected-islands-game.json')['features']]
 return nav,islas
@lru_cache(60)
def frag(x,z,width):
 b=sh.box(x-width/2-5,z-width/2-5,x+width/2+5,z+width/2+5)
 return [sh.union_all([t.intersection(b) for t in s if b.intersects(t)]) for s in limites()]
def belts(d):
 p=D/'limites.npz'
 x,z=d['x'],d['z'];ij=(2047-np.rint(z/6).astype(int),np.rint(x/6).astype(int))
 with np.load(p) as m:
  return {k:m[k][ij] for k in ('humedal','reserva','navegable','apoyos','firme','tren')}
# x, z, radio del tramo, escala de redondeo, ancho de teselado, referencia de la misma zona.
tramos={
 'ZHEL': (1428.6,1155.0,9.,1.26,.33,16830688),
 'ZEST': (1418.,1140.2,9.,1.18,.4,16830688),
 'ZLAGO':(1512,1396,13.,1.64,.52,16817721),
 'MGAS':(11114,8719,8.,1.74,.47,16823665),
 'ORER':(7504,6642,15.,1.54,.51,16820633),
 'OR113':(3473,3034,10.5,1.42,.41,16830419),
 'KUREYA':(5895.0,1219.0,13.8,1.85,.45,16819847),
 'GIRO':(12186.7,8148.1,10.4,1.27,.4,16828850),
 'LEMO2':(5675.2,5372.5,13.5,1.4,.42,16819810),
 'SABA':(5973.5,4485.8,11.,1.5,.4,16827273),
 'SABAE':(6046.,4503.,13.5,1.46,.43,16819910),
 'SUYDA':(8436.5,7555.4,8.6,1.29,.40,19400239),
 'VRUDA':(5116.,5830.,14.,1.66,.47,16819577),
 'CHIOR':(8157.,11300.,13.,2.05,.44,16821215),
 'T101':(11266.,6534.,10.,1.5,.40,16823924),
 'T102':(11294.,6584.,10.4,1.49,.37,16824012),
 'T104':(11309.2,6610.5,13.7,1.6,.51,16824012),
 'LY1':(3072.,4095.,10.,1.4,.38,16818683),
 'LY3':(3136.,4106.,13.6,1.78,.44,16818731),
 'ORE2':(7769.,6683.,10.,1.9,.45,16820890),
 'ORE3':(7849.,6705.5,10.,1.65,.42,16820890),
 'ORE4':(9143.,6396.,20.,2.1,.59,16821867),
 'TOS1':(10109.,8484.,14.,1.54,.41,16822626),
 'TOS2':(10022.,8640.,10.,1.78,.43,16822583),
 'TOS3':(10043.,8601.,13.,1.72,.45,16831542)}
def region(k,st=.092,side=8.,obtain=prim,add=()):
 x,z,r,s,b,i=tramos[k];dmax=r+side
 n=round(dmax/st)*2+1;return scene(x,z,n*st,n,obtain,add)
if __name__=='__main__':
 for k,(x,z,r,s,b,i)in tramos.items():
  g,h=frag(x,z,2*r)
  dist=[None if a.is_empty else round(sh.Point(x,z).distance(a),1) for a in [g,h]]
  a=region(k,.2)
  masks=belts(a)
  print(k,dist,' '.join(u for u,t in masks.items()if (t&(np.hypot(a['x']-x,a['z']-z)<r)).any()),'offset',(pose(i)[-1,::2]-[x,z]).round(1))
