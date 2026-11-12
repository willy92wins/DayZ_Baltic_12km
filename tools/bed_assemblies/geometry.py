from fractions import Fraction as F
import collections,math
import numpy as np
from deps import profiles as p,boundary_check as check,certificate,origin_check,need

def exact_compare(a,b,label='EXACT'):
    if isinstance(b,dict):
        need(isinstance(a,dict) and set(a)==set(b),label+':KEYS')
        for k,v in b.items():exact_compare(a[k],v,label+':'+k)
    elif isinstance(b,list):
        need(isinstance(a,list) and len(a)==len(b),label+':LENGTH')
        for i,(x,y) in enumerate(zip(a,b)):exact_compare(x,y,label+':'+str(i))
    elif isinstance(b,(float,np.floating)):need(isinstance(a,(float,np.floating)) and math.isfinite(a) and a==b,label+':VALUE')
    else:need(type(a)==type(b) and a==b,label+':VALUE')

def face_records(source):
    result=[]
    for t in source.targets:
        a=t['data']
        for i,tri in enumerate(a['bed'][:,:3]):
            need(signed_side(tri[0],tri[1],tri)!=0,'VERTICAL_OR_DEGENERATE_BED')
            result.append({'instance':t['id'],'model':t['model'],'row':t['row'],
              'array_face':i,'face':int(a['bed_source_ids'][i,0]),'category':str(a['source_category'][i]),'tri':tri})
    return result

def signed_side(a,b,tri):
    a,b=p.point(a),p.point(b)
    values=[(b[0]-a[0])*(q[2]-a[2])-(b[2]-a[2])*(q[0]-a[0]) for q in map(p.point,tri)]
    return next((v for v in values if v),F(0))

def boundary_from(source):
    faces=face_records(source);edges={}
    for i,r in enumerate(faces):
        for j in range(3):
            a,b=tuple(r['tri'][j]),tuple(r['tri'][(j+1)%3]);need(a!=b,'ZERO_EDGE')
            edges.setdefault(tuple(sorted((a,b))),[]).append((i,j))
    boundary=[];joints=[]
    for (a,b),owners in sorted(edges.items()):
        need(len(owners)<=2,'NONMANIFOLD')
        if len(owners)==2:
            x,y=[faces[i] for i,_ in owners];need(signed_side(a,b,x['tri'])*signed_side(a,b,y['tri'])<0,'OVERLAPPED_FACES')
            if x['instance']!=y['instance']:joints.append({'a':list(a),'b':list(b),'owners':[[faces[i]['instance'],faces[i]['face'],j] for i,j in owners]})
        else:
            i,j=owners[0];r=faces[i];boundary.append({k:v for k,v in r.items() if k!='tri'}|{'id':f'{r["instance"]}:{r["face"]}:{j}','slot':j,'a':list(a),'b':list(b)})
    need(len({e['id'] for e in boundary})==len(boundary),'BOUNDARY_IDS')
    return boundary,joints

def boundary_expected(source):
    incidences=collections.defaultdict(list)
    for t in source.targets:
        a=t['data']
        for row,face in enumerate(a['bed_source_ids'][:,0]):
            tri=a['bed'][row,:3]
            need(check.barycentric(p.point(tri[0]),tuple(map(p.point,tri))) is not None,'EXPECTED_DEGENERATE_BED')
            for slot in range(3):incidences[frozenset((tuple(tri[slot]),tuple(tri[(slot+1)%3])))].append((t,row,int(face),slot))
    boundary=[];joints=[]
    for key,owners in sorted(incidences.items(),key=lambda pair:tuple(sorted(pair[0]))):
        need(len(key)==2 and len(owners) in (1,2),'INCIDENCE_DOMAIN');a,b=sorted(key)
        if len(owners)==1:
            t,i,face,slot=owners[0];boundary.append({'instance':t['id'],'model':t['model'],'row':t['row'],'array_face':i,'face':face,
              'category':str(t['data']['source_category'][i]),'id':f'{t["id"]}:{face}:{slot}','slot':slot,'a':list(a),'b':list(b)})
        else:
            sides=[]
            for t,i,_,_ in owners:
                q=next(tuple(v) for v in t['data']['bed'][i,:3] if tuple(v) not in key)
                qx,qz=F(float(q[0]))-F(float(a[0])),F(float(q[2]))-F(float(a[2]))
                bx,bz=F(float(b[0]))-F(float(a[0])),F(float(b[2]))-F(float(a[2]));sides.append(qx*bz-qz*bx)
            need(sides[0]*sides[1]<0,'EXPECTED_OVERLAP')
            if owners[0][0]['id']!=owners[1][0]['id']:joints.append({'a':list(a),'b':list(b),'owners':[[t['id'],f,j] for t,i,f,j in owners]})
    return boundary,joints

