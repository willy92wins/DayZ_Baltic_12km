from vanos import *
def preparar(box,extras):
 r=D/box;r.mkdir(exist_ok=True)
 cat=catalogo(extras)
 pasoT()
 save(r/'ancho.json',verificar(cat))
 print('Piezas',len(cat),Counter(x['serie']for x in cat.values()))
 save(r/'grupo.json',cat)
 if not (r/'terreno.json').exists():wrp(r,cat)
 sitios=['SABA','T101','T102','T104','T105','T106','T106B','LY1','LY2','LY3','TOS1','TOS2','ZGIRO','ZLADO','ZCURVA','GIRO25','LECHO25','KUREYA','OR113','LEMO','LEMO2','SABAE','ORE1','ORE4','SISTA']+['TPUENTE','SUYDA','VRUDA']
 if not (r/'mascaras.json').exists():vegetacion(r,cat,sitios,realizar=pasoT)
 old=read(r/'terreno.json')
 assert sorted([[int(x),int(z),*row]for (x,z),row in patches.items()])==sorted(old['alturas'])
 assert sorted([r['name']for r in cat.values()if 'path'in r])==old['catalogo']
 pack(box)
if __name__=='__main__':preparar(sys.argv[1],['tren1','canal1','borde1','ore1','baseA2',*sys.argv[2:]])
