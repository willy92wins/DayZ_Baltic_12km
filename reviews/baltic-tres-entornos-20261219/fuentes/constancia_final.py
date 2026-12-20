from pathlib import Path
import sys,hashlib,zipfile,io,json,os,csv
from collections import Counter
import acta_entornos as a
from zonas import VIAL,CFG,PRJ
def cerrar(integral=False):
 if not __debug__:raise RuntimeError('Usar Python sin -O')
 e=a.E
 r=a.read(a.R/a.ALB)
 d=Path(r['carpeta'])
 assert d==a.DEST and (d/'SHA256SUMS.txt').read_bytes()==(e/'SHA256SUMS.txt').read_bytes()
 for folder in (d,a.OUT,a.R):assert a.sha(folder/a.ALB)=='4e86ed98646c45d85475dc8ffca80171a0ba3d7d8750149ae80212f28ce6f4f2'
 q=a.read(e/'entrega.json')
 assert {f.name for f in d.iterdir()}==set(q)|{'SHA256SUMS.txt'}and len(q)==17
 assert {s[66:]:s[:64]for s in (e/'SHA256SUMS.txt').read_text('ascii').splitlines()}=={k:v['sha256']for k,v in q.items()}
 for n,v in q.items():
  p=d/n
  assert p.resolve().parent==d.resolve() and p.is_file()and p.stat().st_size==v['bytes']and not p.is_symlink()
  if integral or p.stat().st_size<32000000:assert a.huella(p)==v['sha256'],n
 for n,h in (('config.bin','config'),('config.cpp','plantillas')):assert a.sha(CFG/n)==r[h]
 assert (VIAL/'mundo04'/a.WRP).stat().st_size>100_000
 for obj in r['registros']:assert a.sha(PRJ/obj['path'])==obj['sha']
 assert a.sha(a.IN/a.MAN0)==a.PIN and (a.IN/a.OLD['archivo_edicion']).stat().st_size==a.OLD['edicion_bytes']
 assert (a.IN/a.OLD['fichero']).stat().st_size==a.OLD['bytes']
 padre={}
 if integral:
  for k,h in [('fichero','mapa'),('archivo_edicion','edicion')]:
   f=a.IN/a.OLD[k]
   assert f.is_file()and f.resolve().parent==a.IN.resolve()and not f.is_symlink()
   padre[f.name]=a.huella(f)
   assert padre[f.name]==a.OLD[h],f
  assert a.huella(a.OUT/'Baltic-Fotos.zip')==q['Baltic-Fotos.zip']['sha256']
 reg=a.read(a.OUT/'Registro.json')
 allfiles=a.read(a.OUT/'Archivos.json')
 assert len(allfiles)==len(reg['fotos'])==41 and len(reg['pares'])==22
 assert all(a.sha(a.OUT/n)==v for n,v in allfiles.items())
 assert all(a.sha(a.OUT/n)==v['sha256']for n,v in a.read(e/'enlaces.json')['archivos'].items())
 assert (a.OUT/'Baltic-Fotos.zip').stat().st_size==q['Baltic-Fotos.zip']['bytes']
 vals=list(csv.DictReader((a.OUT/'Edificios.csv').read_text('utf-8-sig').splitlines(),delimiter=';'))
 assert len(vals)==74 and len(set(t['Sector'] for t in vals))==16
 assert all(not x['propio_activo'] and x['liberado']and x['estado']=='none'for x in [a.read(e/v/'prueba.json')for v in ('visita13','visita14')])
 for row in r['visitas']+[r['visita_preliminar']]:assert a.sha(e/row['visita']/'prueba.json')==row['prueba']
 deps={}
 for x in [a.IN/a.OLD['fichero'],a.IN/a.OLD['archivo_edicion'],a.OUT/'Baltic-Fotos.zip',VIAL/'mundo04'/a.WRP,CFG/'config.cpp',CFG/'config.bin',*[PRJ/o['path']for o in r['registros']]]:deps[x.as_posix()]=x.stat().st_size
 return dict(mapa=r['mapa'],mundo=r['mundo'],carpeta=d.as_posix(),verificados_por_tamano=len(q),archivos_con_sha_revisada=[n for n,v in q.items()if integral or v['bytes']<32000000],padre_con_sha_revisada=padre,sha_iniciales=e.joinpath('entrega.json').as_posix(),dependencias=deps,galeria=len(reg['fotos']),pares=len(reg['pares']),lugares=len(vals),usos=dict(Counter(t['Tratamiento propuesto']for t in vals)),reserva_liberada=True)
if __name__=='__main__':
 r=cerrar('--constancia'in sys.argv)
 if '--constancia'in sys.argv:a.save(a.E/'posterior.json',r)
 print('Archivo, reserva y fuentes accesibles',r['mapa'][:8],r['galeria'],r['lugares'],r['usos'])
