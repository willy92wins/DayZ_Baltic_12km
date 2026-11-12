from pathlib import Path
from fractions import Fraction as F
import itertools,json,math,sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import Scene,FRAMES,SCENE,SCENE_SHA,need,sha,dump
from profiles import packed,unpacked,point,packed_point,unpack_point
from rays import prepare,inspect

def compare(a,b,label='ROOT'):
    if isinstance(b,dict):
        need(isinstance(a,dict) and set(a)==set(b),label+':KEYS')
        for k in b:compare(a[k],b[k],label+':'+k)
    elif isinstance(b,list):
        need(isinstance(a,list) and len(a)==len(b),label+':LENGTH')
        rational_fields={'t','terrain','b_minus_h','water','surface_y','b_minus_surface','target','origin','target_above_source_terrain','observer_above_source_terrain','target_minus_nominal_water','interval','target_minus_water'}
        if rational_fields.intersection(label.split(':')) and len(b)==2 and all(type(x) is int for x in b) and all(type(x) is int for x in a):
            need(a[1]>0 and b[1]>0 and abs(F(*a)-F(*b))<=F(1,100000000),label+':RATIONAL_VALUE')
        else:
            for i,(x,y) in enumerate(zip(a,b)):compare(x,y,label+':'+str(i))
    elif isinstance(b,float):need(isinstance(a,(int,float)) and math.isfinite(a) and abs(a-b)<=1e-9,label+':VALUE')
    else:need(type(a)==type(b) and a==b,label+':VALUE')

def edges_expected(data):
    faces=data['bed'][:,:3];counts={};owner={}
    for i,face in enumerate(faces):
        for j in range(3):
            pair=sorted([tuple(face[j]),tuple(face[(j+1)%3])]);key=tuple(pair);counts[key]=counts.get(key,0)+1;owner[key]=(i,j)
    need(max(counts.values())<=2 and all(a!=b for a,b in counts),'BOUNDARY_TOPOLOGY')
    return [{'id':f'{int(data["bed_source_ids"][owner[k][0],0])}:{owner[k][1]}','array_face':owner[k][0],
      'face':int(data['bed_source_ids'][owner[k][0],0]),'slot':owner[k][1],'category':str(data['source_category'][owner[k][0]]),
      'a':list(k[0]),'b':list(k[1])} for k in sorted(counts) if counts[k]==1]

def barycentric(p,tri,axes=(0,2)):
    x,y=axes;a,b,c=tri;det=(b[x]-a[x])*(c[y]-a[y])-(c[x]-a[x])*(b[y]-a[y])
    if not det:return None
    u=((p[x]-a[x])*(c[y]-a[y])-(c[x]-a[x])*(p[y]-a[y]))/det
    v=((b[x]-a[x])*(p[y]-a[y])-(p[x]-a[x])*(b[y]-a[y]))/det
    return (1-u-v,u,v)

def domain(first,last):
    lo,hi=F(0),F(1)
    for a,b in zip(first,last):
        if a==b:
            if a<0:return None
        elif a<b:lo=max(lo,a/(a-b))
        else:hi=min(hi,a/(a-b))
    return (lo,hi) if hi>=lo else None

def overlap(edge,triangle):
    a,b=map(point,(edge['a'],edge['b']));tri=tuple(map(point,triangle));wa,wb=barycentric(a,tri),barycentric(b,tri)
    if wa is None:return None
    interval=domain(wa,wb)
    if interval is None:return None
    lo,hi=interval;start=sum(w*p[1] for w,p in zip(wa,tri));end=sum(w*p[1] for w,p in zip(wb,tri))
    heights=[start+t*(end-start) for t in interval];diff=[a[1]+t*(b[1]-a[1])-h for t,h in zip(interval,heights)]
    return {'t':[packed(lo),packed(hi)],'surface_y':[packed(x) for x in heights],'b_minus_surface':[packed(x) for x in diff],
      'positive_length':hi>lo,'same_height_all_along':hi>lo and all(x==0 for x in diff)}

