from zonaN import *
areaN.update({'VRUDA':(5126.3,5835.2,11.67,1.15,.347,19394396),'HORM':(5638.1,5415.,12.68,1.05,.334,16832289)})
def handle(k):
 x,z,r,s,b,i=areaN[k];tramos[k]=areaN[k]
 d=sitio(k,.079)
 print(k,'base',score(k,d,None))
 qs=[]
 for m in (5,7,9,2):
  p=confs[m]
  y=[medio,moderno,primero][p[0]].field(k,d,p[3],p[2],p[1])
  if k=='VRUDA':
   X,Z=d['x'],d['z'];dr=np.hypot(X-5127.,Z-5838.)
   y-=.88*fade((dr-8.8)/2.75)
   y-=.76*fade((5124.65-X)/1.82)
   y-=.62*fade((5831.36-Z)/1.74)
   wet=d['u']>d['j']+.008
   u=edt(wet)*d['step'];saf=fade((u-.17)/.57)
   cap=np.where(wet,d['u']-.018-.091*saf,20)
   y=np.minimum(y,cap+.64*(1-fade((u-.14)/.47)))
  if k=='HORM':
   X,Z=d['x'],d['z'];dr=np.hypot(X-5637.7,Z-5410.)
   y-=.88*fade((dr-7.9)/2.38)
  t=moderno.fabricar(k,d,y,p[4])
  q=score(k,d,t)
  print(m,len(t),q['p'],q['v'],q['r'],q['ok'],flush=True)
  qs.append((q['p'],m,t))
 _,m,t=min(qs)
 print('best',m)
if __name__=='__main__':
 aplicar();handle('VRUDA');handle('HORM')
