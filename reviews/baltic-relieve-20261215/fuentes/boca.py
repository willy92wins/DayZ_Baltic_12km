from biomas import *
def forma(cat):
 a={}
 for i in [zt,16817686,16830688]:
  r=cat[i];m=py.P3D(io.BytesIO(arch(r,True).read_bytes()));h=m.lods[0]
  p=origen(i) if 'path'not in r else pose(i)[3]
  def tag(f):
   if 'gravel'in f.texture:return 'L' if 'streambed' in f.material else 'B' if 'grava13' in f.material else 'A'if i==16817686 else 'G'
   if 'stone_tex' in f.texture:return 'r'
   if 'normalmap1' in f.texture or 'flowmap'in f.texture:return 'w'
   return 'h'
  for k in set(map(tag,h.faces)):
   if k=='h':continue
   g=totria(h,[f for f in h.faces if tag(f)==k])+p
   if k in a:g=np.vstack([g,a[k]])
   a[k]=g
 return a
def cuadro(cat):
 rasante();a=forma(cat)
 x,z=np.meshgrid(np.arange(1423,1436,.18),np.arange(1163,1149.97,-.42));q=np.stack((x.ravel(),z.ravel()),axis=1)
 s={k:lamina(v,q) for k,v in a.items()}
 s['.']=suelo1(q)
 w=s.pop('w')
 k=np.array(list(s.keys()))[np.argmax(np.stack(list(s.values())),axis=0)]
 y=np.maximum.reduce(list(s.values()));k[w>y]='~'
 for b,r in zip(z[:,0],k.reshape(z.shape)):print('%6.2f'%b,''.join(r))
 print('x',x[0,::5].round(1))
 for f in (1154,1155,1156,1157):
  row=(abs(z[:,0]-f)).argmin();print(round(z[row,0],2),end=' ')
  print(' '.join(t+'%.2f'%r for t,r in zip(k.reshape(z.shape)[row,26:67:3],y.reshape(z.shape)[row,26:67:3])))
if __name__=='__main__':cuadro(grupo())
