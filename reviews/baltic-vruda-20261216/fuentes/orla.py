from mezcla import *
coords=[[5346.11,6036.43],[5346.11,6036.39],[5346.49,6039.27],[5343.86,6042.66],[5348.28,6049.47],[5347.85,6049.98],[5348.72,6052.56],[5349.16,6050.6],[5349.66,6049.82]]
def sample(letter):
 root=D/letter
 xx,zz,g,w,top,use,wet,d,t,st,name,h,m=state('VR1',N)
 mx=textura((root/'project'/mask).read_bytes())[:,:,:3]
 Y,X=tilepos('VR1')[::-1]
 resp=[]
 for x,z in coords:
  a,b=np.unravel_index(np.argmin((xx-x)**2+(zz-z)**2),g.shape)
  p=(a,b)
  def rr(u):return round(float(u),3)
  info=dict(x=x,z=z,agua=w[p],grava=rr(g[p]),terreno=rr(alturas(xx,zz)[p]),sup=bool(use[p]),delta=rr(g[p]-alturas(xx,zz)[p]),orilla=rr(d[p]),borde=rr(t[p]),canales=[rr(v)for v in mx[Y+a,X+b]/255],suelo=[rr(v)for v in m[:,a,b]])
  print(x,z,info['delta'],info['orilla'],info['borde'],info['canales'],info['suelo']);resp.append(info)
 save(root/'muestras.json',resp)
if __name__=='__main__':sample(sys.argv[1])
