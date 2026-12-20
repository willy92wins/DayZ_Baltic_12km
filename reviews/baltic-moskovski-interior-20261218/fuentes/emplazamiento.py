"""Lectura acotada del frente ferroviario. Solo se utiliza geometría ya presente en el mapa."""
from base_m01 import *
from territorio import coords
from catalogo import vertices,nearlod
def odol(name):
 f=PARENT/PBO
 with f.open('rb') as h:
  _,ta,props=pbo_table(h,f.stat().st_size)
  return od.ODOL.from_bytes(get(h,ta[name[len(WORLD)+1:]]),strict=True)
def terreno():
 assert sha(ORIGINAL)==BASE['mundo']
 with ORIGINAL.open('rb')as f:v=vv.world_sections(f.read(32<<20),ORIGINAL.stat().st_size)
 header=v[0];assert code(header['heights'].tobytes())==BASE['terreno']['alturas']
 ob=np.memmap(ORIGINAL,dtype=vv.DTYPE,mode='r',offset=header['offset'],shape=(header['count'],))
 assert len(ob)==BASE['terreno']['objetos']
 mat=ob['matrix']
 ids=np.flatnonzero((mat[:,9]>8705)&(mat[:,9]<8840)&(mat[:,11]>9970)&(mat[:,11]<10174))
 rel=local(mat[ids,9:])
 objects=[];rails=[];platform=[];gabarit=[]
 for j,p in zip(ids,rel):
  row=ob[j]
  n=header['names'][row['model']]
  if n.startswith(WORLD+'/rail/') and abs(p[0])<20 and p[1]>-119:
   m=odol(n)
   lin=row['matrix'][:9].reshape(3,3).astype(float)
   print(Path(n).stem,'center',m.model_info.bounding_center,'auto',m.model_info.auto_center,'pose',np.round(p,2))
   # El pivote en el mundo es el centro ya compensado. Leer los puntos relativos al pivote.
   for r in (3.e15,1.e13):
    lod=nearlod(m,r)
    q=local(vertices(lod,np.zeros(3))@lin+row['matrix'][9:])
    materials={i:lod.textures[sec.texture_index].lower()for sec in lod.sections if sec.texture_index>=0 for i in sec.get_face_indices(lod.faces)}
    for i,f in enumerate(lod.faces):
     pt=q[list(f.vertex_indices)]
     if r==3e15:
      name=materials.get(i,'')
      (platform if name.endswith('concrete_ext.paa')else rails).append(pt.tolist())
     else:gabarit.append(pt.tolist())
  elif -37<=p[0]<=32 and -63<=p[1]<=14:
   objects.append(dict(n=n,i=int(row['ids']),pos=p,m=row['matrix']))
 h=header['heights']; vv0=np.array(SIT['suelo']['vertices'])
 assert np.max(abs(coords(h,xz(vv0[:,:2]))-H0-vv0[:,2]))<.00002
 pts=np.vstack(platform)
 print('andén',len(platform),pts.min(0).round(3),pts.max(0).round(3),'objetos',len(objects))
 print('extremo',np.unique(pts[pts[:,1]>pts[:,1].max()-5],axis=0).round(3))
 x,y=np.meshgrid(np.arange(-18,10,.5),np.arange(-65,-3,.5));g=np.stack([x,y],2)
 gy=coords(h,xz(g))-H0
 print('senda',np.round(np.column_stack([y[36::5,0],gy[36::5,18:33:3]]),2))
 print('cercanos',[(Path(e['n']).stem,e['pos'].round(1).tolist())for e in objects if -10<e['pos'][0]<4 and -60<e['pos'][1]<-6][:18])
 save(T/'anden.json',dict(mundo=BASE['mundo'],plataforma=platform,via=rails,geo=gabarit,otros=objects))
 bb=io.BytesIO();np.save(bb,h,allow_pickle=False);put(T/'alturas.npy',bb.getvalue())
if __name__=='__main__':terreno()
