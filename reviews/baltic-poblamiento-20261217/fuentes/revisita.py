from miradas import *
import miradas as m
def nuevas():
 ant=read(TALLER/'obra01/recorrido.json')
 # Mismas posiciones y mirada para poder juzgar las correcciones. Desde la estación se gira al andén.
 anteriores=m.sitios_visita
 m.sitios_visita=[
  ('U','El apeadero desde el andén',2993.,8528.6,2971.2,8534.3,1.96),
  ('B','El claro de la casa de cultura',5702.2,8107.6,5721.5,8128.,1.47),
  ('P','Explanada del cargadero',3178.55,8795.,3154.8,8811.,2.08),
  ('M','Encuentro de plaza y andén',8768.,10096.,8779.,10122.6,1.58)]
 try:mas=[dict(q,id='V'+str(57+j))for j,q in enumerate(objetivos())]
 finally:m.sitios_visita=anteriores
 pts={int(q['id'][1:]):q for q in ant+mas}
 sel=[41,42,43,44,45,60,46,47,48,58,49,57,51,52,53,54,55,56,59]
 assert len(sel)==len(set(sel))
 return [pts[n]for n in sel]
if __name__=='__main__':save(TALLER/sys.argv[1]/'recorrido.json',nuevas())
