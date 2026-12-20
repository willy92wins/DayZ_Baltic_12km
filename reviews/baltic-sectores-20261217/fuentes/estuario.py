from arenal import *
def hebras():
 # En el labio, mechones cortos que afloran antes de caer y se deshacen en motas hacia abajo.
 img=sd.turbulencia().astype(float);al=img[:,:,3]/255.
 rng=np.random.default_rng(430485)
 x=np.arange(512)+.5;u,v=np.meshgrid(x,x)
 s=8.+u/64.;n=(256.-v)/64.;d=n-sd.curva(s)
 def campo(lon,lat):
  a=ndi.gaussian_filter(rng.normal(size=al.shape),(lat,lon),mode='wrap')
  return a/a.std()
 m=campo(26,16);r=campo(9,9);dif=campo(3,3);f=campo(.68,.68)
 j=sd.chorro(s,d)+.24*m+.092*r+.033*dif
 a=ndi.map_coordinates(campo(17.,1.4),[v+3.1*r+4.4*m+.73*dif,u+.6*r],order=1,mode='wrap')
 fascia=mix(j,9.78,10.48)*(1.-mix(j,11.67,12.88))*(1.-mix(abs(d)+.08*r,1.26,1.91))
 caida=mix(j,10.01,11.61)*(1.-mix(j,13.43,14.18))*(1.-mix(abs(d)+.083*r,1.57,2.1))
 grano=mix(.53*f+.48*r+.7*dif+.29*a,-.38,1.32)
 brota=.65*mix(a-.34*r+.3*m,-.09,1.72)+.36*grano
 a=np.minimum(.89,al*(.88+.12*np.tanh(dif))+.47*fascia*brota+.25*caida*grano)
 a*=mix(s,8.85,9.38)*(1.-mix(s,14.46,15.1))*mix(sd.chorro(s,d),9.48,10.04)*(1.-mix(sd.chorro(s,d),13.97,14.5))
 col=(.826+.15*a+.09*np.tanh(.53*f+.63*dif)+.027*np.tanh(r))[:,:,None]*[181.,207.,213.]
 return np.rint(np.dstack([col,a*255.])).clip(0,255).astype('B')
def montar(root,remate=None,detalle=hebras):
 t,w,ant,e,z,rc=sd.serie();r=manto(t,ant)
 if remate is not None:r=remate(t,r)
 assert np.array_equal(t[1130:1172,785:821],np.load(C/'hv.npy')[1130:1172,785:821])
 paso=sd.estudio_ceja(t,z,r,np.vstack([a[b[c]]for a,b,c,m,x in rc]))
 assert min(q['paso_min']for q in paso)>2.94 and min(q['prof_min']for q in paso)>.23
 en=max(p[-1] for p in rc)
 assert en<-.09
 assert not np.any((campo['navegable']|hum|rv|campo['apoyos'])[celda(*np.vstack([k[0][:,::2]for k in rc]).T)])
 g=empaquetar_mask(root,'Saba',t,z,r);save(root/'mezcla.json',g)
 m,sto=sd.contenido(root,t,e,r,rc,True)
 espuma=sd.nueva_paa(root,detalle());mx=sd.irrupcion(m,e)
 g['archivos'][sd.flecos]=espuma['paa']
 n=Path(sd.nombre).name;path=root/'native/output'/n
 buf=io.BytesIO();m.write(buf);f=put(root/'project/rail'/n,buf.getvalue())
 sg=dict(ruta=sd.nombre,id=sd.oid,origen=sd.org,anterior=sd.sha0,agua_original=len(sd.prim()[0]),lamina=len(e),grava=len(r),mlod=sha(f),relieve=code(np.load(C/'hv.npy').tobytes()),cantos=len(rc),caras_piedra=len(sto),paso=paso,enterradas_m=-en)
 if not path.exists():compilador(root)
 assert b'cp_gravel_co.paa' in path.read_bytes()
 o=sd.refirma(path.read_bytes(),t,e,r,sto,sg)
 espuma.update(sd.comprobar_agua(root,path.read_bytes(),mx));sg['aire']=espuma
 save(root/'texturas.json',g)
 np.savez(root/'salida.npz',**o);np.save(root/'terreno.npy',np.load(C/'hv.npy'))
 save(root/'obra.json',dict(compiler=binhash,objetos={n:sg},acabado=g))
if __name__=='__main__':montar(D/sys.argv[1])