def grid_expected(edge,h,fp):
    a,b=map(point,(edge['a'],edge['b']));n=len(h);top=6*(n-1)
    xs=[a[0],b[0]];zs=[a[2],b[2]];entries=[];breaks={F(0),F(1)}
    for r in range(max(0,math.floor((top-max(zs))/6)-1),min(n-2,math.ceil((top-min(zs))/6)+1)+1):
        for c in range(max(0,math.floor(min(xs)/6)-1),min(n-2,math.ceil(max(xs)/6)+1)+1):
            xy=[(6*c,top-6*r),(6*c+6,top-6*r),(6*c,top-6*r-6),(6*c+6,top-6*r-6)]
            hh=[h[r,c],h[r,c+1],h[r+1,c],h[r+1,c+1]];pond=bool(np.isfinite(fp['plane'][r,c]));ww=fp['field'][r,c] if pond else [.75]*4
            for t,indices in enumerate(((0,1,3),(0,2,3))):
                tri=[(F(xy[i][0]),F(float(hh[i])),F(xy[i][1])) for i in indices]
                start,last=barycentric(a,tri),barycentric(b,tri);domain_t=domain(start,last)
                if domain_t is None or domain_t[0]==domain_t[1]:continue
                hy=[sum(w*p[1] for w,p in zip(weights,tri)) for weights in (start,last)]
                wy=[sum(w*F(float(ww[i])) for w,i in zip(weights,indices)) for weights in (start,last)]
                entries.append((domain_t,[r,c,t],pond,hy,wy));breaks.update(domain_t)
    out=[];ts=sorted(breaks)
    for left,right in zip(ts,ts[1:]):
        mid=(left+right)/2;hits=[e for e in entries if e[0][0]<mid<e[0][1]];need(bool(hits),'GRID_COVERAGE')
        heights=[[hy[0]+v*(hy[1]-hy[0]) for v in (left,right)] for _,_,_,hy,_ in hits]
        need(all(p==heights[0] for p in heights),'HEIGHT_CONTINUITY')
        surfaces=[{'cell':cell,'pond':pond,'water':[packed(wy[0]+v*(wy[1]-wy[0])) for v in (left,right)]} for _,cell,pond,_,wy in hits]
        out.append({'t':[packed(left),packed(right)],'terrain':[packed(x) for x in heights[0]],
          'b_minus_h':[packed(a[1]+v*(b[1]-a[1])-y) for v,y in zip((left,right),heights[0])],'nominal_water':surfaces})
    return out

def other_expected(edge,chunks,target_row):
    result=[];aa=np.asarray(edge['a'])[[0,2]];bb=np.asarray(edge['b'])[[0,2]]
    for ch in chunks:
        for i in np.flatnonzero((ch['role']==2)|((ch['role']==1)&(ch['row']!=target_row))):
            tri=ch['vertices'][i,:3];xx=tri[:,[0,2]]
            if np.any(xx.max(0)<np.minimum(aa,bb)) or np.any(xx.min(0)>np.maximum(aa,bb)):continue
            r=overlap(edge,tri)
            if r is not None:result.append({'instance':ch['id'],'model':ch['model'],'kind':ch['kind'],'face':int(ch['face'][i]),'role':'water' if ch['role'][i]==2 else 'other_bed',**r})
    return result

def probe_expected(edge,grid,data,h,fp):
    choices=[(sum(unpacked(x) for x in part['b_minus_h'])/2,sum(unpacked(x) for x in part['t'])/2) for part in grid if sum(unpacked(x) for x in part['b_minus_h'])>0]
    if not choices:return None
    _,t=max(choices);a,b=map(point,(edge['a'],edge['b']));tri=list(map(point,data['bed'][edge['array_face'],:3]))
    mid=tuple(a[k]+t*(b[k]-a[k]) for k in range(3));center=tuple(sum(p[k] for p in tri)/3 for k in range(3));target=tuple((19*mid[k]+center[k])/20 for k in range(3))
    nx,nz=float(b[2]-a[2]),float(a[0]-b[0]);length=math.hypot(nx,nz);nx,nz=nx/length,nz/length
    if nx*float(center[0]-mid[0])+nz*float(center[2]-mid[2])>0:nx,nz=-nx,-nz
    origin=(target[0]+F(2*nx),target[1]+F(1,2),target[2]+F(2*nz))
    gt=grid_expected({'a':target,'b':target},h,fp)[0];go=grid_expected({'a':origin,'b':origin},h,fp)[0]
    return {'t':packed(t),'target':packed_point(target),'origin':packed_point(origin),
      'target_above_source_terrain':packed(target[1]-unpacked(gt['terrain'][0])),
      'observer_above_source_terrain':packed(origin[1]-unpacked(go['terrain'][0])),
      'target_minus_nominal_water':[packed(target[1]-unpacked(s['water'][0])) for s in gt['nominal_water']]}

def minus(a,b):return tuple(x-y for x,y in zip(a,b))
def determinant(a,b,c):return a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])
def solve(a,b,c,rhs):
    det=determinant(a,b,c)
    return None if not det else (determinant(rhs,b,c)/det,determinant(a,rhs,c)/det,determinant(a,b,rhs)/det)

