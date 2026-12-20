from recomprimir import *
from limpieza_superficie import cargar,comparar,revestir
def prueba_ab(a,b):
 assert len(a)==len(b)and len(a)>60
 def medir(p):
  tm=time.perf_counter();chk=0
  for _ in range(3):
   for raw,n in p:chk+=len(lzokay.decompress(raw,n))
  assert chk==sum(x[1]for x in a)*3
  return (time.perf_counter()-tm)*1000/3
 medir(a);medir(b)
 v=[(medir(a),medir(b))if j%2==0 else (medir(b),medir(a))[::-1]for j in range(16)]
 return dict(nivel=len(a),bytes=sum(t[1]for t in a),mediciones_ms=v,mediana_ms=np.median(v,axis=0),cuartiles_ms=np.percentile(v,[25,75],axis=0),lector='lzokay · lotes alternos · mediana de 16 rondas')
def empacar(src,dst):
 srcdata=read(src/'piezas.json')
 dst.mkdir(exist_ok=True)
 tabla={};antes=[];ahora=[];originales=Counter();finales=Counter();resumen=[]
 def coleccion(z):
  for k,q in srcdata.items():
   raw=z.read(k)
   assert code(raw)==q['resultado'] and len(raw)==q['bytes']
   yield k,raw
 a=time.monotonic()
 with zipfile.ZipFile(src/'piel.zip')as f,zipfile.ZipFile(dst/'piel.zip','x',compression=zipfile.ZIP_STORED)as g,fx.ThreadPoolExecutor(3)as pool:
  for j,(n,v,ant,nue)in enumerate(pool.map(recodificar,coleccion(f))):
   if j%23==0:antes.extend(ant);ahora.extend(nue)
   orig=srcdata[n];tot=sum(len(p[0])-len(q[0]) for p,q in zip(ant,nue))
   assert len(v)+tot==orig['bytes']
   u='LCA'if extraer(v)[0]==0xff05 else 'ortofoto'
   originales[u]+=orig['bytes'];finales[u]+=len(v)
   resumen.append(dict(paa=n,antes=orig['resultado'],despues=code(v),bytes=tot,niveles=len(ant)))
   tabla[n]=dict(orig,resultado=code(v),bytes=len(v))
   g.writestr(zipfile.ZipInfo(n,(2026,12,17,0,0,0)),v)
   if (j+1)%450==0:print(j+1,'texturas',sum(originales.values())-sum(finales.values()),'bytes',round(time.monotonic()-a,2),'s',flush=True)
 assert sum(originales.values())>sum(finales.values())
 calc=prueba_ab(antes,ahora)
 rep=dict(biblioteca=pin,entrada=sha(src/'piel.zip'),salida=sha(dst/'piel.zip'),antes=originales,despues=finales,
    ahorro=sum(originales.values())-sum(finales.values()),archivos=len(tabla),cambiados=sum(r['bytes']>0 for r in resumen),
    mips=sum(r['niveles']for r in resumen),criterio='Cada PAA recupera los bytes DXT de todos sus niveles. Se mantiene la codificación anterior si ocupa lo mismo o menos.',lectura=calc)
 print('Comparación',rep['ahorro'],rep['cambiados'],rep['mips'],calc['mediana_ms'],flush=True)
 save(dst/'compresion.json',rep);save(dst/'por_archivo.json',resumen)
 save(dst/'piezas.json',tabla)
 save(dst/'areas.json',read(src/'areas.json'))
 nuevos=read(src/'fuentes.json')
 nuevos['recompresion']=rep;nuevos['fuentes'].update({p.name:sha(p)for p in (Path(__file__),Path(__file__).with_name('recomprimir.py'))})
 save(dst/'fuentes.json',nuevos)
if __name__=='__main__':
 root=D/sys.argv[1];dest=D/sys.argv[2]
 cargar()
 if not(root/'piezas.json').exists():revestir(root)
 if not(dest/'piezas.json').exists():empacar(root,dest)
 comparar(dest)
