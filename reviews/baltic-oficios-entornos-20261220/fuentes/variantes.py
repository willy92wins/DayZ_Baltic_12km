"""Comparación local de variantes oficiales. Solo rutas, medidas y clases, sin exportar modelos."""
from terreno16 import *
def capas(m,n,t):
 if t not in m.v or t not in n.v:return dict(ambas=False)
 a,b=m.v[t],n.v[t]
 delta=max(float(cKDTree(x).query(y)[0].max())for x,y in [(a,b),(b,a)])
 def firmas(z):
  tris=np.rint(z.v[t][z.f[t]]*1000.).astype('i4')
  return collections.Counter(tuple(sorted(tuple(v)for v in tr))for tr in tris)
 return dict(ambas=True,vertice_mm=round(delta*1000,3),triangulos_iguales_al_mm=firmas(m)==firmas(n),caras=[len(m.f[t]),len(n.f[t])])
def revisar():
 ns=read(DAT/'nombres.json');num=read(DAT/'cantidad.json');conteo=dict(zip(ns,num,strict=True))
 f=DZ/'DZ/structures_sakhal/config.cpp';g=DZ/'DZ/structures/residential/config.cpp'
 doc=f.read_text('utf8',errors='replace');src=g.read_text('utf8',errors='replace')
 b=re.compile(r'class\s+(\w+)\s*:\s*(\w+)\s*\{\s*(?:scope\s*=\s*\d+;)?\s*model\s*=\s*"([^"]+)"',re.I)
 registros={}
 for a in b.finditer(doc):
  cl,base,path=a.groups();path=path.lower().replace(chr(92),'/').lstrip('/')
  if not re.match(r'dz/structures_sakhal/residential/(houses|medical)/',path):continue
  t=re.search(r'class\s+'+base+r'\s*:\s*\w+\s*\{.{0,300}?model\s*=\s*"([^"]+)"',src,re.S|re.I)if base.startswith('Land_')else None
  nuevo=forma(path)
  raw=(DZ/path).read_bytes().lower()
  r=dict(clase=cl,base=base,nueva=path,linea=1+doc.count('\n',0,a.start()),en_mapa=conteo.get(path,0),nieve_en_nombre='snow'in path,menciones_de_nieve=sorted({x.decode('ascii') for x in re.findall(rb'[a-z0-9_\\/.-]*snow[a-z0-9_\\/.-]*\.(?:rvmat|paa|p3d)',raw)})[:8])
  if t:
   previo=t.group(1).lower().replace(chr(92),'/').lstrip('/')
   m=forma(previo)
   r.update(original=previo,linea_base=1+src.count('\n',0,t.start()),existentes=conteo.get(previo,0),centro_delta_m=(nuevo.c-m.c).round(5),**{k:capas(m,nuevo,k)for k in 'GWF'})
  registros[cl]=r
  print(cl,r.get('existentes'),r['en_mapa'],len(r['menciones_de_nieve']),r.get('centro_delta_m'),[r.get(k,{}).get('vertice_mm')for k in 'GW'],[r.get(k,{}).get('triangulos_iguales_al_mm')for k in 'GW'],flush=True)
 pop={n:v for n,v in conteo.items()if v and 'structures_sakhal/'in n}
 print('Ya presentes',len(pop),sum(pop.values()),list(pop.items())[:12])
 save(E/'variantes.json',dict(mundo=WP,config_sakhal=sha(f),config_residencial=sha(g),clases=registros,ya_presentes=pop))
if __name__=='__main__':revisar()
