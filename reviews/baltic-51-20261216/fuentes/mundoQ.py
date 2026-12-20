from cauceQ5 import *
from mundo51 import cab,lzokay
from via import sales,grid,lines
def sitio():
 wet,cover,digest=wet0()
 assert digest=='2305690ebdfa08210a02d0ddbde282e92b7297e08ff18dd962c78e82b1b987b3'
 m=np.load(D/'limites.npz');x,z,h=bajo[0]
 key=2047-z//6,x//6
 assert m['humedal'][key] and not any(m[k][key]for k in m if k!='humedal')
 assert not wet[key]and cover[key]==10
 i,j=np.where(wet)
 xp=np.abs(j*6.-x);zp=np.abs(12282.-i*6.-z)
 # El soporte del nodo cabe en +-6 m. Hasta las celdas reales de 6 m queda un margen positivo.
 distance=float(np.hypot(np.maximum(xp-9.,0.),np.maximum(zp-9.,0.)).min())
 assert distance>=3.
 ub=tab[(abs(tab['matrix'][:,9]-x)<=6.01)&(abs(tab['matrix'][:,11]-z)<=6.01)]
 assert all(int(v['ids'])in newIds for v in ub)
 return dict(nodo=[x,z,h],clase=int(cover[key]),limite_dilatado=bool(m['humedal'][key]),worldcover=digest,holgura_minima_humedal_m=distance,objetos_en_entorno=[int(t)for t in ub['ids']],zonas_ocupadas=[])
def accesos(v):
 a=read(D/'N/compatibilidad.json')
 assert a['mundo_N']==v['base_N']
 x,z,y=bajo[0];delta=[]
 for c in sales:
  k=c['k'];s=float(c['s']);u0=float(lines()[k]['width'][c['i']])
  offsets=np.unique(np.clip(np.array([-u0+.04,-2.36,-1.55,-.81,0,.81,1.55,2.36,u0-.04]),-u0+.04,u0-.04))
  Q=grid(k,s+np.arange(-960,961)*.025,offsets)
  distance=float(np.min(lens(Q-[x,z])))
  assert distance>100.
  delta.append([k,s,distance])
 assert len(delta)==17
 assert set(map(str,newIds)).isdisjoint(a['piezas_identicas'])
 a.update(mundo_N_previo=a['mundo_N'],mundo_Q=v['despues'],alturas_identicas=False,alturas_en_los_cruces_identicas=True,distancia_al_nodo_modificado_m=delta)
 save(D/'Q/compatibilidad.json',a)
def runq():
 src=D/'N/baltic_trial.wrp';target=D/'Q/baltic_trial.wrp';target.parent.mkdir(exist_ok=True)
 v=read(D/'N/mundo.json')
 assert sha(src)==v['despues']=='b918e71047bc7ca8b97b060cab199abb6deb2f7eeb3a726b21eff51b48b0c8ac'
 raw,n,cut=cab(src)
 aplicar();assert np.array_equal(n['heights'],ground)
 info=sitio()
 cambiar(bajo)
 assert np.sum(n['heights']!=ground)==1 and np.sum(ground!=h0)==7
 block=lzokay.compress(ground[::-1].tobytes())
 assert lzokay.decompress(block,ground.nbytes)==ground[::-1].tobytes()
 if not target.is_file():
  with src.open('rb') as f,target.open('xb') as z:
   z.write(raw[:cut-len(n['sections']['height'])]);z.write(block);f.seek(cut);shutil.copyfileobj(f,z,4<<20)
 h2,n2,c2=cab(target)
 assert np.array_equal(ground,n2['heights'])
 for k,r in n['sections'].items():
  if k!='height':assert n2['sections'][k]==r
 digest=hashlib.sha256()
 with src.open('rb')as a,target.open('rb')as b:
  a.seek(cut);b.seek(c2)
  while True:
   t=a.read(2<<20);assert b.read(2<<20)==t
   if not t:break
   digest.update(t)
 assert digest.hexdigest()==v['resto']
 x,z,y=bajo[0]
 v['nodos'].append([x,z,float(h0[2047-z//6,x//6]),float(ground[2047-z//6,x//6])])
 v.update(base_N=v['despues'],despues=sha(target),preservadas=int((ground==h0).sum()),corteQ=c2,control_humedal=info)
 save(target.with_name('mundo.json'),v)
 accesos(v)
 print('WRP',v['despues'],info)
if __name__=='__main__':runq()
