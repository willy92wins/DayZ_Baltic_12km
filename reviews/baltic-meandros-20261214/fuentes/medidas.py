from tallar import *
from hilo import witness
from piedras import stones
from copy import deepcopy
def endsets(k,i):
 old=prior/'evidencia'/('cauce-'+k+'.json')
 if k in ('LE','SA'):a=sh.from_wkb(bytes.fromhex(read(old)['w']))
 else:a=sh.from_wkb((P/f'origen-{k}-{i}.wkb').read_bytes()) if (P/f'origen-{k}-{i}.wkb').exists()else None
 if a is None:
  names0=read(P/'extremos.json')[k][i]
  return [sh.from_wkb(bytes.fromhex(b))for b in names0]
 return sides(a,k)
def profile(k,w,scale):
 # Ignore 10-micron overlay seams in the shoreline statistic only. Same 1 mm cleanup on both outlines.
 w=w.buffer(.001).buffer(-.001)
 rim=components(w)[0].exterior
 q=np.arange(0.,rim.length,.05)
 a,p,b=[sh.get_coordinates(sh.line_interpolate_point(rim,(q+h)%rim.length))for h in (-scale,0,scale)]
 dist=np.full(len(p),1.e6)
 for name,(kk,x,z,r,*_) in zones.items():
  if kk==k:dist=np.minimum(dist,np.abs(p-[x,z]).max(1)-r)
 keep=dist<.001
 if k in ('LE','SA'):keep=sh.distance(line(k),sh.points(p))<8.5
 a,p,b=(x[keep]for x in (a,p,b))
 theta=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',unit(p-a),unit(b-p)),-1.,1.)))
 peak=np.flatnonzero(theta>35);clusters=[]
 for group in np.split(peak,np.flatnonzero(np.diff(peak)>1)+1):
  if not len(group):continue
  i=group[theta[group].argmax()]
  clusters.append([int(round(theta[i])),*np.round(p[i],1).tolist()])
 return dict(n=len(p),peores=sorted(clusters,reverse=True)[:6],media=round(theta.mean(),3),p90=round(np.percentile(theta,90),3),p99=round(np.percentile(theta,99),3),sobre35=round(np.mean(theta>35)*100,3),sobre60=round(np.mean(theta>60)*100,3),max=round(max(theta),2))
def physical(root,db,ad,report):
 rows=read(root/'models.json')
 control={}
 for row in rows:
  i=row['oid'];f=root/'native/output'/Path(row['name']).name
  md=od.ODOL.from_bytes(f.read_bytes(),strict=True)
  c=control[str(i)]={}
  for j in [0,len(md.lods)-1,len(md.lods)-3]:
   a=tri(obj(i).lods[j],pose(i))if obj(i).lods[j].faces else []
   b=tri(md.lods[j],pose(i))
   if len(a):c[j]=delta(a,b)
  for tag in ('gravaV','grava','col'):c[tag]=report[str(i)+tag]
  print(i,'invariancia',c)
 save(P/'modelos_leidos.json',control)
 print('aviso rendimiento','PerfWarning' in (root/'native.log').read_text(errors='replace'))
def evaluate(folder):
 extend()
 root=P/folder
 db,ad,report=dbcompiled(root)
 physical(root,db,ad,report)
 g=np.load(P/'alturas_finales.npy')
 log={}
 for k in ('SU','Z1','LE','SA'):
  log[k]={};m=log[k]
  rows,shared=gapsAll(k,g,db);m['limites']=rows
  a,b=[river(d,k,g) for d in db]
  for i,q in enumerate([a,b]):
   old=initial(k,i)
   diff=q.symmetric_difference(old)
   lock=blocked(win[k])
   delta1=q.difference(old.buffer(.00015)).intersection(lock).area+old.difference(q.buffer(.00015)).intersection(lock).area
   extra=[(round(v.area,6),[round(x,3)for x in v.bounds])for v in components(q)[1:] if v.difference(old).area>.0002 or not any(p.intersection(v).area>v.area*.5 for p in components(old)[1:])]
   holes=[dict(area=sh.Polygon(t).area,extent=list(t.bounds))for t in components(q)[0].interiors if sh.Polygon(t).area>.002 and not any(sh.Polygon(t).intersection(sh.Polygon(s)).area>.95*sh.Polygon(t).area for s in components(old)[0].interiors)]
   rows[i].update(islas_nuevas=holes,protegido_exacto=diff.intersection(lock).area,fuera_total=delta1,antes=len(components(old)),ahora=len(components(q)),bolsas=extra)
   print(k,'bolsas y limite',i,len(components(old)),len(components(q)),extra[:4],delta1)
  if k in ('LE','SA'):
   m['paso']={str(d):wetcheck(k,a.intersection(b),d)for d in (0,.5,.6,.7,.8)}
  else:
   m['paso']={str(d):wetcheck(k,shared,d)for d in (0,.15,.3,.5,.6,1.,1.25)}
  print('paso',k,m['paso'])
  for axis,w in [('antes',initial(k,1)),('despues',b)]:
   m[axis]={str(h):profile(k,w,h)for h in [1,2,6]}
   print('giro',k,axis,[(m[axis][str(j)]['sobre35'],m[axis][str(j)]['sobre60'])for j in [1,2,6]],m[axis]['1']['peores'])
  save(P/'margen_final.json',log)
 print('apoyos')
 fit0=fit(g,db,ad,prior/'evidencia/finales')
 stones(g,db);witness(db,ad)
 save(P/'invariantes.json',dict(grava=report,anclajes=fit0))
if __name__=='__main__':evaluate(sys.argv[1])