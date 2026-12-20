from sectores import *
from collections import defaultdict
def tabla():
 f=B/'baltic_trial.wrp';raw=f.open('rb').read(27<<20)
 parts=vv.native_prefix(raw)[0]
 r=vv.Reader(parts['materials'],time.monotonic()+80.)
 g=r.tree(2,256,256);assert r.pos==len(parts['materials'])
 q=vv.Reader(raw,time.monotonic()+80.);q.pos=sum(map(len,parts.values()))
 m=[(q.string().decode().replace('\\','/'),q.take('<B')) for _ in range(q.u32())]
 assert g.min()>0 and g.max()<len(m)
 save(B/'materiales.json',[t for t,b in m])
 b=io.BytesIO();np.save(b,g);put(B/'matrices.npy',b.getvalue())
if not (B/'matrices.npy').is_file():tabla()
rnames=read(B/'materiales.json');assigned=np.load(B/'matrices.npy')
def material(x,z):
 return rnames[assigned[int(z//48),int(x//48)]]
centros={
 'ZS':(1407.4,1114.6,6.6,8.4),'ZT':(1420.8,1135.,7.1,10.1),'ZP':(1431.3,1151.,6.15,7.15),
 'SA':(5966.3,4484.,8.5,5.1),'SB':(5977.3,4485.9,5.6,5.2),
 'KR':(5873.5,1236.65,4.4,5.9),'KO':(5881.5,1237.6,6.35,8.8),
 'TI':(11267.,6549.3,6.4,7.8),'TF':(11277.8,6554.1,6.5,8.35),
 'MG':(11134.,8726.,2.85,2.85),'VR':(5215.,5890.,6.25,4.2)}
if __name__=='__main__':
 for k,(x,z,a,b) in centros.items():
  ma=sorted({Path(material(x+dx,z+dz)).stem for dx in (-a,0,a)for dz in (-b,0,b)})
  print(k,round(x%48,1),round(z%48,1),ma)
  n=material(x,z)
  print(' ',re.findall(r'cp_([a-z0-9_]+)_ca.paa',data(n).decode('latin1')))
