"""Additional conservative guards; never promote a previously blocked ray."""
from ray_geometry import *

def target_guards(cap,probe):
    target=unpack_point(probe['target']['point']);eye=unpack_point(probe['origin']);key=probe['target']['part_key'];region=cap['region']
    need(region[0][0]<=target[0]<=region[1][0] and region[0][2]<=target[2]<=region[1][2],'TARGET_OUTSIDE_CENSUS')
    need([math.floor((12282-target[2])/6),math.floor(target[0]/6)]==key[3:5],'TARGET_CELL_ID')
    indices=np.flatnonzero(cap['face_ids']==probe['target']['face']);need(len(indices)==1,'TARGET_FACE_ID');a,b,c=map(point,cap['vertices'][indices[0]]);normal=cross(sub(b,a),sub(c,a));need(normal[1]!=0,'TARGET_VERTICAL')
    if normal[1]<0:normal=tuple(-v for v in normal)
    signed=dot(normal,sub(eye,target));clearance=target[1]-max(unpacked(v) for v in probe['target_height_values'])
    return {'upward_plane_side':packed(signed),'eye_above_target_plane':signed>0,'target_clearance_min_m':packed(clearance)}

def water_column(pool,origin):
    water=[i for i,k in enumerate(pool['key']) if k[0]==0 and pool['role'][i]==2]
    if not water:return []
    tri=pool['tri'][water];high=max(origin[1],frac(tri[:,:,1].max()))+1
    return inspect_mesh(origin,(origin[0],high,origin[2]),tri,[pool['key'][i] for i in water],independent=True)['hits']

def refine_case(base,guards,water_eye):
    need(len(base['own_endpoint'])==1,'OWN_ENDPOINT')
    reasons=[]
    if not base['target_above_both']:reasons.append('TARGET_BETWEEN_DIAGONALS')
    if not guards['eye_above_target_plane']:reasons.append('EYE_BELOW_OR_ON_TARGET_PLANE')
    if base['origin_inside_conservative_boxes']:reasons.append('EYE_IN_BOX')
    for name,label in (('visual_hits','VISUAL_HIT'),('terrain_hits','TERRAIN_HIT'),('water_at_or_above_target','WATER_AT_OR_ABOVE_TARGET')):
        if base[name]:reasons.append(label)
    if base['nominal_sea_blocks']:reasons.append('NOMINAL_SEA')
    if water_eye:reasons.append('WATER_AT_OR_ABOVE_EYE')
    free=base['status']=='CONSERVATIVE_SOURCE_SEGMENT_FREE' and not reasons
    return {'cap':base['cap'],'probe':base['probe'],'frame':base['frame'],'status':'CONSERVATIVE_SOURCE_SEGMENT_FREE' if free else 'BLOCKED_OR_INCONCLUSIVE','reasons':reasons,**guards,'water_at_or_above_eye':water_eye}
