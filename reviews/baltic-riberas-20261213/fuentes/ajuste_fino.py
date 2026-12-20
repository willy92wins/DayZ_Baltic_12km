from cartografia import *
def afinar(grid,t):
 # Z at the upper bank of the existing gravel. Reopening its outer edges permits
 # a longer transition under the new surface without moving its toe.
 a=grid.copy()
 edits=[[],[(11310,6642,1.173),(11316,6642,1.642),(11316,6636,1.329),(7500,6642,9.25),(7506,6642,8.85),(7506,6648,7.03)],[(11310,6642,1.21),(11316,6642,1.57),(11316,6636,1.285),(11310,6636,1.135),(7500,6642,9.16),(7506,6642,8.70),(7506,6648,7.155)],[(11310,6642,1.22),(11316,6642,1.48),(11316,6636,1.262),(11310,6636,1.18),(7500,6642,9.20),(7506,6642,8.7),(7506,6648,7.14)]]
 for x,z,h in edits[t]:
  i=where(x,z)
  assert h<=g0[i] and not any(fixed[k][i]for k in ('firme','tren','apoyos','reserva','humedal','ambiental','navegable'))
  a[i]=h
 return a
if __name__=='__main__':
 c,v=compiled()
 img=Image.new('RGB',(1260,630),'white')
 for i in range(4):
  grid=afinar(g,i)
  for n,s in enumerate([(11311,6638,25),(7504,6643,25)]):
   img.paste(vista_web(v,grid,s,441).resize((315,315),Image.Resampling.LANCZOS),(i*315,n*315))
 img.save(U/'forma.png')
