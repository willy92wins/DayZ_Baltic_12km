from seleccionR import *
from verKFinal import evalFinal
import krR6,krR5,costurasR,riosR
root=D/'R'
@lru_cache(None)
def incluye(k):
 return list(set(vecinosR(k))|set([r['i'] for r in read(root/'orillasR.json')['entradas'].values()if r['tramo']==k])|({16826258,16826259} if k=='KUREYA' else set()))
def ancho(k,st,m,fn):
 x,z,L=zonesR[k];q=L+2*m;n=int(np.ceil(q/st))
 return scene(x,z,q,n,fn,incluye(k))
@lru_cache(140)
def final(i):
 if i in (16828861,16828862)or i not in catalog:return complemento(i)
 return riosR.compiled(i)
def mundo(v):return [u.astype('<f4').astype(float)for u in v]
def confirmarKR():
 c=krR5
 q=read(D/'Rk/cauce.json')
 original=c.originalN
 a,b=c.id_prev,c.id_next
 g=[a,*c.ki,b]
 def modelo(i):return final(i)if i in c.ki else original(i)
 parts={i:mundo(modelo(i))for i in g}
 q['juntas']={}
 for idx in (1,3):
  st=[costurasR.medir(i,j,idx,modelo)for i,j in zip(g,g[1:])]
  polys=[sh.union_all(sh.polygons(parts[i][idx][:,:,::2]))for i in g]
  overlap=[float(f.intersection(j).area)for f,j in zip(polys,polys[1:])]
  poly=sh.union_all(polys)
  print('Kureya',idx,'puntas',[(r['n'],r['motor_xz'],r['motor_y'])for r in st],poly.geom_type,'solapes',overlap,flush=True)
  assert poly.is_valid and poly.geom_type=='Polygon'and not poly.interiors
  if idx==1:assert all(r['n']==2 and r['motor_xz']==r['motor_y']==0. for r in st)
  assert all(q0['n']>=2 or dz>0.01 for q0,dz in zip(st,overlap))
  assert all(f.distance(j)<.00001 for f,j in zip(polys,polys[1:]))
  q['juntas'][str(idx)]=dict(coordenadas=st,solapes_m2=overlap)
 q['compilado']=evalFinal(parts)
 krR6.verifyK(q['compilado'])
 q['apoyo_final']=krR6.baseKR({i:final(i)for i in c.ki})
 assert q['apoyo_final']['cubiertos_ahora']>=q['apoyo']['cubiertos_antes']
 return q
def contorno(d,wet,rad,brazo):
 v=contours(d,wet,brazo);p=v[lens(v[:,:2]-d['centro'])<rad]
 return float(np.max(p[:,2],initial=0.))
def cortes(d0,d1,case):
 rows={}
 for w,h in [('w','h'),('u','j')]:
  before=d0[w]>d0[h]+.008;after=d1[w]>d1[h]+.008
  t=before&~after;unit=d0['step']**2
  ori,n=ndi.label(before);end,m=ndi.label(after)
  parts=[];valid=True
  for j in range(1,n+1):
   u=ori==j;area=u.sum()*unit
   if area<.16:continue
   fr=np.bincount(end[u])[1:]*unit
   m=float(fr.max(initial=0.))
   pieces=int((fr>.18).sum())
   if pieces>1 or m<area*.60:valid=False
   parts.append([round(area,3),round(m,3),pieces])
  rows[w]=dict(partes=parts,valido=valid,m2=round(float(t.sum()*unit),2))
  if not valid:print('atencion',case,w,parts,flush=True)
 return rows
def releer():
 cambiar(bajo)
 desc=read(root/'orillasR.json')
 out={};zones={}
 for n,r in desc['entradas'].items():
  k,i=ids0[n];d=info(k,i,.047)
  X,Z=d['centro'];L=len(d['x'])
  post=scene(X,Z,d['step']*L,L,final,incluye(k))
  assert np.max(abs(post['x']-d['x']))<1e-6
  row={'i':r['i'],'x':X,'z':Z}
  for idx,(w,h)in enumerate([('w','h'),('u','j')]):
   pre=d[w]>d[h]+.008;new=post[w]>post[h]+.008
   v=ang(d,new,2.1);a=ang(d,pre,2.1)
   c0=contorno(d,pre,2.1,.58);c1=contorno(d,new,2.1,.58)
   if idx==0:
    print(n,round(a[0],1),'a',round(v[0],1),'corto',round(c0),round(c1),flush=True)
    assert v[0]+2.<a[0] and v[0]<51. and c1<c0+1.,(n,a,v)
   reg=d['guard']
   if not reg.is_empty:
    diff=(pre^new)&(d['dist']<3.41)
    assert not sh.intersects_xy(reg,d['x'][diff],d['z'][diff]).any(),n
   row[w]=dict(angulo=a,nuevo=v,corto=round(c0,2),corto_final=round(c1,2))
  out[n]=row
  if k not in zones:
   a=ancho(k,.074,8.5,complemento)
   b=ancho(k,.074,8.5,final)
   zones[k]=cortes(a,b,k)
 parts={k:[a[v]['partes']for v in ('w','u')]for k,a in zones.items()if not all(t['valido']for t in a.values())}
 print('trozos',parts,flush=True)
 return dict(piezas=out,zonas=zones,fuente=desc,excepciones=parts)
def go():
 cambiar(bajo)
 kr=confirmarKR()
 m=releer()
 assert not m['excepciones']
 save(root/'controlR.json',dict(compilacion=sha(root/'comparado.json'),kr=kr,orillas=m))
if __name__=='__main__':go()
