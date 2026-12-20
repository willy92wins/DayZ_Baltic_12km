from sOrilla import *
centro.update(TI=(11276.,6555.5,38.),TOD=(10105.,8477.,29.),TCD=(11296.,6588.,32.),SA=(5974.,4486.,18.),VCA=(5112.,5814.5,19.),VR=(5117.,5820.,24.))
zonas.update(centro)
focus={
 'TI':[(11269.,6546.,6.95,6.1),(11274.1,6553.6,4.0,6.6),(11279.,6562.1,8.9,5.73),(11286.38,6565.1,4.66,6.6)],
 'TCD':[(11288.65,6581.66,5.37,6.6),(11297.,6585.,9.67,6.32),(11296.,6596.1,6.54,5.31)],
 'TOD':[(10099.,8471.,6.63,6.46),(10104.,8471.,6.09,6.22),(10106.,8478.,4.46,6.)],
 'SA':[(5975.,4486.,4.97,4.87)],
 'VCA':[(5112.,5813.3,6.50,5.71)]}
def focos(k,x,z):
 v=np.zeros_like(x)
 for a,b,w,h in focus[k]:
  v=np.maximum(v,1.-fade((np.hypot((x-a)/w,(z-b)/h)-.703)/.48))
 return v
def base_m(n):
 a=parts0()
 items={'TI':['TIa','TIb'],'TCD':['TC'],'TOD':['TO'],'SA':['SABA'],'VCA':[]}[n]
 return np.vstack([infil(k)for k in items])if items else np.empty((0,3,3))
def informe_f(n):
 d=antes(n,.10)
 X,Z,W,G,J,U,T,wet,real,step,lv,sd,F=estado(d)
 mask=focos(n,X,Z)>.25
 print(n,'elev WT',np.percentile(lv[mask],[0,30,70,100]).round(2),'U',np.percentile(U[mask&real],[0,30,70,100]).round(2))
 print('g-t',np.percentile((G-T)[mask],[0,50,80,98,100]).round(2),'g-j',np.percentile((G-J)[mask],[0,50,95,100]).round(2))
 print('componentes',[(int(i),int(np.sum((d['owner'][0]==i)&mask&(G>T+.016)&~wet)*step**2))for i in np.unique(d['owner'][0][mask])])
 print('modificado',[(int(i),int(np.sum((d['owner'][1]==i)&mask&wet)*step**2))for i in np.unique(d['owner'][1][mask])])
if __name__=='__main__':
 cambios()
 for n in sys.argv[1:]or focus:informe_f(n)