def tri_hit(o,target,tri):
    a,b,c=tri;d=minus(target,o);e=minus(b,a);f=minus(c,a)
    solution=solve(d,tuple(-v for v in e),tuple(-v for v in f),minus(a,o))
    if solution:
        t,u,v=solution
        return (t,t) if 0<=t<=1 and u>=0 and v>=0 and u+v<=1 else None
    axes=next((pair for pair in ((0,1),(0,2),(1,2)) if barycentric(a,tri,pair) is not None),None)
    if axes is None:return None
    if determinant(e,f,minus(o,a)) or determinant(e,f,minus(target,a)):return None
    return domain(barycentric(o,tri,axes),barycentric(target,tri,axes))

def independent_hull(o,target,vertices):
    vertices=sorted(set(map(point,vertices)))
    if len(vertices)<3:return 'DEGENERATE_POTENTIAL',None
    if len(vertices)==3:
        if all(barycentric(vertices[0],vertices,pair) is None for pair in ((0,1),(0,2),(1,2))):return 'DEGENERATE_POTENTIAL',None
        hit=tri_hit(o,target,vertices);return ('TRIANGLE',hit) if hit is not None else (None,None)
    a,b,c,d=vertices;ba,ca,da=minus(b,a),minus(c,a),minus(d,a)
    first=solve(ba,ca,da,minus(o,a))
    if first is not None:
        last=solve(ba,ca,da,minus(target,a));hit=domain((1-sum(first),*first),(1-sum(last),*last))
        return ('QUAD_CONVEX_HULL',hit) if hit is not None else (None,None)
    valid=[tri for tri in itertools.combinations(vertices,3) if any(barycentric(tri[0],tri,pair) is not None for pair in ((0,1),(0,2),(1,2)))]
    if not valid:return 'DEGENERATE_POTENTIAL',None
    hits=[hit for tri in valid if (hit:=tri_hit(o,target,tri)) is not None]
    return ('PLANAR_QUAD_CONVEX_HULL',(min(h[0] for h in hits),max(h[1] for h in hits))) if hits else (None,None)

def placed_other(scene,frame,kind):
    chunks=[]
    for r in scene.raw:
        if r['kind']!=kind:continue
        v=r['vertices'];result=v.copy()
        if not r['world']:
            q=v+r['center'] if frame.startswith('center') else v
            m=r['matrix'][:9].reshape(3,3)
            if frame.endswith('column'):m=m.T
            for k in range(3):result[:,:,k]=q[:,:,0]*m[0,k]+q[:,:,1]*m[1,k]+q[:,:,2]*m[2,k]+r['matrix'][9+k]
        chunks.append({**r,'vertices':result})
    return chunks

def continuations(surfaces):
    """Full same-height coverage by each neighbor/layer, not a visibility claim."""
    groups={};seen=set()
    for s in surfaces:
        identity=(s['instance'],s['kind'],s['face'])
        need(identity not in seen,'DUPLICATE_SURFACE');seen.add(identity)
        if s['role']!='other_bed' or not s['same_height_all_along']:continue
        lo,hi=map(unpacked,s['t']);need(0<=lo<hi<=1,'CONTINUATION_DOMAIN')
        need(all(unpacked(v)==0 for v in s['b_minus_surface']),'CONTINUATION_HEIGHT')
        groups.setdefault((s['instance'],s['model'],s['kind']),[]).append((lo,hi,s['face']))
    result=[]
    for (instance,model,kind),spans in sorted(groups.items()):
        end=F(0);complete=True
        for lo,hi,_ in sorted(spans):
            if lo>end:complete=False;break
            end=max(end,hi)
        complete=complete and end==1
        # Independent endpoint partition: overlaps cannot compensate for gaps.
        stops=sorted({F(0),F(1),*(v for a,b,_ in spans for v in (a,b))})
        swept=all(any(a<=(x+y)/2<=b for a,b,_ in spans) for x,y in zip(stops,stops[1:]))
        need(complete==swept,'CONTINUATION_UNION')
        if complete:result.append({'instance':instance,'model':model,'kind':kind,'faces':sorted(f for _,_,f in spans)})
    return result

