from releer_sur import *
def nueva_vista(k,n,direccion,carpeta='cauces4'):
 p=param[k];o=Curso(k);L=p['largo'];curva=pm.geo(p)
 m,x=leer_modelo((D/carpeta/'native/output'/o.n).read_bytes())
 deck=r'dz\surfaces\data\roadway\wood_planks_ext.paa'
 w=Plano(np.array(list(caras_t(m.lods[-1],x[-1],deck)))+o.org)
 t=np.load(D/'cauces3/altura_prueba.npy')
 with np.load(D/carpeta/(k+'-lectura.npz')) as b:
  g=Plano(b['grava']);wat=Plano(b['agua'])
 # Medir en la capa de contacto de los modelos finales. Mantener el suelo de la plataforma despejado hacia las dos barandillas.
 y=L*.5+(-.74 if k==s13 else .19)
 s=o.mitad+(8.41 if k==s13 else -9.32)
 objetivo=o.eje(np.asarray([s]))[0]
 look=[objetivo[0],o.agua(np.array([s]))[0]+.39,objetivo[1]]
 deck_coords=curva([y,y+.15,y-.15],[.423*direccion,.316*direccion,.31*direccion]);Q=deck_coords[:,::2]
 h=w.top(Q);nivel=wat.top(Q);bajo=suelo(Q,t)
 assert (h>np.maximum.reduce([bajo,nivel,g.top(Q)])+1.23).all()
 assert np.max(abs(h-deck_coords[:,1]))<.01
 deck_coords[:,1]=h
 # Apoyos alternativos en tierra firme, a izquierda y derecha del puente. Sólo si el motor no reconoce el tablero.
 u,c=np.meshgrid(np.array([-1.53,-.85,.06,.78,L-.78,L-.06,L+.85,L+1.53]),[1.82,2.4,3.01])
 opt=curva(u.ravel(),c.ravel()*direccion)[:,::2]
 z=suelo(opt,t);bien=(g.top(opt)<z-.06)&(wat.top(opt)<z-.65)&(z>1.8)
 bien&=cKDTree(o.plantas[:,::2]).query(opt)[0]>2.5
 a=opt[bien];assert len(a)>3
 l0=np.linalg.norm(a-objetivo,axis=1)
 ix=np.argsort(l0)
 sec=np.c_[a[:,0],z[bien],a[:,1]][ix[[0,2,-1]]]
 print(k,'tablero',deck_coords[0].round(3),'cota de agua',nivel.round(3),'alternativas',sec.round(2),flush=True)
 reg=dict(id='V'+str(n),feet=deck_coords[0].round(6),target=np.round(look,6),alts=sec.round(6))
 site=dict(id=reg['id'],titulo='Arroyo del paso oeste'if k==s13 else 'Curva del Pliussa',
  subtitulo='Vista desde el paso de madera hacia el giro del arroyo.'if k==s13 else 'Curva aguas arriba y unión del talud con la grava.',
  sector=14,tipo='arroyo',lugar=k,frente=round(float(np.linalg.norm(deck_coords[0]-look)),5),coste=0.)
 return reg,site,dict(id=reg['id'],tablero=o.n,sha=sha(D/carpeta/'native/output'/o.n),agua=nivel[0],tierra=bajo[0],altura=h[0],margen_lateral=.93-.423)
if __name__=='__main__':
 carpeta=sys.argv[1]if len(sys.argv)>1 else 'cauces4'
 a,b,c=zip(nueva_vista(s13,26,-1.,carpeta),nueva_vista(s14,27,1.,carpeta))
 destino='sobre_tablas.json'if carpeta=='cauces4'else 'sobre_tablas-'+carpeta+'.json'
 save(E/destino,dict(ruta=a,sitios=b,datos=c))
