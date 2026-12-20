from ribazos import *
a=D/'orilla1'
r={int(i):row for i,row in read(a/'fuentes.json').items()};i=16832289
b=D/'centro1';preparo(b);rasante()
new=cultivo(b,i)
finish(b,{i:new})
del r[i]
finish(a,r)
