from comun import *
sys.path.insert(0,str(W/'tools/performance'))
import compare_static_worlds_ev112 as ev
def base_ch():
 src=ev.CH
 raw,props,entries=ev.read_pbo(src);key,=[k for k in entries if k.lower().endswith('.wrp')]
 b=entries[key];meta=dict(pbo=src.name,paquete=code(raw),wrp=code(b),bytes=len(b))
 del raw,entries
 ref=read(D/'testigo.json')
 anchor=dict(name=ref['shape'],xyz=[float(ref[k])for k in ('x','y','z')])
 filas,nombres,lector=ev.locate(b,rb'dz\\[^\x00]{1,200}\.p3d\x00',anchor)
 meta.update(lector=lector,referencia=sha(D/'testigo.json'))
 datos=ev.inventory(filas,nombres,15360)
 save(E/'chernarus.json',dict(fuente=meta,resumen=datos))
 print('CH',meta,datos['objects'],datos['groups'],flush=True)
 for k,q in datos['hotspots'].items():print(k,q['p50'],q['p95'],q['max'])
if __name__=='__main__':base_ch()
