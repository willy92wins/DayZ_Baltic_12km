from superficie import *
# Aproximación de posición en el encuadre. El cálculo no sustituye a otra visita.
def view(f,x,y,lens):
 eye=np.array(f['feet'])+[0.,1.60,0.]
 fw=np.array(f['target'])-eye;fw/=np.linalg.norm(fw)
 rt=np.cross([0,1,0],fw);rt/=np.linalg.norm(rt);dn=np.cross(rt,fw)
 ray=fw+(x-800)/lens*rt+(y-450)/lens*dn
 return eye,ray
def cast(f,x,y,lens,triangles,ids):
 eye,ray=view(f,x,y,lens)
 t=triangles
 d0=t[:,0]-eye
 a=t[:,1]-t[:,0];b=t[:,2]-t[:,0]
 dot=lambda u,v:np.sum(u*v,axis=1)
 normal=np.cross(a,b)
 denom=dot(ray,normal)
 dist=dot(d0,normal)/np.where(abs(denom)>1.e-10,denom,1.)
 intercept=ray*dist[:,None]-d0
 tol=-1e-8
 A=dot(normal,np.cross(intercept,b));B=dot(normal,np.cross(a,intercept))
 good=(dist>0)&(abs(denom)>1e-10)&(A>=tol)&(B>=tol)&(A+B<=dot(normal,normal)+1.e-8)
 hit=np.flatnonzero(good)
 if not len(hit):return [None]
 h=hit[np.argmin(dist[hit])]
 contact=eye+dist[h]*ray
 return [int(ids[h]),*(float(round(v,3))for v in contact)]
def prepare(f):
 x,_,z=f['feet']
 a=vecinos()
 ss=a['ids'][np.max(abs(a['matrix'][:,9::2]-[x,z]),axis=1)<85]
 T=[];I=[]
 def add(t,i):
  T.append(t);I.extend([i]*len(t))
 for i in ss:
  g,wc=getgeo(int(i))
  for k,t in [(int(i),g),(-int(i),wc)]:
   v=t[:,:,::2]-[x,z]
   add(t[np.all((v.min(1)<42)&(v.max(1)>-42),axis=1)],k)
 xx=(np.arange(-9,10)+int(x/6))*6;zz=(np.arange(9,-10,-1)+int(z/6))*6
 X,Z=np.meshgrid(xx,zz)
 pts=np.dstack([X,alturas(X,Z),Z])
 for corners in [[(0,0),(1,0),(1,1)],[(0,0),(0,1),(1,1)]]:
  add(np.stack([pts[a:a+18,b:b+18]for a,b in corners],axis=2).reshape(-1,3,3),0)
 return np.vstack(T),np.array(I)
def main():
 pics={q['id']:q['frames'][0] for q in read(O/'Baltic-Recorrido-Fotos/indice.json')['items']}
 targets=dict(ZCURVA=[(227,775),(280,775),(350,775),(590,618),(740,533)],TOS2=[(480,452),(480,488),(480,526),(460,581),(580,554),(1210,560)],SUYDA=[(180,644),(180,666),(500,554),(500,574),(650,502)],TPUENTE=[(835,443)],TIGX=[(740,312),(770,343),(780,394)])
 versions={i:s for s in ('Ribera','Relieve','Natural','Recorrido')for i in read(O/('Baltic-'+s+'.json'))['modelos_leidos']}
 out={}
 for k,p in targets.items():
  f=pics[k];t,ids=prepare(f)
  shots=[]
  for x,y in p:
   rows=[cast(f,x,y,u,t,ids)for u in [838,896,947]]
   shots.append(dict(x=x,y=y,proyecciones=rows))
  print(k,[(q['x'],q['y'],[v[0]for v in q['proyecciones']])for q in shots])
  used=sorted({abs(v[0])for q in shots for v in q['proyecciones']if v[0]})
  areas={}
  for i in used:
   l=odol(i).lods[0]
   labels=[l.materials[s.material_index].material_name.split('\\')[-1]if s.material_index>=0 else 'grava base'for s in l.sections if grava(l.textures[s.texture_index])]
   areas[str(i)]=dict(modelo=model(i),grava=labels,ultima=versions.get(str(i)))
   print(' ',i,labels,versions.get(str(i)))
  out[k]=dict(toma=f['sha'],version=f['version'],estimacion=shots,modelos=areas)
 save(D/'puntos_foto.json',out)
if __name__=='__main__':main()
