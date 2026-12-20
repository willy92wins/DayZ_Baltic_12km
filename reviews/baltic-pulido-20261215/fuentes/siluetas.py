from visor import *
def shape(loc):
 x,y,z=loc['target'];n=301;r=22.5;dx=2*r/(n-1)
 xx,zz=np.meshgrid(x+np.linspace(-r,r,n),z-np.linspace(-r,r,n))
 y0=suelo(grid,xx,zz)
 w=raster(localT('vista',x,z,r),x,z,dx,n)
 b=raster(localT('gravaV',x,z,r),x,z,dx,n)
 y1=np.maximum(y0,b)
 m=w-y1
 ix=(m>.002)*1+(m>.131)+(m>.34)+(m>.66)
 a=loc['feet'];alpha=(a[0]-x)/dx+150;beta=150-(a[2]-z)/dx
 return dict(id=loc['id'],alpha=alpha,beta=beta,pixels=''.join(map(str,ix.ravel().tolist())))
if __name__=='__main__':save(P/'siluetas.json',[shape(loc)for loc in read(P/'ruta44.json')[:-8]])

