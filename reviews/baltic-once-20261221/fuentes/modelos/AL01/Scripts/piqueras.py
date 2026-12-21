"""Check visible entrance recesses against compiled triangles in hive-local axes."""
import math,numpy as np
def mouth_depths(triangles):
    report=[]
    for x,z,d,a in [(-2.87,.012,.59,-.015),(-2.01,-.015,.65,.018),(-1.15,.016,.60,-.027),(1.15,-.014,.65,.021),(2.02,.024,.595,-.031)]:
        dx=triangles[:,:,0]-x;dz=triangles[:,:,2]-z
        u=dx*math.cos(a)+dz*math.sin(a);v=triangles[:,:,1];depth=-dx*math.sin(a)+dz*math.cos(a)+d/2
        du,dv,dd=[ar[:,1:]-ar[:,:1] for ar in (u,v,depth)]
        det=du[:,0]*dv[:,1]-dv[:,0]*du[:,1]
        hits=[];rear_depth=[]
        for offset in (-.15,-.10,0,.10,.15):
            with np.errstate(divide='ignore',invalid='ignore'):
                s=((offset-u[:,0])*dv[:,1]-(.60-v[:,0])*du[:,1])/det
                t=(du[:,0]*(.60-v[:,0])-dv[:,0]*(offset-u[:,0]))/det
                hit=depth[:,0]+s*dd[:,0]+t*dd[:,1]
            mask=(np.abs(det)>1e-10)&(s>=-1e-5)&(t>=-1e-5)&(s+t<=1.00001)&(hit>=-.002)
            hits.append(round(float(hit[mask].min()),5))
            rear_depth.append(round(float(d-hit[mask].max()),5))
        assert min(hits[1:4])>.05 and max(abs(hits[0]),abs(hits[4]))<.002,(x,hits)
        assert max(abs(value) for value in rear_depth)<.002,(x,rear_depth)
        report.append(dict(cierre_posterior_m=rear_depth,x=x,z=z,cota_prueba=.60,retranqueos_m=hits))
    return report
