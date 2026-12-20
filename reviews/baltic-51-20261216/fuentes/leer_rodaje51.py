from balance51 import *
def show(path):
 d=read(path)
 for t in (d['referencia'],*d['casos']):
  print('caso',t['caso'],t['continuo'],t['fin'])
  for r in t['pasos']:
   print(' ',r['s'],r['kmh'],r['u'],r['vertical_mm'],r['acel_y'],r['pico_y_m'],r['giro_lateral_deg_s'],r['giro_cabeceo_deg_s'],'geometría p95',r['dispersion_geometria_mm'][1])
   print('   entrada, centro y salida',[(z['vertical_mm'],z['acel_y'],z['giro_lateral_deg_s'])for z in r['partes']])
  if t is d['referencia']:continue
  t0=t['traza']
  for name in ['accel','roll','pitch','height']:
   v=np.array([c[name]for c in t0])
   s=np.array([c['s']for c in t0])
   if name=='height':v=v-np.median(v)
   if name!='height' and np.ptp(v)<1:continue
   j=np.argmax(abs(v))
   print('   ',name,np.percentile(abs(v),[50,95,100]).round(3),round(s[j],2),round(t0[j]['speed'],2))
if __name__=='__main__':show(Path(sys.argv[1]))
