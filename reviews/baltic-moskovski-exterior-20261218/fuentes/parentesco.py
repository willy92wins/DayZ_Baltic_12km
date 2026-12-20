"""Sustitución de recursos de la estación 1b3d9e12. No se genera ni se edita el WRP."""
from paquete import *
from estado_reloj import prueba
from modelo import construir
def inicio(root,nat,art):
 antiguo=T/'bancoSala03'
 reg=read(antiguo/'registro.json')
 meta=read(nat/'odol.json')
 paso=read(nat/'paso.json')
 assert paso['odol']==meta['odol']!=reg['sha']
 assert reg['sha']==inside['pbo'][PBO]['recursos'][LOC+'/'+Path(MODEL).name]
 assert (INS/'Baltic-Moskovski.json').read_bytes()==(PASE/'Baltic-Moskovski.json').read_bytes()
 for nombre in ('wrp','sector','entrada','recibo'):
  p=antiguo/(nombre+'.json')
  assert sha(p)==sha(T/'sector02'/p.name)
  put(root/p.name,p.read_bytes())
 save(root/'registro.json',dict(reg,sha=meta['odol']))
 real=read(art/'nivel1.json')
 assert read(art/'inspection.json')['saved_file_sha256']==sha(art/'Moskovski.blend')
 assert read(art/'inspection.json')['evaluated_triangles']==real['info']['tris']==paso['niveles'][0]['triangulos']
 antes=read(T/'acabado04/nivel1.json')
 capas={}
 for name in ['contacto','sombras','suelo']:
  assert real[name]==antes[name],name
  capas[name]=dict(cantidad=len(real[name]),sha256=code(enc(real[name])))
 for name in ['Torre · esfera E','Torre · esfera N','Torre · esfera O','Torre · esfera S','Minutero sur · caído sobre la marquesina']:
  a=[q for q in real['caras']if q[0]==name]
  b=[q for q in antes['caras']if q[0]==name]
  assert a==b and a,name
  capas[name]=dict(cantidad=len(a),sha256=code(enc(a)))
 save(root/'capas.json',dict(antes=reg['sha'],nuevo=meta['odol'],coinciden=capas))
 print('Mismo registro salvo ODOL, superficies, contactos, sombras y torre comprobados',flush=True)
def huellas(p,meta):
 # Contraste directo de dos versiones distribuidas. El hash de todo el PBO
 # también obliga a que las tablas verificadas sean las de los respectivos ZIP.
 assert p.stat().st_size==meta['bytes']and sha(p)==meta['mapa']
 with zipfile.ZipFile(p)as z:
  assert z.namelist()==[RUTA+n for n in meta['archivos']]
  with z.open(RUTA+PBO)as f:
   h,t,attr=pbo_table(f,z.getinfo(RUTA+PBO).file_size)
   if f.tell()!=len(h):f.seek(len(h))
   final=hashlib.sha256(h)
   resumen={}
   for k,v in t.items():
    assert f.tell()==v.offset
    uno=hashlib.sha256()
    for b in bloques(f,v.size):
     uno.update(b);final.update(b)
    resumen[k]=uno.hexdigest()
   final.update(f.read())
   assert final.hexdigest()==meta['archivos'][PBO]
 return resumen
def comprobar(root,nat):
 m=read(root/'Baltic-Moskovski.json')
 assert m['actualiza']==inside['mapa']
 assert m['mundo']==PRIMERA['mundo']and m['malla']==PRIMERA['malla']
 iguales={p:q for p,q in m['archivos'].items()if p!=PBO and PRIMERA['archivos'][p]==q}
 assert len(iguales)==2
 init=huellas(INS/inside['fichero'],inside)
 print('origen',len(init),flush=True)
 fin=huellas(root/m['fichero'],m)
 nuevos=sorted(fin.keys()-init.keys())
 cambios=sorted(k for k in init if fin.get(k)!=init[k])
 assert init.keys()<=fin.keys()
 assert nuevos==sorted(LOC+'/'+k+ext for k in ('alero','pabellon','muelle','viajero')for ext in ['.rvmat','_co.paa','_nohq.paa','_smdi.paa']),nuevos
 esperados={LOC+'/'+Path(MODEL).name}|{f'{LOC}/{k}_{t}.paa'for k in ('revoco',)for t in ('co','nohq','smdi')}|{'rail/'+n+'.p3d' for n in VIAS}
 assert set(cambios)==esperados,cambios
 assert fin[NM]==BASE['malla'] and fin[WRP]==PRIMERA['mundo']
 assert fin['config.bin']==PRIMERA['pbo'][PBO]['recursos']['config.bin']
 prueba(T/'nativoSala03',nat,root)
 save(root/'cambios.json',dict(anterior=inside['mapa'],entrega=m['mapa'],iguales=iguales,sin_cambio_en_principal=len(init)-len(cambios),actualizados=cambios,nuevos=nuevos,eliminados=[],comunes={k:fin[k]for k in [WRP,NM,'config.bin']},capas=read(root/'capas.json'),simulacion=read(root/'reloj.json')['caras_y_materiales_iguales']))
 print('cambios',cambios,nuevos,len(fin),flush=True)
 return fin
if __name__=='__main__':
 op=sys.argv[1]
 a=[T/n for n in sys.argv[2:]]
 {'inicio':inicio,'directo':comprobar}[op](*a)
