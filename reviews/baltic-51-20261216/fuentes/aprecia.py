from alisar import *
def evaluar2(k,d,t):
 x,z,r,s,b,i=tramos[k];st=d['step'];n=len(d['x'])
 add=raster(t,x,z,st,n) if t is not None else -99.
 ret=[]
 for h,w in [('h','w'),('j','u')]:
  wet=d[w]>np.maximum(d[h],add)+.008
  p,turns=peaks(d,wet,[x,z],r,1.15)
  p2,a=peaks(d,wet,[x,z],r,2.7)
  sz=sizes(wet,st)
  ret.append([round(float(turns.max(initial=0))),int((turns>27).sum()),round(float(a.max(initial=0))),int((a>45).sum()),len(sz),sum(sz),p[:2]])
 return ret
if __name__=='__main__':
 for k in tramos:
  d=region(k)
  tables=[evaluar2(k,d,None)]+[evaluar2(k,d,np.load(D/s/(k+'.npy')))for s in sys.argv[1:]]
  print(k,' '.join(' '.join(map(str,v[:4]))+'   'if len1[4]==tables[0][1][4]else'--   ' for v,len1 in tables))
