from cauceR import *
Q25=D/'R25f'
from piezas51 import textures
from pieN import reduce
from leerR import limitesR
from finoN import enlace
def completar():
 rows={}
 for i in newIds:
  m=odol(i);l=m.lods[0];rd=m.lods[-1];g=m.lods[-3];p=pose(i)
  t=textures(l);r=textures(rd)
  q=triangles(i,l,lambda t:True)
  assert len(m.lods)==4 and t.keys()==catalog[16828856]['v'].keys()and r.keys()==catalog[16828856]['rd'].keys()
  assert i not in hcat and np.array_equal(p[:3],np.eye(3))and not m.lod_errors
  assert np.sum(tab['model']==item(i)['model'])==1
  lo=q.min((0,1));hi=q.max((0,1))
  assert len(q)==len(l.faces)and len(g.faces)==len(antiguo(i)[0])*8
  rows[str(i)]=dict(i=i,where=['BA25'],name=model(i),edit=False,axis=True,sha=code(data(model(i))),lo=lo.tolist(),hi=hi.tolist(),center=xyz(m.model_info.bounding_center).tolist(),faces=[len(l.faces)for l in m.lods],parts=len(g.named_selections),rd=r,v=t,geo=dict(g.named_properties))
 return rows
def antes0():
 ground[:]=h0
 d=scene(12158.,8139.,23.,777,lambda i:antiguo(i)if i>=16828857 else prim(i),[*newIds,id_prev])
 rows={}
 for nombre,kw,kg in [('vista','w','h'),('contacto','u','j')]:
  wet=d[kw]>d[kg]+.008
  tags=peaks(d,wet,[12158.5,8139],10.,1.08)[0][:3]
  rows[nombre]=dict(picos=tags,segmentos=int(ndi.label(wet)[1]))
 return rows
def comprobar(rows):
 for k,g in rows.items():
  assert g['ancho_m'][0]>(2.22 if k=='vista'else 1.80)
  assert g['cambio_eje_m']<.027 and g['prof_min_m']>(.176 if k=='vista'else .106)
  assert g['picos'][0][2]<30. and g['segmentos']==1 and g['max_expuesto_m']<-.053
def rematar():
 Q25.mkdir(exist_ok=True)
 save(Q25/'catalogo.json',completar())
 antes=antes0()
 print(antes)
 parts=molde()
 rows={};v2={}
 for i,grp in parts.items():
  t,w,g,u=grp
  assert np.array_equal(t,g)
  # Preservar el perímetro y el arranque de las distintas piezas. Verificar sobre toda la superficie de solape.
  b,tol=reduce(t,.0055,.86)
  print(i,len(t),len(b),round(tol,6))
  assert b[:,:,2].min()>8133.16 and w[:,:,2].min()>8133.16 and u[:,:,2].min()>8133.16
  rows[str(i)]=dict(base=len(t),piezas=len(b),tolerancia_m=tol)
  v2[i]=b,w,b,u
 assert len(v2)==4
 limitesR(v2)
 m=medidas(v2)
 comprobar(m)
 for i,grp in list(v2.items())+[(id_next,originalN(id_next))]:
  p=Q25/f'{i}.npz'
  if not p.is_file():np.savez(p,*grp)
  with np.load(p) as f:assert all(np.array_equal(a,b)for a,b in zip(grp,f.values()))
 for ext in ('.npy','.json'):enlace(P25/('16828843'+ext),Q25/('16828843'+ext))
 c,L,*_=trazado()
 g=np.vstack([q[0]for q in v2.values()])
 save(Q25/'tramo.json',dict(largo_m=L,muestras=546,trazado=way,nodos=bajo,original=antes,modelos=rows,diseno=m,geometria_min_z=float(g[:,:,2].min()),referencia='Los giros se miden con dos brazos de 1,08 m sobre la ribera suavizada a 27,5 cm. La sección transversal se mide cada 2 cm.'))
if __name__=='__main__':rematar()