def exact_joint(edge,triangle,continuation,chunks):
    """Stronger witness: identical neighbor boundary, opposite face interior."""
    pair=tuple(sorted(map(tuple,(edge['a'],edge['b']))));a,b=map(point,pair)
    side=lambda p:(b[0]-a[0])*(p[2]-a[2])-(b[2]-a[2])*(p[0]-a[0])
    own=next((side(point(p)) for p in triangle if side(point(p))),F(0))
    owners=[]
    for ch in chunks:
        if ch['id']!=continuation['instance'] or ch['kind']!=continuation['kind']:continue
        for i in np.flatnonzero(ch['role']==1):
            tri=ch['vertices'][i,:int(ch['n'][i])]
            for j in range(len(tri)):
                if tuple(sorted((tuple(tri[j]),tuple(tri[(j+1)%len(tri)]))))==pair:
                    neighbor=next((side(point(p)) for p in tri if side(point(p))),F(0))
                    owners.append((int(ch['face'][i]),own*neighbor<0))
    return len(owners)==1 and owners[0][0] in continuation['faces'] and owners[0][1]

def segment_constraints(probe,chunks,h,fp):
    """Independent full-segment grid and receiver-water predicates."""
    o=unpack_point(probe['origin']);p=unpack_point(probe['target'])
    grid=grid_expected({'a':o,'b':p},h,fp)
    terrain=any(unpacked(v)<=0 for row in grid for v in row['b_minus_h'])
    nominal=any(o[1]+unpacked(t)*(p[1]-o[1])<=unpacked(w)
      for row in grid for s in row['nominal_water'] for t,w in zip(row['t'],s['water']))
    water=[]
    for ch in chunks:
        for i in np.flatnonzero(ch['role']==2):
            hit=overlap({'a':p,'b':p},ch['vertices'][i,:3])
            if hit is not None:water.append({'instance':ch['id'],'face':int(ch['face'][i]),'target_minus_water':hit['b_minus_surface'][0]})
    return {'source_terrain_blocks':terrain,'source_nominal_water_blocks':nominal,
      'water_at_target':water,'visual_water_at_or_above_target':any(unpacked(w['target_minus_water'])<=0 for w in water)}

def selection_coverage(edges):
    positive=[e['id'] for e in edges if any(unpacked(v)>0 for part in e['grid'] for v in part['b_minus_h'])]
    missing=[e['id'] for e in edges if e['id'] in positive and e['probe'] is None]
    need(not missing,'POSITIVE_EDGE_WITHOUT_SELECTED_PROBE:'+str(missing))
    return {'positive_endpoint_edge_ids':positive,'positive_edges_without_selected_probe':missing,
      'selection':'maximum_positive_grid_piece_midpoint; not every positive subinterval or continuous area'}

def index_contract(scene):
    p=SCENE/'consumed-r1.json';digest='308f8779262aed263daca78c61f0d102cb35727d8aaf5a72665ae7c3d4ebbfab'
    need(sha(p)==digest,'INDEX_RECEIPT_PIN');v=json.loads(p.read_bytes())
    need(v['status']=='SCENE_SOURCE_INDEX_VERIFIED' and v['scene_sha256']==SCENE_SHA and v['instances']==2578398,'INDEX_RECEIPT')
    need(scene.scene['hypotheses']==list(FRAMES) and scene.scene['box_unit_m']==1 and scene.scene['matrix_quantization_denominator']==1<<24,'INDEX_CONTRACT')
    return {'path':str(p),'sha256':digest,'scene_sha256':SCENE_SHA,'hypotheses':list(FRAMES),
      'method':'Previously consumed full 2578398-instance union; outward integer interval rounding of raw/center row/column, including proxies. Not reexecuted.'}

