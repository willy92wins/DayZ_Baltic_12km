from regional import *
sys.path.insert(0,str(TALLER/'micros'))
import lzokay
orden=vv.tile_order()
inversa=np.argsort(orden)
def leer_clases(buf,ini):
 r=vv.Reader(buf[:32<<20],time.monotonic()+15);r.pos=ini
 cs=[]
 for j in range(r.u32()):
  a=r.pos
  cls=r.string().decode('ascii');path=r.string().decode('ascii').replace('\\','/').lower()
  x,y,z,i,k=r.take('<3fII')
  cs.append((cls,path,(x,y,z),i,k,bytes(buf[a:r.pos])))
 return cs,r.pos
class Mundo:
 def __init__(self,path,origen=False):
  self.path=path
  buf=self.buf=path.read_bytes()
  if origen:
   (s,ini,pr),self.obj=abrir(buf)
  else:
   s,ini,pr=vv.world_sections(buf[:(32<<20)],len(buf))
   self.obj=np.frombuffer(buf,dtype=vv.DTYPE,count=s['count'],offset=s['offset'])
  self.s=s;self.ini=ini;self.pr=pr;self.n=s['names'];self.h=s['heights'];self.secciones=s['sections']
  self.img=self.secciones['image']
  self.per=np.frombuffer(s['persistent'],'u1')
  self.tabla=buf[sum(map(len,self.secciones.values())):ini]
  self.atributos,self.ecl=leer_clases(buf,ini)
  self.carretera=buf[pr:s['offset']]
  self.mapa=memoryview(buf)[s['offset']+self.obj.nbytes:]
  self.limobj=np.r_[s['object_tiles'].ravel()[orden],self.obj.nbytes].astype('i8')//64
  self.limmap=np.r_[s['map_tiles'].ravel()[orden],s['map_size']].astype('i8')
  assert self.limobj[0]==self.limmap[0]==0 and len(self.mapa)==s['map_size']
  assert np.all(np.diff(self.limobj)>=0)and np.all(np.diff(self.limmap)>=0)
 def trozo(self,j):
  return self.mapa[self.limmap[j]:self.limmap[j+1]]
 def grupo(self,j):
  return self.obj[self.limobj[j]:self.limobj[j+1]]
 def imagen(self):
  r=vv.Reader(self.img,time.monotonic()+60)
  return bytes(r.block(r.u32()))
def lectura(root):
 esc=read(root/'entrada_sector.json')
 a=Mundo(WRP,True)
 b=Mundo(root/'nativo/output/baltic_trial.wrp')
 h,g=firme()
 assert code(b.h.tobytes())==esc['terreno']==code(h.tobytes())
 assert a.s['materials']==b.s['materials']
 assert a.s['subdivision']==b.s['subdivision']
 e,toca=actos(a.obj,esc['nuevos'],h)
 assert sorted(toca)==esc['toca']
 return a,b,e,esc
def comparacion(a,b,e,esc):
 pre=[(k,len(d),len(b.secciones[k]),d==b.secciones[k])for k,d in a.secciones.items()]
 print('secciones',pre)
 print('imágenes equivalentes',a.imagen()==b.imagen())
 cl0=set(c[:5]for c in a.atributos)
 cl1=set(c[:5]for c in b.atributos)
 print('clases',len(cl0),len(cl1),len(cl1&cl0),Counter(c[0]for c in cl1-cl0).most_common(10))
 print('inventarios',len(a.n),len(b.n),'nuevos',len(set(b.n)-set(a.n)))
 print('valores',[(k,int(np.max(i)),int(np.max(j)))for k,i,j in zip(('first','second'),a.s['tiles'],b.s['tiles'])])
 print('cumbres',len(a.s['peaks']),len(b.s['peaks']))
 for k in range(4):
  mask=expandir(esc['toca'],k)
  if k:mask&=~expandir(esc['toca'],k-1)
  diff={};print('ANILLO',k,mask.sum(),flush=True)
  for n,x,y in [('primary',a.s['tiles'][0].ravel(),b.s['tiles'][0].ravel()),('secondary',a.s['tiles'][1].ravel(),b.s['tiles'][1].ravel()),('persistent',a.per,b.per)]:
   d=mask&(x!=y)
   print(n,int(d.sum()),Counter(zip(x[d].tolist(),y[d].tolist())).most_common(4))
  iset=np.flatnonzero(mask[orden])
  d=[j for j in iset if a.trozo(j)!=b.trozo(j)]
  print('mapa',len(d),'cantidad',sum(len(a.trozo(j))!=len(b.trozo(j))for j in d),'objetos diferentes',sum(set(a.grupo(j)['ids'])!=set(b.grupo(j)['ids'])for j in iset))
  for j in d[:2]:
   print(' ',orden[j],len(a.trozo(j)),len(b.trozo(j)),a.trozo(j)[:18].hex(),b.trozo(j)[:18].hex())
 for key in ('shape','reserved'):print(key,Counter(a.obj[key].tolist()).most_common(5),Counter(b.obj[key].tolist()).most_common(5))
 print('PE',a.s['peaks'][:3],b.s['peaks'][:3])
if __name__=='__main__':comparacion(*lectura(TALLER/sys.argv[1]))
