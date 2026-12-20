from regional import *
def control(root):
 info=read(root/'entrada_sector.json')
 wm=info['cambios']
 (s,ini,pr),ob=abrir(WRP.read_bytes())
 orden=vv.tile_order()
 iw=expandir(info['toca'],3)[orden]
 itile=np.repeat(iw,np.diff(np.r_[s['object_tiles'].ravel()[orden],ob.nbytes]).astype(int)//64)
 todo=[dict(path=nombres()[o['model']],sha=wm[nombres()[o['model']]],matrix=o['matrix'],id=int(o['ids']))for o in ob[itile]]
 path=render(alturas(),todo,root/'testigo',root/'project')
 print('testigo listo',sha(path))
if __name__=='__main__':control(TALLER/sys.argv[1])
