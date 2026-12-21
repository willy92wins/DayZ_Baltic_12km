from area_n import *
DD=Path('E:/codex-tmp/baltic-poblamiento-1712/taller/datos')
ct=read(DD/'modelos.json')
print('catalogo',len(ct),len(ca.URB['propuestas']))
print('  '.join(k for k in ct if re.search('^(?!house|land_house|misc_wall|wall|fence|sign|flag|lamp).*(camp|shed|tower|tower|electric|pow|forest|barn|timber|plank|mill|wreck|truck|boat|dock|pier|container|fishing|hay|tent|wood|summer|work|green|glass|garden|observ|radio|hive|food|fuel|pump|trans|quarry|farm|mine|gran|silo|mill|well|stack|animal|polet|guard|deer|hun|water|log|stack|garage|ruin|post|pallet|box|coal|factory|watch|smal|modem|outpost|bunker|road|quay|block|crane|restaurant|shop|lighthouse|navigation|marker|castle|buoy|harbor|breakwater|generator|beacon|sandbag|camo|gravel|ruin|pylon|rail|depot|barracks|transform|industrial|stop|trail|bridge|boards|campfire|gas|pavement|tunnel|pipe|power|boulder|fire|rock)',k.lower())))
po=[d for d in ca.URB['propuestas']if d['id'].startswith('P')];print(len(po))
a=mundo();xz=a.obj['matrix'][:,9::2];ind=cKDTree(xz)
data=[]
for d in po:
 p=d['p'];rl=ind.query_ball_point(p,75)
 rows=[(N[a.obj[i]['model']],round(float(np.linalg.norm(xz[i]-p)),2),[float(x) for x in xz[i]])for i in rl if categoria(N[a.obj[i]['model']])=='fijo']
 rows.sort(key=lambda t:t[1])
 data.append(dict(id=d['id'],nombre=d['nombre'],p=p,previos=rows))
 print(d['id'],d.get('clase'),d.get('acceso'),len(rows),' '.join(n.split('/')[-1]+':'+str(round(h))for n,h,_ in rows[:4]))
save(T/'datos/interes.json',data)
