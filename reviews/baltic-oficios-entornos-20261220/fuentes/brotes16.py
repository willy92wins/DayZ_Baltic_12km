"""Grupos de especies locales, medidas con su pivote de raíz. Nunca se despeja una planta para hacerles sitio."""
from roce16 import *
FLORA={
 1:[(-4.81,.89,20,.78),(-5.83,1.87,18,.89),(-6.48,.46,36,.82),(4.59,1.39,25,.86),(5.63,2.1,14,.89),(7.22,-.11,49,.81)],
 2:[(.584,2.804,20,.58),(2.525,2.985,18,.86),(3.119,2.01,36,.56),(-6.751,-.76,22,.74)],
 3:[(2.943,.273,36,.52),(-4.52,.953,20,.54),(5.016,1.169,20,.61)],
 4:[(-3.425,.665,36,.57),(-4.873,3.717,18,.69),(-3.926,3.882,20,.61)],
 5:[(-4.424,1.736,20,.56),(-5.834,1.883,18,.62),(-5.093,2.827,36,.57),(2.101,2.296,36,.5)],
 6:[(-5.94,2.18,20,.57),(-8.641,1.351,18,.81),(-8.657,2.604,22,.68),(-7.529,2.598,36,.62)],
 7:[(-2.902,2.344,22,.73),(-3.449,3.721,18,.82),(-1.209,2.093,20,.59),(5.598,2.957,22,.83),(6.847,.879,36,.632),(7.692,2.851,18,.74),(6.953,3.897,20,.68)],
 8:[(-4.541,.277,20,.74),(-5.296,4.631,55,.816),(-6.411,6.051,53,.821),(4.852,-2.015,20,.69),(5.791,-1.311,55,.79),(6.677,-2.254,20,.81)],
 9:[(-5.582,1.424,55,.81),(-6.872,2.481,53,.96),(-6.96,.171,20,.68),(3.544,4.217,55,.8),(4.772,3.695,20,.69),(5.575,5.384,53,.63),(5.252,-1.82,20,.67),(-7.544,11.346,55,.74)],
 10:[(-2.579,1.643,20,.61),(-4.915,1.228,18,.87),(-5.61,1.97,22,.71),(5.167,.187,18,.72),(5.892,-.703,20,.66),(6.392,.501,36,.75)],
 11:[(-4.188,3.821,18,.848),(-4.911,4.721,20,.55),(-3.741,4.845,36,.57),(7.986,4.204,22,.734),(8.291,5.507,18,.756),(6.899,5.198,20,.73),(4.801,-3.93,20,.67)],
 12:[(-4.45,3.261,25,.93),(-3.522,3.919,24,.82),(-5.528,4.839,53,.74),(5.449,2.214,49,.77),(6.633,2.399,24,.86),(6.314,.719,25,.81)],
 13:[(-3.411,.326,20,.7),(-4.501,.537,25,.86),(-3.465,2.995,49,.89),(2.27,1.55,20,.72),(3.146,2.379,18,.77),(4.278,1.293,36,.762)],
 14:[(-1.397,2.576,50,.87),(-4.576,4.119,299,.79),(-5.932,2.36,55,.846),(-2.642,4.054,25,.784),(4.571,.753,67,.83),(6.384,3.119,53,.94),(4.765,-.928,55,.7),(-4.981,-1.321,25,.83),(1.541,6.127,53,.89)],
 15:[(-3.827,.183,20,.74),(-4.774,1.822,18,.81),(-5.269,1.042,36,.67),(4.714,1.246,22,.7),(5.915,.657,20,.77),(4.351,-5.459,20,.69),(-6.316,-4.314,36,.56)],
 16:[(-2.301,3.757,20,.69),(-3.806,3.613,18,.801),(-4.451,2.876,36,.59),(6.788,-.046,20,.72),(5.379,4.429,18,.77),(6.384,4.242,36,.63),(2.735,5.095,22,.68)]}
def sembrado(i,show=False):
 l=lugar(i);cen=np.random.default_rng(746+i)
 m=construir(l.key,1)
 base=sh.union_all([sh.convex_hull(sh.multipoints(p[:,:2]))for _,_,p,fac in m.solids])
 limite=libre(i);otros=[]
 for uid,(n,b,g,w,s)in l.fijas.items():
  if uid in l.ids:g=cine()[2]if i==6 else sh.box(*b[0,::2],*b[1,::2])
  otros.extend([g,w])
 obst=sh.union_all(otros+[base])
 caminos=sh.union_all([g.buffer({'tren':3.,'pistas':2.7,'caminos':1.48,'principales':4.3,'carreteras':3.51}.get(k,.77))for k,g in l.red.items()])
 existentes=[(sh.Point(pos),gr['radio']*es)for uid,pos,gr,es in l.vegetacion()if max(abs(pos))<19.]
 vivos=[]
 for x,z,k,esc in FLORA[i]:
  gr=ca.GR[k];p=sh.Point(x,z);v=esc*gr['radioV'];r=esc*gr['radio']
  a=r*.59+v*.41
  sep=min([p.distance(pos)-u for pos,u in existentes])
  control=[p.distance(obst)-a-.071,p.distance(limite)-a-.172,p.distance(caminos)-a-.16,sep-r-.069,l.h([x,z])+l.xyz[1]-1.51]
  if min(control)<0:
   if show:print('descartar',i,(x,z),np.round(control,2))
   continue
  g=float(cen.uniform(-179,179));rot=mat(g)*esc
  xx,zz=l.w([x,z]);y=float(cot([xx,zz],H))-.017
  n=gr['modelo'];origen=np.array([xx,y,zz]);centro=np.array(gr['centro'])
  ma=np.r_[rot.ravel(),origen+centro@rot].astype('<f4')
  assert np.linalg.norm(ma[9:]-centro@ma[:9].reshape(3,3)-origen)<.001
  assert n==N[k] and (DZ/n).is_file()
  vivos.append(dict(path=n,sha=gr['sha'],matrix=ma,uso='ribera',ref=l.key+'.V'+str(len(vivos)+1),nombre=Path(n).stem,origen=origen,escala=esc,rumbo=g,local=[x,z],margen=min(control)))
  existentes.append((p,r))
 return vivos
if __name__=='__main__':
 for i in FLORA:
  qq=sembrado(i)
  print(i,len(qq),'/',len(FLORA[i]),[Path(q['path']).stem for q in qq if q['escala']>.785 and i==14],flush=True)
