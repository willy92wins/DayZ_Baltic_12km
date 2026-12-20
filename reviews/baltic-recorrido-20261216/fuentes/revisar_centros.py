from relectura_x import *
f=D/'finos1'
for k,r in read(f/'fuentes.json').items():
 i=int(k);m=load(i,(f/'native/output'/Path(r['name']).name).read_bytes())
 a=pose(i);a[3]=origen(i)
 v=materialize(m,a,model(i));old=original(i)
 print(k,xyz(m.model_info.bounding_center),np.round((v['vista'].mean((0,1))-old['vista'].mean((0,1))),6),[len(t) for t in v.values()])
