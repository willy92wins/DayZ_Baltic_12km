from balance51 import *
def main():
 stats={}
 for let in ('K','M'):
  folder=D/('rodaje'+let);key=read(folder/'geo-drive.json')['pin'][:12];log=folder/('short-drive-'+key)/read(folder/('mini-'+key+'.json'))['mission']['log']
  out=[]
  for k in range(3):
   r=records(log,k);z=series(r)
   def score(times):
    a={}
    for key in ('accel','roll','pitch'):
     a[key]=[round(float(q),5) for q in (np.average(z[key][times]**2,weights=z['dt'][times])**.5,np.percentile(abs(z[key][times]),95),max(abs(z[key][times])))]
    return a
   inside=(z['s']>cx.min()-22.)&(z['s']<cx.max()+22.)
   rails=np.min(abs(z['s'][:,None]-cx[None,:]),axis=1)<=4.
   p=r['pos'];wp=r['wheel'].mean(1);ss,_=aslocal(wp)
   u=inside & (abs(z['s']-cx[1])<15.)
   b=np.flatnonzero(u);ii=b[np.argsort(z['height'][u])[[0,-1]]]
   dlt=ss-z['s']
   print(let,k,'todo',score(inside),'via',score(rails),'offset',np.round(np.percentile(dlt[u],[0,50,100]),3), dlt[ii],np.round(z['slope'][ii],3),np.round(z['height'][ii],3))
   out.append(dict(caso=k,entorno=score(inside),via=score(rails),desfase_eje_m=np.percentile(dlt[u],[0,50,100]).round(5).tolist()))
  stats[let]=out
 save(D/'M/aceleraciones.json',stats)
if __name__=='__main__':main()
