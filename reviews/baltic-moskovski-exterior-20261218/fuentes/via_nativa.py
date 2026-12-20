"""Mismos tres niveles, memoria, apoyos y Roadway de los cuatro modelos del WRP."""
from arranques import *
from edificio import punto,cara,cc,PINBIN,BIN,vinculos,blank,sp
from recurso import block
def cuerpo(m,back,res):
 l=blank(res)
 pts={}
 def idp(t):
  key=tuple(t.round(6))
  if key not in pts:pts[key]=punto(l,t)
  return pts[key]
 for g,k,p,st in sorted(m.faces,key=lambda a:a[1]):
  q=back(p)
  assert np.max(abs(st))<8 and np.isfinite(st).all()
  dif=st[1:3]-st[0]
  assert abs(dif[0,0]*dif[1,1]-dif[0,1]*dif[1,0])>1.e-11,(g,k,p,st)
  ids=[idp(t)for t in q]
  assert len(set(ids))==len(p)
  cara(l,ids,normal(q),st,*pareja(k))
 return l
def nuevo(n,t):
 mod,tr,back=carga(n);niv=[]
 niveles=[armazon(Taller(i+1,n),mod,tr)for i in range(3)]
 for i,me in enumerate(niveles):
  res=mod.lods[i].resolution
  l=cuerpo(me,back,res)
  mod.lods[i]=l
  if i==0:
   for grupo,rol,pts,caras in me.solids:
    block(mod.lods[3],back(pts),caras,'',component=True)
   for g,rol,pts in me.road:
    assert n==MUELLE and rol=='wood_planks_ext'
    # La pareja nueva incluye exactamente los mismos puntos iniciales.
    q=back(pts)
    assert normal(q)[1]<-.99
    block(mod.lods[-1],q,[(0,1,2),(0,2,3)],mod.lods[-1].faces[-1].texture,q[:,[0,2]]*.25,road=True,orient=np.array([0.,1.,0.]))
   print(n,'obstáculos de espera',len(me.solids),flush=True)
  niv.append(me.counts())
  print(res,len(l.points),len(l.faces),me.counts()['tris'],flush=True)
 f=io.BytesIO();mod.write(f);b=f.getvalue()
 mod._verify_against(py.P3D(io.BytesIO(b)))
 put(t/(n+'.p3d'),b)
 return dict(mlod=code(b),niveles=niv,volumen=len(mod.lods[3].selections),roadway=len(mod.lods[-1].faces))
def exportar(root,mat):
 orig=fuente()
 p=root/'project';d=p/WORLD/'rail';mo=p/DIRECT
 d.mkdir(parents=True,exist_ok=True);mo.mkdir(exist_ok=True)
 vinculos(p)
 db=read(mat/'materia.json')
 for ext,k,key in [('paa','paa','paa'),('rvmat','mat','bin')]:
  for n,obj in db[k].items():
   if n.split('_')[0]not in ('muelle','viajero'):continue
   path=mat/'materiales'/(n+'.'+ext)
   assert sha(path)==obj[key]
   a=mo/path.name
   if not a.exists():a.hardlink_to(path)
   assert sha(a)==obj[key]
 assert len(list(mo.iterdir()))==8
 info={n:nuevo(n,d)for n in VIAS}
 assert {a.stem for a in d.glob('*.p3d')}==set(VIAS)
 dst=root/'native';out=dst/'output'
 out.mkdir(exist_ok=True,parents=True)
 (dst/'resources/rail').mkdir(parents=True,exist_ok=True)
 cmd=cc.directory_command(p,dst,d/(VIAS[0]+'.p3d'))
 cmd[6]='-textures='+str(dst/'resources/rail');cmd[-1]='*.p3d'
 assert Path(cmd[0])==BIN and sha(BIN)==PINBIN
 com=cc.raw_command(cmd)
 rc=dst/'motor.log'
 if not rc.exists():
  with rc.open('xb')as log:
   t0=time.monotonic()
   proc=sp.Popen(com,cwd=p,executable=str(BIN),stdin=sp.DEVNULL,stdout=log,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW)
   print('Binarize',proc.pid,flush=True)
   ret=proc.wait()
  print('retorno',ret,'segundos',round(time.monotonic()-t0,2),flush=True);assert ret==0
 assert {f.stem for f in out.glob('*.p3d')}==set(VIAS)
 for n in VIAS:
  b=(out/(n+'.p3d')).read_bytes()
  model=od.ODOL.from_bytes(b,strict=True)
  info[n].update(odol=code(b),bytes=len(b),fuente=orig[n])
  for z,l in zip(model.resolutions,model.lods):
   print(n,round(z,3),len(l.vertices),len(l.faces),len(l.sections),len(l.named_selections),flush=True)
   assert 0<len(l.vertices)<32768
 save(root/'vias.json',dict(ficheros=info,bin=PINBIN,cmd=com,materia=sha(mat/'materia.json'),log=sha(rc)))
if __name__=='__main__':exportar(T/sys.argv[1],T/sys.argv[2])
