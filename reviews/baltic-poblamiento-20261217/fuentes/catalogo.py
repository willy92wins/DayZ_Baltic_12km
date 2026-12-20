from territorio import *
import concurrent.futures
from functools import cached_property
REF=read(E/'referencia.json')['uso']
REF={n:t for n,t in REF.items()if t and (DZ.parent/n).is_file()}
PLAN=['residential/houses','residential/houseblocks','residential/tenements','residential/sheds','residential/stores','residential/bus','residential/offices','industrial/houses','industrial/farms','industrial/containers','industrial/garages','industrial/sheds','industrial/sawmills','industrial/harbour','rail/houses','roads/sidewalks','rail/misc']
PATTERNS=['^wall_(?:wood|vilvar|fen|gate_fen|cgry|cbrk|indfnc|indvar|tin|garbcont|stone|railing_1)','^misc_(?:bench|well|notice|wood|greenhouse|dog|chicken|hut|post|advert|toilet|sandbox|carousel|seesaw|hay|tire|timber|board|table|box|pallet|barrel|polyt|gcontainer|coil|crash|through|concretepanels|boundarystone)','^lamp_','^power_(?:pole_wood[12]$|pole_conc[34]$|transformer)','^garbage_(?:container|bin|pile[23]$)','^boat_small','^wreck_(?:sed|truck01|hb|offroad|ikarus|caravan)','^sign_(?:bus|parking|oneway|stop|pedcrossing|train|speed20|main|priority|roof_poctamt)','^panel_concrete','^monument_','^decal_damage_','^path_dirt','^bilboard_vodka']
EXTRA=['t_malusdomestica_2s_summer','t_malusdomestica_3s_summer','t_pyruscommunis_2s_summer','t_betulapendulae_2w_summer','t_betulapendulae_2s_summer','b_prunusspinosa_1s_summer','b_rosacanina_1s_summer','b_rosacanina_2s_summer','b_sambucusnigra_1s_summer','b_sambucusnigra_2s_summer']
def pool():
 d={}
 for n in REF:
  s=Path(n).stem
  if not (str(Path(n).parent.as_posix())[len('dz/structures/'):] in PLAN or any(re.search(p,s) for p in PATTERNS)):continue
  assert s not in d,s
  d[s]=n
 for s in EXTRA:
  n='dz/plants_bliss/'+('tree'if s[0]=='t'else'bush')+'/'+s+'.p3d'
  if (DZ.parent/n).exists():d[s]=n
 return d
def vertices(l,c):
 return np.array([xyz(q)for q in l.vertices],dtype=float).reshape(-1,3)+c
def caras(l):
 for t in l.faces:
  v=t.vertex_indices
  for i in range(2,len(v)):
   yield v[0],v[i-1],v[i]
def nearlod(m,res):
 return next((l for l in m.lods if abs(l.resolution/res-1.)<1e-5),None)
def limites(v):
 return np.stack([np.min(v,0),np.max(v,0)]).round(5)
def huella(v):
 if len(v)<3:return []
 a=sh.convex_hull(sh.multipoints(xz(v)))
 return sh.get_coordinates(a.simplify(.025)).round(5)
def extraer(kv):
 k,n=kv
 path=DZ.parent/n;raw=path.read_bytes()
 try:
  m=od.ODOL.from_bytes(raw,strict=True)
  c=matriz(xyz(m.model_info.bounding_center))
  visual=m.lods[0]
  assert visual.resolution<1e6 and not m.lod_errors
  v=vertices(visual,c)
  g=nearlod(m,1e13);r=nearlod(m,3e15);p=nearlod(m,4e15);mem=nearlod(m,1e15);lc=nearlod(m,2e15)
  pts=vertices(g,c) if g else np.empty((0,3))
  registro=dict(path=n,sha=code(raw),centro=c,auto=m.model_info.auto_center,icon=m.model_info.map_type,
       propiedad=m.model_info.property_class,caras=[len(q.faces)for q in m.lods if q.resolution<1e6],referencia=REF.get(n,0),
       visual=limites(v),fisico=limites(pts)if len(pts)else None,volumen=huella(v),casco=huella(pts)if len(pts)else [],puertas=[],acciones={},entradas={},prop=dict(g.named_properties)if g else {},puntos=[])
  sub=v[(v[:,1]<.3)&(v[:,1]>-3.)]
  if len(sub):registro['zocalo']=huella(sub)
  if g:
   for s in g.named_selections:
    if re.search(r'door|gate|vrata|dvere|vchod',s.name)and s.selected_vertices:
     a=pts[s.selected_vertices]
     registro['puertas'].append([s.name,limites(a)])
  if p:
   y=vertices(p,c)
   for s in p.named_selections:
    if re.search(r'^in\d+',s.name) and s.selected_vertices:registro['entradas'][s.name]=y[s.selected_vertices].mean(0).round(4)
  if mem:
   y=vertices(mem,c)
   for s in mem.named_selections:
    if re.search(r'axis|action|point|pos[0-9]|door',s.name) and s.selected_vertices:registro['acciones'][s.name]=y[s.selected_vertices].mean(0).round(4)
  if lc and lc.vertices:registro['puntos']=vertices(lc,c).round(4)
  if r and r.vertices:
   rw=vertices(r,c);registro['piso']=limites(rw)
   registro['pisada']=huella(rw[rw[:,1]<1.])
  return k,registro
 except Exception as x:
  return k,dict(path=n,error=repr(x)[:175])
@lru_cache(1)
def cat():return read(D0/'modelos.json')
def table(ks):
 for k in ks:
  q=cat()[k]
  if 'error'in q:print(k,q['error']);continue
  a,b=matriz(q['visual']); c=(a+b)*.5
  lados=b-a
  def xyz1(x):return ' '.join(map(str,np.round(x,1)))
  def door():
   for n,(lo,hi)in q['puertas']:
    if lo[1]>.99 or hi[1]<1.42 or 'twin' in n:continue
    pt=(matriz(lo)+hi)*.5
    yield n.replace('doors','')+':'+','.join(map(str,(pt-c)[::2].round(1)))
  print(k,xyz1(lados[[0,2]]),round(a[1],2),round(b[1],1),xyz1(c[::2]),' '.join(door())[:111], 'lc'+str(len(q['puntos'])) if q['puntos']else '')
if __name__=='__main__':
 ks=pool()
 print('inventario',len(ks),flush=True)
 with concurrent.futures.ProcessPoolExecutor(3)as jobs:
  reg=dict(jobs.map(extraer,ks.items(),chunksize=3))
 print('leídos',len(reg),flush=True)
 print([(k,v['error'])for k,v in reg.items()if 'error'in v][:12])
 save(D0/'modelos.json',reg)
