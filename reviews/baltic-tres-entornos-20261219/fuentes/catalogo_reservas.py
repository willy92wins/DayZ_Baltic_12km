"""Índice portátil de las piezas que se consolidaron sin conservar compilaciones viejas."""
from saldo_espacio import abrir,e,digest
from pathlib import Path
import collections, csv, io, json, zipfile, re, sys, hashlib
root=Path(abrir('archivo_fuentes_C')['archivo']).parent
def catalogo(final):
 assert __debug__ and root==Path('E:/DayZ-Baltic-Archive/fuentes-20261219')
 tabla={}
 def alta(lote,original,ruta,archivo,entrada,n,h):
  assert re.fullmatch('[a-f0-9]{64}',h) and entrada and not Path(entrada).is_absolute()and '..'not in Path(entrada).parts
  fila=[lote,Path(ruta).name,ruta,original,archivo.as_posix(),entrada,int(n),h]
  k=(archivo,entrada)
  if k in tabla:
   assert tabla[k][6:8]==[int(n),h]
   tabla[k][8]+=1
  else:tabla[k]=fila+[1]
 def indices(z):
  fr=[x for x in z.namelist()if x.lower()=='origen.json']
  assert len(fr)==1 and len(set(z.namelist()))==len(z.namelist())
  return json.loads(z.read(fr[0]).decode('utf-8-sig')),set(z.namelist())-set(fr)
 def comprobar(z,entries):
  file=Path(z.filename)
  assert entries=={key for p,key in tabla if p==file}
  for name in entries:
   assert z.getinfo(name).file_size==tabla[file,name][6]
 c=abrir('archivo_fuentes_C')
 dest=Path(c['archivo'])
 with zipfile.ZipFile(dest)as z:
  m,nn=indices(z)
  assert m['mod']==abrir('compilacion')['mapa'] and len(m['archivos'])==41 and len(nn)==682
  for rec in m['entradas']:
   if rec['destino'].startswith('guardado/'):
    alta(rec['edificio'],rec['origen'],rec['ruta'],dest,rec['destino'],rec['bytes'],rec['sha256'])
   else:assert rec['destino'].startswith('actual/')
  comprobar(z,nn)
 a=abrir('reserva_archivo_E')
 dest=e/a['reserva']
 assert digest(dest)==a['sha']
 with zipfile.ZipFile(dest)as z:
  m,nn=indices(z)
  assert m==a['unicos']and len(nn)==72
  for h,ent in m.items():
   for sector,paquete,ruta in ent['referencias']:
    alta('Entregas',sector+'/'+paquete,ruta,dest,h+Path(ent['origen'][-1]).suffix.lower(),ent['bytes'],h)
  comprobar(z,nn)
 reserva=abrir('retirada_E_ediciones')['reserva']
 dest=e/reserva['archivo']
 assert digest(dest)==reserva['sha256']
 with zipfile.ZipFile(dest)as z:
  m,nn=indices(z)
  assert len(m['unicos'])==len(nn)==107
  for h,rec in m['unicos'].items():
   alta('Taller',rec['origen'],rec['entrada'],dest,rec['destino'],rec['bytes'],h)
  comprobar(z,nn)
 if final:
  rel=abrir('retirada_relieve_E')
  r=rel['reserva']
  dest=Path(r['archivo'])
  assert digest(dest)==r['sha256']and dest.name=='Relieve.zip'
  with zipfile.ZipFile(dest)as z:
   for row in rel['ficheros']:
    alta('Relieve',row['ruta'],row['destino'],dest,row['destino'],row['bytes'],row['sha256'])
   comprobar(z,set(z.namelist()))
  acta=abrir('acta_reserva_compacta')
  dest=Path(acta['ruta'])
  path=dest.with_name('Terreno-anterior.json')
  assert acta['verificado']and not acta['distinto'] and digest(path)==acta['indice']
  m=json.loads(path.read_text('utf-8'))
  assert len(m)==acta['ficheros']==98
  for p,rec in m.items():alta('Terreno','E:/'+p,p,dest,p,rec['bytes'],rec['sha256'])
 def seguro(t):
  s=str(t)
  return "'"+s if s.lstrip().startswith(('=','+','-','@'))else s
 buf=io.StringIO(newline='')
 w=csv.writer(buf,delimiter=';')
 w.writerow(['Grupo','Nombre de origen','Ruta de origen','Procedencia','Archivo de reserva','Ruta en la reserva','Bytes','SHA-256','Referencias en el índice'])
 for row in sorted(tabla.values()):w.writerow([seguro(x)for x in row])
 datos=buf.getvalue().encode('utf-8-sig')
 assert len(list(csv.reader(io.StringIO(buf.getvalue()),delimiter=';')))==len(tabla)+1
 if final:
  file=root/'Buscar.csv'
  if not file.exists():
   with file.open('xb')as f:f.write(datos)
  assert hashlib.sha256(datos).hexdigest()==digest(file)
 print(len(tabla),len(datos),collections.Counter(x[0]for x in tabla.values()),hashlib.sha256(datos).hexdigest())
if __name__=='__main__':catalogo('--publicar'in sys.argv)
