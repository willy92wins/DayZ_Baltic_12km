from tallar import *
from scipy.spatial import cKDTree
def recover(chosen=list(links)):
 d=Visual('contacto');plan=Plan(d,chosen)
 a=plan.patched();b=plan.patched(True)
 return plan,a,b
def approx(g,db,ids):
 k=site(ids[0]);x,z,r=locations[k];r+=8
 m,w,b=scene(db,g,x,z,r,601)
 p=draw(m,w,b,2*r/600)
 lab,cnt=nd.label((w>.75)&(w>np.maximum(m,b)+.001),np.ones((3,3)))
 sizes=np.bincount(lab.ravel())[1:]; big=sizes[sizes>16]
 return p,len(big)
def plot(g,db,sites=[1,2,27,5,17,20,43,44,53,82,101,103],title='d',size=360):
 for j,k in enumerate(sites):
  if j%12==0:sheet=Image.new('RGB',(size*4,(size+20)*3),'#193934')
  g1=approx(g,db,[k]);a,b=(j%4)*size,(j%12//4)*(size+20)
  sheet.paste(g1[0].resize((size,size),Image.Resampling.LANCZOS),(a,b+20))
  ImageDraw.Draw(sheet).text((a+4,b),str(k)+'   '+str(g1[1]),font=imgfont(14,True),fill='white')
  if j==len(sites)-1 or j%12==11:sheet.save(U/f'{title}{j//12}.png')
def info(g,plan,db):
 for i in list(links)+[27]:
  if i not in plan.parts and i!=27:continue
  x,z,r=locations[site(i)];r+=10
  c=db.local('laminas',x,z,r);b=db.local('lechos',x,z,r)
  p,_,_=profile(i,locpath(i));h=heights(c,p);y=suelo(g,*p.T);gr=heights(b,p)
  dif=h-np.maximum(y,gr)
  missing=np.where(dif<.001)[0]
  if len(missing):
   sel=[grp[np.argmin(dif[grp])]for grp in np.split(missing,np.flatnonzero(np.diff(missing)>1)+1)]
   print(i,'sin paso por eje',len(missing),'/',len(p),np.column_stack([p[sel],dif[sel],h[sel],y[sel],gr[sel]])[:6].round(2).tolist())
  else:print(i,'eje libre',float(dif.min()).__round__(3))
 print('nodos',int((g!=g0).sum()),'altas',int(((pisos(g)>4.20125)&(pisos(g0)<=4.20125)).sum()))
if __name__=='__main__':
 g=np.load(U/sys.argv[1])
 plan,db,v=recover()
 info(g,plan,db)
 plot(g,db);plot(g,v,title='v')