def positive_intervals(grid):
    result=[]
    for i,g in enumerate(grid):
        left,right=map(p.unpacked,g['t']);a,b=map(p.unpacked,g['b_minus_h'])
        if max(a,b)<=0:continue
        lo,hi=left,right
        if a<=0:lo=left-a*(right-left)/(b-a)
        if b<=0:hi=left-a*(right-left)/(b-a)
        need(lo<hi,'POSITIVE_INTERVAL');result.append((i,lo,hi))
    return result

def intervals_expected(grid):
    result=[]
    for i,g in enumerate(grid):
        t0,t1=map(p.unpacked,g['t']);h0,h1=map(p.unpacked,g['b_minus_h'])
        if h0>0 and h1>0:result.append((i,t0,t1));continue
        if h0<=0 and h1<=0:continue
        root=(t0*h1-t1*h0)/(h1-h0)
        result.append((i,t0,root) if h0>0 else (i,root,t1))
    return result

def probe(edge,part,lo,hi,tri,h,fp,independent=False):
    a,b=p.point(edge['a']),p.point(edge['b']);t=(lo+hi)/2;tri=tuple(map(p.point,tri));mid=tuple(a[k]+t*(b[k]-a[k]) for k in range(3))
    target=tuple((19*mid[k]+sum(v[k] for v in tri)/3)/20 for k in range(3))
    dx,dz=float(b[0]-a[0]),float(b[2]-a[2]);nx,nz=dz/math.hypot(dx,dz),-dx/math.hypot(dx,dz)
    center=tuple(sum(v[k] for v in tri)/3 for k in range(3))
    if nx*float(center[0]-mid[0])+nz*float(center[2]-mid[2])>0:nx,nz=-nx,-nz
    origin=(target[0]+F(2*nx),target[1]+F(1,2),target[2]+F(2*nz))
    grid=check.grid_expected if independent else p.grid_profile
    at=grid({'a':target,'b':target},h,fp)[0];oh=grid({'a':origin,'b':origin},h,fp)[0]
    return {'id':edge['id']+'/g'+str(part),'part':part,'positive_t':[p.packed(lo),p.packed(hi)],'t':p.packed(t),
      'target':p.packed_point(target),'origin':p.packed_point(origin),'target_above_source_terrain':at['b_minus_h'][0],
      'observer_above_source_terrain':oh['b_minus_h'][0],
      'target_minus_nominal_water':[p.packed(target[1]-p.unpacked(s['water'][0])) for s in at['nominal_water']]}

def segment_region(probe):
    points=np.array([[float(p.unpacked(x)) for x in probe[name]] for name in ('origin','target')]);q=np.stack([points.min(0)-1e-8,points.max(0)+1e-8])
    q[:,1]=[-1e9,1e9]  # retain water above the entire segment when testing its receptor
    return q.tolist()

def prepare_surfaces(chunks):
    result=[]
    for ch in chunks:
        ids=np.flatnonzero(ch['role']>0)
        if not len(ids):continue
        need(np.all(ch['n'][ids]==3),'NONTRI_SURFACE');v=ch['vertices'][ids,:3][:,:,[0,2]]
        low=np.minimum(np.minimum(v[:,0],v[:,1]),v[:,2]);high=np.maximum(np.maximum(v[:,0],v[:,1]),v[:,2])
        result.append((ch,ids,low,high))
    return result

def surfaces_expected(edge,prepared):
    result=[];a,b=edge['a'],edge['b'];lo=[min(a[0],b[0]),min(a[2],b[2])];hi=[max(a[0],b[0]),max(a[2],b[2])]
    for ch,ids,low,high in prepared:
        mask=(high[:,0]>=lo[0])&(high[:,1]>=lo[1])&(low[:,0]<=hi[0])&(low[:,1]<=hi[1])
        for i in ids[mask]:
            if ch['role'][i]!=2 and ch['row']==edge['row']:continue
            hit=check.overlap(edge,ch['vertices'][i,:3])
            if hit is not None:result.append({'instance':ch['id'],'model':ch['model'],'kind':ch['kind'],'face':int(ch['face'][i]),'role':'water' if ch['role'][i]==2 else 'other_bed',**hit})
    return result

