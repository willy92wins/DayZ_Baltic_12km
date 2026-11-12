from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import *
from paint import Recipe,Images,measure_paint,adjudicate
from geometry import consume

def main(out,dest):
    start=time.monotonic();inputs=Inputs();inputs.backup_ok(out);data=inputs.data();doc=read(out/'product.json')
    need(doc['status']=='PRODUCED_NOT_CONSUMED' and doc['schema']=='baltic-paint-cap-v1' and doc['limits']==LIMITS and doc['pins']==list(inputs.pins.values()),'DOCUMENT')
    need(len(doc['paint'])==len(doc['caps'])==4,'CAP_COUNT');recipe=Recipe(data,True);images=Images(inputs,True);results=[];pixelstats=[]
    need(json.loads(json.dumps(images.stats))==doc['paa_compression'],'PAA_COMPRESSION')
    overlay,image_proof=adjudicate(images,doc['paint'])
    for cap,paint,product in zip(data['caps'],doc['paint'],doc['caps']):
        expected=measure_paint(recipe,images,cap);need(paint==expected,'PAINT_RECONSTRUCTION')
        r=consume(cap,data['h'],data['field'],paint,product,overlay[cap['id']]);r['before_after']=cap['delta'];results.append(r);pixelstats.append({'id':cap['id'],'pixels':len(paint['pixels']),'recipe_class_counts':{str(k):sum(r[-1]==k for r in paint['pixels']) for k in (0,1,2)},'removed_by_regen':sum(r[2] and not r[3] for r in paint['pixels']),'overlap_disagreements_among_pinned_tiles':sum(r[8] for r in paint['pixels'])})
        print(json.dumps({'cap':cap['id'],'status':'CAP_CONSUMED'}),flush=True)
    cells={(r['key'][3],r['key'][4]) for cap in doc['caps'] for r in cap['records']};warp=[]
    for r,c in cells:
        f=data['field'][r,c]
        if np.isfinite(f).all():warp.append(abs(float(f[0]+f[3]-f[1]-f[2])))
    inputs.verify();result={'status':'SOURCE_PAINT_FOOTPRINT_AND_CAP_CONTACTS_MEASURED','product_sha256':sha(out/'product.json'),'caps':results,'pixel_windows':pixelstats,'mask_image_proof':image_proof,'paa_compression':images.stats,'field_max_corner_coplanarity_residual_m':max(warp,default=0),'area_semantics':'Sum of projected XZ face areas, not 3D area or a union of folded/overlapping triangles.','limits':LIMITS+['Mask colors shared by paint and other soils are ambiguous even when recipe labels agree.','Water field is interpolated on SOURCE NW-SE triangles; corner coplanarity residual is reported, not assumed zero.'],'seconds':time.monotonic()-start};dump(dest,result);print(json.dumps(result),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))
