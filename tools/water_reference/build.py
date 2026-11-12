from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import load,selected,rings,edge_xz,unchanged,dump,need
from geometry import window_faces,face_edge_contacts,intervals_on_edge,touch_kind,bfs_partition
from shapely import STRtree
from shapely.geometry import shape,LineString,Point,box

def catalog(data):
    rows=[];parts=[]
    for r in selected(data):
        g=shape(r['geometry']);need(g.is_valid and not g.is_empty,'REFERENCE_VALID')
        profile=data['profiles'].get(r['properties'].get('id'))
        row={k:v for k,v in r.items() if k!='geometry'}
        row.update(bounds=list(g.bounds),area_m2=g.area,parts=[])
        row['profile']=None if profile is None else {'id':r['properties']['id'],'samples':len(profile),'first':profile[0].tolist(),'last':profile[-1].tolist()}
        for i,poly in enumerate(rings(r['geometry'])):
            pid=r['id']+f'/part:{i}';p=shape({'type':'Polygon','coordinates':poly})
            row['parts'].append({'id':pid,'bounds':list(p.bounds),'area_m2':p.area,'holes':len(poly)-1})
            parts.append((pid,p,r['id']))
        rows.append(row)
    return rows,parts

def contact_graph(parts):
    tree=STRtree([g for _,g,_ in parts]);edges=[];points=[]
    for i,(pid,g,_) in enumerate(parts):
        for j in sorted(tree.query(g)):
            if j<=i:continue
            k=touch_kind(g,parts[j][1])
            if k: (points if k=='point' else edges).append({'a':pid,'b':parts[j][0],'kind':k})
    return {'contacts':edges,'point_contacts':points,'components':bfs_partition([p[0] for p in parts],[(e['a'],e['b']) for e in edges])}

def local_window(s,data,parts):
    bounds,faces=window_faces(s,data['terrain']['heights'],data['footprint']['plane'],data['footprint']['field'])
    edges=face_edge_contacts([x[0] for x in faces],data['terrain']['heights'],data['footprint']['plane'],data['footprint']['field'])
    groups=bfs_partition([x[0] for x in faces],edges);mapping={};bbox=box(*bounds)
    for pid,p,_ in parts:
        if not p.intersects(bbox):continue
        links=[fid for fid,g in faces if p.intersection(g).area>0]
        if links:mapping[pid]=links
    connections=[]
    for group in groups:
        ids=[pid for pid,links in mapping.items() if set(group).intersection(links)]
        connections.append({'faces':group,'reference_parts':sorted(ids)})
    return {'bounds':bounds,'wet_faces':len(faces),'contacts':edges,'reference_face_links':mapping,'components':connections}

def analyze(data):
    rows,parts=catalog(data);graph=contact_graph(parts);sites=[]
    for s in data['anomalies']['shores']:
        edge=LineString(edge_xz(s));near=[]
        for pid,g,parent in parts:
            dist=g.distance(edge)
            if dist>12:continue
            intervals=intervals_on_edge(g,edge)
            wet=s['visual_common_wet_interval']
            covered=sum(max(0,min(b,wet[1])-max(a,wet[0])) for a,b in intervals)*edge.length
            near.append({'part':pid,'feature':parent,'edge_distance_m':dist,'edge_intervals':intervals,
              'shore_points_covered':[g.covers(Point(p)) for p in s['points']],
              'common_wet_supported_length_m':covered})
        sites.append({'id':s['id'],'edge_xz':edge_xz(s),'source_common_wet_interval':s['visual_common_wet_interval'],
          'context_radius_m':12,'reference_context':near,'window':local_window(s,data,parts)})
    return {'catalog':rows,'reference_graph_before_border':graph,'sites':sites,
      'profile_keys_in_file':sorted(data['profiles']),
      'scope':'RAW_V10_DESIGN_BEFORE_BORDER_AND_LATER_DELTAS; LOCAL_SOURCE_PROJECTION_ONLY',
      'receptors_assigned':False,'native_acceptance':False,'global_current_topology_complete':False,'map_repaired':False}

if __name__=='__main__':
    out=Path(sys.argv[1]);out.mkdir(exist_ok=False);(out/'backup').mkdir()
    pins,data=load(out/'backup');value=analyze(data);value['inputs']=pins;unchanged(pins)
    dump(out/'reference.json',value)
    print(json.dumps({'features':len(value['catalog']),'parts':sum(len(x['parts']) for x in value['catalog']),'sites':len(value['sites'])}))