def verify(value,scene):
    expected=edges_expected(scene.target);need(len(value['edges'])==len(expected),'EDGE_COUNT')
    compare(value['region'],scene.region,'REGION')
    lo,hi=np.floor(scene.region[0]),np.ceil(scene.region[1]);rows=[]
    # Full-array independent predicate, no product-provided instance subset.
    mask=np.ones(len(scene.bounds),bool)
    for axis in range(3):mask&=(scene.bounds[:,0,axis]<=hi[axis])&(scene.bounds[:,1,axis]>=lo[axis])
    rows=np.flatnonzero(mask)
    compare(value['candidates'],[{'row':int(r),'id':int(scene.poses['ids'][r]),'model':int(scene.poses['model'][r])} for r in rows],'CANDIDATES')
    need(value['target_id']==19394363 and value['target_row']==scene.target_row,'TARGET')
    for got,e in zip(value['edges'],expected):
        for k in e:compare(got[k],e[k],'EDGE:'+k)
        grid=grid_expected(e,scene.h,scene.fp);compare(got['grid'],grid,'GRID');need(set(got['frames'])==set(FRAMES),'FRAMES')
        compare(got['probe'],probe_expected(e,grid,scene.target,scene.h,scene.fp),'PROBE')
        if got['probe'] is not None:
            # Validate point strictly in the receiver face and declared fixed observer displacement.
            probe=got['probe'];p=unpack_point(probe['target']);o=unpack_point(probe['origin']);tri=tuple(map(point,scene.target['bed'][e['array_face'],:3]));w=barycentric(p,tri)
            need(w is not None and min(w)>0 and p[1]==sum(a*b[1] for a,b in zip(w,tri)),'PROBE_TARGET')
            need(o[1]-p[1]==F(1,2) and abs(float((o[0]-p[0])**2+(o[2]-p[2])**2)-4)<1e-12,'PROBE_DISTANCE')
        else:need(all(sum(unpacked(x) for x in g['b_minus_h'])<=0 for g in got['grid']),'MISSING_PROBE')
    coverage=selection_coverage(value['edges']);free={frame:[] for frame in FRAMES};joined={frame:{} for frame in FRAMES};joints={frame:{} for frame in FRAMES}
    for frame in FRAMES:
        chunks=placed_other(scene,frame,'Visual');road=placed_other(scene,frame,'Roadway');prepared=prepare(chunks)
        for ch in chunks+road:
            points=ch['vertices'][np.arange(4)<ch['n'][:,None]];box=scene.bounds[ch['row']]
            need(np.all(points.min(0)>=box[0]) and np.all(points.max(0)<=box[1]),'GEOMETRY_OUTSIDE_INDEX')
        for got,e in zip(value['edges'],expected):
            row=got['frames'][frame];surfaces=other_expected(e,chunks+road,scene.target_row);compare(row['other_surfaces'],surfaces,'SURFACES')
            joined[frame][e['id']]=continuations(surfaces)
            joints[frame][e['id']]=[{**s,'exact_opposite_boundary':exact_joint(e,scene.target['bed'][e['array_face'],:3],s,chunks+road)} for s in joined[frame][e['id']]]
            if got['probe'] is None:need(row['ray'] is None,'EXTRA_RAY');continue
            actual=inspect(got['probe'],e,prepared,scene.target_row,scene.h,scene.fp,hit_function=independent_hull)
            for k,v in segment_constraints(got['probe'],chunks,scene.h,scene.fp).items():compare(actual[k],v,'SEGMENT:'+k)
            compare(row['ray'],actual,'RAY')
            if actual['status']=='CONSERVATIVE_SOURCE_SEGMENT_FREE':free[frame].append(e['id'])
        print(json.dumps({'consumed_frame':frame,'free_source_segments':len(free[frame])}),flush=True)
    compare(value['claims'],{'full_target_boundary':True,'native_frame':False,'visibility':False,'water_volume':False,'map_repaired':False},'CLAIMS')
    compare(value['inputs'],scene.inputs,'INPUTS')
    free_all=sorted(set.intersection(*(set(x) for x in free.values())))
    seams=[eid for eid in free_all if all(any(s['kind']=='Visual' for s in joined[f][eid]) for f in FRAMES)]
    exterior=[eid for eid in free_all if all(not joined[f][eid] for f in FRAMES)]
    mixed=sorted(set(free_all)-set(seams)-set(exterior));need(not set(exterior)&set(seams),'SEAM_AS_EXTERIOR')
    return {'boundary_edges':len(expected),'candidates':len(rows),'probes':sum(r['probe'] is not None for r in value['edges']),
      'selection_coverage':coverage,'free_source_segment_ids':free,'free_in_all_frames':free_all,
      'continues_other_bed':joined,'exact_neighbor_boundary_witnesses':joints,
      'free_seam_in_all_frames':seams,'free_exterior_in_all_frames':exterior,'free_unresolved_continuity':mixed,
      'index_contract':index_contract(scene)}

if __name__=='__main__':
    product=Path(sys.argv[1]);p=product/'boundary.json';need(p.stat().st_size<64*1024**2,'OUTPUT_CAP');value=json.loads(p.read_bytes())
    scene=Scene(product);result=verify(value,scene);scene.verify_after()
    dump(Path(sys.argv[2]),{'status':'BED_BOUNDARY_AND_SOURCE_SEGMENTS_VERIFIED','boundary_sha256':sha(p),**result,
      'native_acceptance':False,'render_visibility_certified':False,'map_repaired':False,
      'independence_limits':['Input loaders, inspect orchestration and conservative AABB/SAT guard shared; boundary enumeration, grid clipping, surface clipping, placement arithmetic and ray/simplex kernel differ. Segment terrain/water flags additionally recomputed independently.',
        'Frame convention and nominal sea height0.75m are shared SOURCE assumptions, not native certification.',
        'Origin rejection uses the full model AABB, including the receiver model: conservative even for concave or hollow geometry.',
        'Frame construction double precision; <=1e-8m numerical separation guard under coordinate/transform caps, not a physical tolerance']})
