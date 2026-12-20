from sBLecho import *
import base64,zlib
zonas.update(L=(3159.,4135.,47.),Z=(1409.,1126.,43.),L1=(3146.5,4122.,17.),L2=(3174.,4151.,21.),Z1=(1402.,1110.,18.),Z2=(1418.,1139.,16.))
def fnmb(n,folder):
 def fn(i):
  f=S/folder/f'{i}.npz'
  if f.is_file():return list(np.load(f).values())
  return conserva(i)
 return fn
def plano2(n,path,reso=525,modelo=None):
 x,z,L=zonas[n];sec=n[0];ids=piezas(sec)
 extra=list(set(con_base(x,z,L*.5+.32)+ids))
 cambiar(bajo)
 d=scene(x,z,L,reso,todo,extra)
 cambios()
 b=scene(x,z,L,reso,fnmb(sec,path)if modelo is None else modelo,extra)
 x,z,L=zonas[n]
 wet=d['w']>d['h']+.008
 out=edt(~wet)*d['step']
 a=np.stack([d['h'],d['w'],d['j'],b['u'],b['h'],b['j'],b['w']])
 y=np.floor(np.min(d['h']))-1.
 a=np.maximum(-2,np.rint((a-y)*1000.)).astype('<i2')
 guard=defend(x,z,L*.5+1.)
 sh.prepare(guard)
 mask=sh.intersects_xy(guard,d['x'],d['z']).astype('u1')
 p0={l:[(q-x)/L+.5,(z-r)/L+.5]for l,(q,r)in lista.items()if max(abs(q-x),abs(r-z))<L*.48}
 def comp(b):return base64.b64encode(zlib.compress(b,3)).decode()
 return dict(n=reso,x=x,z=z,k=n,side=L,y=y,sites=p0,buf=comp(a.tobytes()),mask=comp(mask.tobytes()))
def graba(folder,group,modelo=None):
 dest=S/folder
 dest.mkdir(exist_ok=True,parents=True)
 for n in group:
  g=json.dumps(plano2(n,folder,525,modelo),separators=(',',':'))
  (dest/(n+'.json')).write_text(g,'utf8')
  print(n,len(g),flush=True)
if __name__=='__main__':graba(sys.argv[1],sys.argv[2:])
