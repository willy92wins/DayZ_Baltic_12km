from superficie import *
# Adaptadores de tools/water/continuous_stream_pilot_v31.py:118-174. py3d congelado en ferrocarril/lector.
py3d=py
def add_mesh(lod, points, triangles, texture='', material='', upward_normal=False, uv=None, uv1=None):
    """Visual sheets use native stream winding (geometric normal down).
    Roadway keeps that winding and stores the native positive normal.
    """
    points = np.asarray(points, float)
    triangles = np.asarray(triangles, int).copy()
    normals = np.cross(points[triangles[:,1]]-points[triangles[:,0]], points[triangles[:,2]]-points[triangles[:,0]])
    flip = normals[:,1] > 0
    triangles[flip] = triangles[flip][:,::-1]
    normals[flip] *= -1
    size = np.linalg.norm(normals, axis=1)
    assert np.all(size > 1e-9), 'degenerate surface triangle'
    normals /= size[:,None]
    accumulated = np.zeros_like(points)
    for j in range(3): np.add.at(accumulated, triangles[:,j], normals)
    nlen = np.linalg.norm(accumulated, axis=1)
    accumulated[nlen > 0] /= nlen[nlen > 0,None]
    if upward_normal: accumulated *= -1
    offset, noffset = len(lod.points), len(lod.facenormals)
    for xyz,n in zip(points, accumulated):
        p=py3d.Point(); p.coords=tuple(xyz); p.mass=None; lod.points.append(p)
        lod.facenormals.append(tuple(n))
    for tri in triangles:
        f=py3d.Face(lod.points,lod.facenormals); f.texture=texture; f.material=material
        for ix in tri:
            v=py3d.Vertex(lod.points,lod.facenormals)
            v.point_index=int(offset+ix);v.normal_index=int(noffset+ix)
            v.uv=tuple(uv[ix]) if uv is not None else (points[ix,0]/4,points[ix,2]/4)
            if uv1 is not None: v.uv_sets[1]=tuple(uv1[ix])
            f.vertices.append(v)
        lod.faces.append(f)


def add_prism(lod, top, index, depth=180/512):
    top=np.asarray(top,float)
    pts=np.vstack((top, top-[0,depth,0]))
    faces=[[0,1,2],[5,4,3],[0,3,4],[0,4,1],[1,4,5],[1,5,2],[2,5,3],[2,3,0]]
    centre=pts.mean(0); offset=len(lod.points)
    for xyz in pts:
        p=py3d.Point();p.coords=tuple(xyz);p.mass=1;lod.points.append(p)
    selection=py3d.Selection(lod.points,lod.faces)
    volume=0.
    for ids in faces:
        t=pts[ids];n=np.cross(t[1]-t[0],t[2]-t[0])
        if n@(t.mean(0)-centre)>0: ids=ids[::-1];t=pts[ids];n=-n
        norm=np.linalg.norm(n);assert norm>1e-9
        n/=norm;ni=len(lod.facenormals);lod.facenormals.append(tuple(n))
        f=py3d.Face(lod.points,lod.facenormals)
        for ix in ids:
            v=py3d.Vertex(lod.points,lod.facenormals);v.point_index=offset+ix;v.normal_index=ni;v.uv=(0.,0.)
            f.vertices.append(v);selection.points[lod.points[offset+ix]]=1
        lod.faces.append(f);selection.faces[f]=1
        volume+=np.dot(t[0]-centre,np.cross(t[1]-centre,t[2]-centre))/6
    assert volume < -1e-9, ('collision winding',volume)
    lod.selections[f'Component{index:04d}']=selection
    return volume



def points(h):return np.array([a.coords for a in h.points],float).reshape(-1,3)
def setbounds(h,ctr):
 # Anclar el centro del ODOL a su coordenada original sin redondear dos veces.
 v=points(h);lo,hi=v.min(0),v.max(0)
 left=lo.astype('f4').astype(float);right=hi.astype('f4').astype(float)
 for j in range(3):
  if (left[j]+right[j])/2==ctr[j]:continue
  extent=max(hi[j]-ctr[j],ctr[j]-lo[j])
  for extra in (.00005,.00056,.0025,.0067,.0167):
   a=float(np.float32(ctr[j]-extent-extra))
   b=float(np.float32(2*ctr[j]-a))
   if (a+b)/2==ctr[j]:break
  left[j]=a;right[j]=b
 if not np.all(left==lo) or not np.all(right==hi):
  for s in [(-1,-1,-1),(-1,1,1),(1,1,-1),(1,-1,1)]:
   pt=py.Point();pt.coords=tuple(np.where(np.array(s)>0,right,left));h.points.append(pt)
 return (left+right)/2-ctr
