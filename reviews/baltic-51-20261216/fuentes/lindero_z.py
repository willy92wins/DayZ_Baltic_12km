from muestras import *
def paso():
 aplicar()
 out={}
 for name,x,z,side in [('isla',1421.,1147.,56),('Suyda',8435.,7556.,46),('Or',7814.0,6692.,86)]:
  a=scene(x,z,side,865,basenueva);b=scene(x,z,side,865,compiled,list(extra(x,z,side)))
  st=a['step']
  info={}
  for w,h in [('w','h'),('u','j')]:
   before=a[w]>a[h]+.008;new=b[w]>b[h]+.008
   b0,n0=ndi.label(before);b1,n1=ndi.label(new)
   rows=[]
   for j in range(1,n0+1):
    use=b0==j;area=use.sum()*st*st
    if area<.16:continue
    fr=np.bincount(b1[use])[1:]*st*st
    m=fr.max(initial=0.)
    loc=[]
    if m<area*.60 or (fr>.18).sum()>1:
     loc=[a['x'][use].min(),a['x'][use].max(),a['z'][use].min(),a['z'][use].max()]
    rows.append([round(float(area),2),round(float(m),2),int((fr>.18).sum()),list(map(float,loc))])
   print(name,w,rows[:6],flush=True);info[w]=rows
  out[name]=info
 save(D/'K2/surcos.json',out)
if __name__=='__main__':paso()
