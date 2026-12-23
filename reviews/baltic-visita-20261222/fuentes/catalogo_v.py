from base_v import *
import fusion_o as o, formas20 as fm
def obtener():
 rst={};fmt={}
 for p in (DZ/'dz/structures/furniture').rglob('*.p3d'):
  n=p.relative_to(DZ).as_posix().lower()
  try:
   f=fm.Forma(n)
   rst[p.stem]=f.log()
  except Exception as e:fmt[p.stem]=repr(e)[:90]
 print(len(rst),len(fmt),list(fmt.items())[:5])
 save(RES/'mobiliario.json',rst)
 for k,f in rst.items():
  if re.search('armar|library|locker_closed_v1|radio|table|chair|sink|study|monitor|case_d|bed|school|chalk|board|bench|desk|patient|cashier|book|vise|metalcase',k):
   box=f['cajas']['V']
   print(k, ' '.join(f'{v:.2f}' for v in (box[1]-box[0])),''.join(f['cajas'].keys()))
if __name__=='__main__':obtener()
