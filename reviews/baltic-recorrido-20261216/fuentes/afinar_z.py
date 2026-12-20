from ribera_z import *
T=np.load(D/'relieveY.npy')
cat={}
for i,x,z,r in [(ORE,8234,6700,43),(LAG,8040,7987,24)]:
 t=crear(i,T);cat[i]=dict(gravaV=t,grava=t)
 print(medir(x,z,r,[i],cat,T))
draw('finalCurva',cat,T,[(8219,6691,12,[ORE],'ORET'),(8040,7986,12,[LAG],'LAGE')])
