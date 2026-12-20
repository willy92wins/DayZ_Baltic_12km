from visor_fluido import *
def barandillas(vistas):
 # Dos apoyos leídos de la cara de madera del Roadway binarizado. En tierra sigue rigiendo Safe sin cambios.
 # P:/scripts/3_game/global/game.c:1176-78,1196-98, 3_game/constants.c:40-50, 1_core/proto/enmath.c:225.
 texto='''    float AlturaPuente(vector testPos)
    {
'''
 for pos in vistas:
  x,h,z=pos
  texto+=f'        if (Math.AbsFloat(testPos[0] - {x:.7f}) < 0.075 && Math.AbsFloat(testPos[2] - {z:.7f}) < 0.075) return {h:.7f};\n'
 texto+='''        return -1.0;
    }

    bool EnTablero(vector testPos)
    {
        float wantedY = AlturaPuente(testPos);
        if (wantedY < 0 || Math.AbsFloat(testPos[1] - wantedY) > 0.32) return false;
        float panelY = GetGame().SurfaceRoadY3D(testPos[0], wantedY + 0.30, testPos[2], RoadSurfaceDetection.UNDER);
        if (Math.AbsFloat(panelY - wantedY) > 0.035) return false;
        if (GetGame().SurfaceIsSea(testPos[0], testPos[2])) return false;
        return GetGame().GetWaterDepth(Vector(testPos[0], panelY + 0.015, testPos[2])) <= 0;
    }

'''
 f='    bool Safe(vector pos)'
 g='        if (g < 1.10 || Math.AbsFloat(pos[1] - g) > 0.02) return false;'
 h='        return !pond && !sea && depth <= 0 && Math.AbsFloat(road - g) <= 0.04 && Math.AbsFloat(pos[1] - g) <= 0.40;'
 a='            arrival[1] = GetGame().SurfaceRoadY(anchor[0], anchor[2]) + 0.20;'
 return [(f,texto+f),(g,'        if (AlturaPuente(pos) > 0) return EnTablero(pos);\n'+g),
    (h,'        if (AlturaPuente(pos) > 0) return EnTablero(pos);\n'+h),
    (a,a+'\n            if (EnTablero(anchor)) arrival[1] = anchor[1] + 0.08;')]
def preparar(fase,cam):
 ids=['V'+str(k).zfill(2)for k in cam];assert len(set(ids))==len(cam)
 carpeta=read(D/(fase+'1')/'acabado.json')['cauces']
 destino='sobre_tablas.json'if carpeta=='cauces4'else 'sobre_tablas-'+carpeta+'.json'
 nuevo=read(E/destino);meta=read(D/(fase+'1')/(pack+'.json'))
 for vista,evi in zip(nuevo['ruta'],nuevo['datos']):
  assert evi['id']==vista['id'] and evi['altura']-evi['agua']>1.5 and evi['margen_lateral']>.49
  assert any(evi['sha']in a['recursos'].values()for a in meta['pbo'].values())
 for suf,k0 in [('','ruta'),('-sitios','sitios')]:
  rows={}
  for k in ('B','D','E','G'):
   for c in read(D/('ruta'+k+'1'+suf+'.json')):rows[c['id']]=c
  for c in nuevo[k0]:rows[c['id']]=c
  save(D/('ruta'+fase+'1'+suf+'.json'),[rows[i]for i in ids])
 ps=[v['feet']for v in nuevo['ruta']if v['id']in ids]
 assert ids[0]not in ('V26','V27')
 construir(fase+'1','visita'+fase,'ruta'+fase+'1.json',barandillas(ps)if ps else ())
if __name__=='__main__':preparar(sys.argv[1],list(map(int,sys.argv[2:])))
