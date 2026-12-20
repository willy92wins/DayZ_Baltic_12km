from biomas import *
a=D/'orilla1'
r={int(i):row for i,row in read(a/'fuentes.json').items() if int(i)!=16832289}
finish(a,r)
rasante()
g=grupo();print('total',len(g))
out=D/'roll1';out.mkdir(exist_ok=True)
wrp(out,g)
