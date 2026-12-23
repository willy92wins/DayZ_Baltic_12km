"""Ajustar únicamente la Y de los bidones con suelo de chapa bajo el terreno."""
from base_v import *
import fusion_o as o,formas20 as fm
def fondo(f):
 a=f.v['V'][f.f['V']]
 v=a[:,:,[0,2]]
 sig=v[:,:,0]*np.roll(v[:,:,1],-1,axis=1)-v[:,:,1]*np.roll(v[:,:,0],-1,axis=1)
 ix=((sig.min(1)>=-1e-8)|(sig.max(1)<=1e-8))&(abs(sig.sum(1))>1.e-7)
 c=np.unique(a[ix,:,1].round(6))
 assert len(c)==2 and c[0]==0 and .004<c[1]<.005,c
 return float(c[1])
def haz(f,espesor):
 # Radios concéntricos a lo largo del fondo, más cada vértice del anillo de apoyo.
 t=np.arange(128)*math.pi/64
 a=(np.linspace(0,.242,33)[:,None,None]*np.column_stack([np.cos(t),np.sin(t)])).reshape(-1,2)
 p=np.c_[a[:,0],np.zeros(len(a)),a[:,1]]
 return np.vstack((p,f.v['V'][f.v['V'][:,1]<.00001]))
def dist(f,pts,mat,h):
 a=(pts-f.c)@mat[:9].reshape(3,3)+mat[9:]
 return a[:,1]-o.cot(a[:,::2],h)
def soporte(fila,w):
 # La única cota más alta pertenece a la tarima del astillero.
 x,y,z=fila['matrix'][9:]
 n='dayz_baltic_12km_dev/tb/narva_trial/hitos20/blc_ladoga_boatyard.p3d'
 p=T/'base'/o.PBO;p.parent.mkdir(exist_ok=True)
 if not p.exists():
  with zipfile.ZipFile(B/'Baltic-Once.zip')as archive:
   pp=next(q for q in archive.namelist()if q.endswith('/'+o.PBO))
   with archive.open(pp)as s,p.open('xb')as g:shutil.copyfileobj(s,g,4<<20)
 assert sha(p)==M['archivos'][o.PBO]
 _,tab,h=o.q.table(p)
 with p.open('rb') as g:
  raw=o.q.get(g,tab[n[len(o.WORLD)+1:]])
 assert code(raw)==read(B/'contenido.json')[n]
 f=fm.Forma(n,raw=raw)
 for r in w.obj[w.obj['model']==w.n.index(n)]:
  if np.linalg.norm(r['matrix'][9:]-np.array([x,y,z]))>12:continue
  t=f.mundo(r['matrix'],'V')[f.f['V']];normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
  u=t[:,:,[0,2]]-[x,z];d=u[:,:,0]*np.roll(u[:,:,1],-1,axis=1)-u[:,:,1]*np.roll(u[:,:,0],-1,axis=1)
  valid=((d.max(1)<=0)|(d.min(1)>=0))&(abs(normal[:,1])>1e-8)
  levels=t[valid,0,1]+np.sum(normal[valid][:,[0,2]]*u[valid,0],1)/normal[valid,1]
  assert len(levels) and min(abs(levels-y))<.006,(y,levels)
  return dict(apoyo=n,id=int(r['ids']),delta=float(y-levels[np.argmin(abs(levels-y))]))
 raise ValueError('Sin apoyo bajo el bidón')
def reparar():
 w=mundo();n='dz/structures/industrial/misc/misc_barrelempty.p3d'
 assert not any(c[1]==n for c in w.atributos)
 f=fm.Forma(n);esp=fondo(f);points=haz(f,esp)
 assert f.sha=='4d2aaf44d44a0d9ceea814eac0703768bff2d02ebc95f78ae65e34f7516f0ad1'
 a=w.obj;sel=np.flatnonzero(a['model']==w.n.index(n));assert len(sel)==59
 dest=T/'mapa'/o.WRP;dest.parent.mkdir(exist_ok=True)
 assert dest.resolve()==dest and dest.is_relative_to(T) and (not dest.exists() or dest.stat().st_nlink==1)
 changes=[];raw=bytearray(w.buf)
 for i in sel:
  row=a[i];m=row['matrix'].copy();q=dist(f,points,m,w.h)
  info=dict(id=row['ids'],indice=i,antes=m.copy(),suelo=[q.min(),q.max()],interior_min_antes=q.min()+esp*m[4])
  if q.min()>.10:
   info.update(soporte(row,w))
  else:
   assert -.035<q.min()<-.008 and q.max()-q.min()<.0055,(row,q.min(),q.max())
   # Dejar penetrar el reborde entre 0,7 y 1,3 mm. El fondo emerge por encima de la tierra.
   m[10]=float(m[10])-q.min()-.0011
   off=w.s['offset']+int(i)*a.itemsize+a.dtype.fields['matrix'][1]+40
   assert struct.unpack_from('<f',raw,off)[0]==float(a['matrix'][i,10])
   struct.pack_into('<f',raw,off,m[10])
   g=dist(f,points,m,w.h)
   info.update(despues=m,interior_min=g.min()+esp*m[4],asiento=[g.min(),g.max()])
   assert info['interior_min']>.0028 and -.0015<g.min()<0 and g.max()<.0046
  changes.append(info)
 assert len([r for r in changes if 'despues' in r])==58
 dest.write_bytes(raw)
 other=o.ens.Mundo(dest)
 assert other.n==w.n and other.atributos==w.atributos and other.secciones==w.secciones and other.carretera==w.carretera
 idx=np.flatnonzero(other.obj!=a)
 assert len(idx)==58
 for i in idx:
  z=other.obj[i].copy();z['matrix'][10]=a['matrix'][i,10];assert z==a[i]
 save(E/'bidones.json',dict(entrada=M['mundo'],salida=sha(dest),espesor=esp,modelo=n,puntos=len(points),medidas=changes))
 print('Releídos',len(changes),'recolocados',len(idx),'astillero',[d.get('delta') for d in changes if 'apoyo'in d],sha(dest))
if __name__=='__main__':reparar()
