from base import *
def ficha(d,n):
 p=f'dz/{d}/clutter/data/c_{n}_ca.paa'
 raw=data(p)
 a=textura(raw)
 w,h=a.shape[:2];q=a[:,:,3]>120;v=np.nonzero(q)
 regions=sum(q);rgb=a[:,:,:3][q]
 lines=list(np.round(np.array([t.mean()for t in np.array_split(q,16)])*100).astype(int))
 print(d[6:]or'p',n,w,h,rgb.mean(0).round().astype(int),str(int(q[:,0].sum()))+'+'+str(int(q[:,-1].sum())),','.join(map(str,lines)))
if __name__=='__main__':
 for d,gr in [('plants_bliss','grass grassdry grassdrylod2 anthoxanthum anthoxanthumcurved anthoxanthum_v2 elytrigia elytrigia_green concretegrass_bunch stubble'),('plants','anthoxanthum calamagrostis elytrigia elytrigia_green lolium concretegrass_bunch'),('plants_sakhal','browngrass browngrass_lump browngrass_tall')]:
  for n in gr.split():
   try:ficha(d,n)
   except AssertionError:print('otro',n)
 f,h,L,p=tables()[world]
 print([s for s in L if '003_028' in s][:6])
 v=[n for n in L if n.endswith('.rvmat')and 'layers' in n]
 print(v[:4])
 if v:print([q.decode() for q in re.findall(rb'[A-Za-z0-9_\\/\.]{5,}\.paa',data(world+'/'+v[0]))[:12]])
