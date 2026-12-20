from vertido import *
import viaje
def closeout(root,kit,trip):
 if not (root/'comparacion.json').exists():
  new,receipt=water(root,overrides={k:inspect_sheet for k in cases})
  with (root/src[0].name).open('xb') as f:f.write(new)
  save(root/'comparacion.json',receipt)
 if not (root/'Baltic-Ribera.json').is_file():join(root,P/'canal01',P/'pilares01')
 viaje.build(root.name,kit,trip)
if __name__=='__main__':closeout(P/sys.argv[1],*sys.argv[2:])