def vertices(chunk):
    return [{'id':[chunk['id'],int(face),j],'point':chunk['vertices'][i,j].tolist()} for i,face in enumerate(chunk['face']) for j in range(int(chunk['n'][i]))]

def refine(probe,ray,chunks,assembly_ids,registry,census,independent=False,used=None):
    remaining=ray['origin_inside_conservative_model_boxes'].copy();keys=[]
    clear_other=not ray['hits'] and not ray['source_terrain_blocks'] and not ray['source_nominal_water_blocks'] and not ray['visual_water_at_or_above_target']
    if clear_other:
        for identity in remaining.copy():
            if identity not in assembly_ids:continue
            selected=[ch for ch in chunks if ch['id']==identity];need(len(selected)==1 and selected[0]['world'],'ORIGIN_PIECE')
            ch=selected[0];origin=p.unpack_point(probe['origin']);key=probe['id']+'@'+str(identity);keys.append(key)
            if independent:
                verts=[]
                for row,face in enumerate(ch['face']):
                    for slot in range(int(ch['n'][row])):verts.append({'id':[ch['id'],int(face),slot],'point':[float(x) for x in ch['vertices'][row,slot]]})
                need(key in registry and str(identity) in census,'MISSING_CERTIFICATE');entry=registry[key]
                need(entry['probe']==probe['id'] and entry['instance']==identity,'CERTIFICATE_BINDING')
                cert={**entry['certificate'],'vertex_ids':census[str(identity)]};indices=np.flatnonzero(ch['face']==cert['face']);need(len(indices)==1,'CERTIFICATE_FACE')
                separated,_=origin_check.verify_certificate(cert,verts,origin,ch['vertices'][indices[0],:3],cert['face']);used.add(key)
            else:
                if key not in registry:
                    verts=vertices(ch)
                    i,sign=certificate.select(ch,origin);cert=certificate.prove(verts,origin,ch['vertices'][i,:3],int(ch['face'][i]),sign)
                    identities=cert.pop('vertex_ids')
                    if str(identity) in census:need(census[str(identity)]==identities,'CENSUS_CHANGED')
                    else:census[str(identity)]=identities
                    registry[key]={'probe':probe['id'],'instance':identity,'certificate':cert}
                separated=registry[key]['certificate']['separated']
            if separated:remaining.remove(identity)
    return {'status':'CONSERVATIVE_SOURCE_SEGMENT_FREE' if clear_other and not remaining else 'BLOCKED_OR_INCONCLUSIVE_SOURCE_SEGMENT',
      'remaining_origin_boxes':remaining,'origin_certificates':keys,'native_acceptance':False,'render_visibility':False}

def validate_probe(probe,edge,tri):
    target=p.unpack_point(probe['target']);origin=p.unpack_point(probe['origin']);triangle=list(map(p.point,tri));w=check.barycentric(target,triangle)
    need(w is not None and min(w)>0 and target[1]==sum(q*v[1] for q,v in zip(w,triangle)),'TARGET_FACE')
    need(origin[1]-target[1]==F(1,2) and abs(float((origin[0]-target[0])**2+(origin[2]-target[2])**2)-4)<1e-12,'OBSERVER_DISTANCE')
    a,b=map(p.point,(edge['a'],edge['b']));t=p.unpacked(probe['t']);at=tuple(a[k]+t*(b[k]-a[k]) for k in range(3))
    need(target==tuple((57*at[k]+sum(q[k] for q in triangle))/60 for k in range(3)),'TARGET_INSET')
    dx,dz=origin[0]-target[0],origin[2]-target[2]
    need(abs(float(dx*(b[0]-a[0])+dz*(b[2]-a[2])))<1e-10,'OBSERVER_PERPENDICULAR')
    need(dx*(sum(q[0] for q in triangle)/3-at[0])+dz*(sum(q[2] for q in triangle)/3-at[2])<0,'OBSERVER_OUTWARD')

def report_summary(rows):
    gaps=[p.unpacked(x) for e in rows for g in e['grid'] for x in g['b_minus_h']]
    return {'boundary_edges':len(rows),'positive_edges':sum(bool(e['probes']) for e in rows),'probes':sum(len(e['probes']) for e in rows),
      'categories':dict(collections.Counter(e['category'] for e in rows)),'min_b_minus_h':float(min(gaps)),'max_b_minus_h':float(max(gaps))}
