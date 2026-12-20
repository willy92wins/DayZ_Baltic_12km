from travesias import *
def mosaico(archivo,salida,dim=352):
 arr=read(D/archivo)
 im=Image.new('RGB',(4*dim,4*dim),'#1c373c')
 for i,e in enumerate(stops):
  rutas=[p for p in arr if p['id'][:-1]==str(i+1)]
  u=np.array(e['pos'])
  p=np.vstack([u]+[np.asarray(r['p']) for r in rutas])
  d=max(np.ptp(p,axis=0).max()*1.34,185.)
  if not rutas:d=580.
  c=(p.min(0)+p.max(0))*.5
  l=detallar(*c,d,dim,True,rutas,False)
  dr=ImageDraw.Draw(l);rotulo(dr,6,6,str(i+1)+' · '+e['name']+' · '+str(round(d))+' m','#eedcab',13)
  dr.rectangle((0,0,dim-1,dim-1),outline='#132928',width=2)
  im.paste(l,((i%4)*dim,(i//4)*dim))
 im.save(D/salida,quality=94)
if __name__=='__main__':mosaico(sys.argv[1],sys.argv[2],int(sys.argv[3]))
