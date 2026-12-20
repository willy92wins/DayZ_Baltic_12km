from seccion import *
def writeview(a,name):
 out={}
 for k,t in a.items():
  b=t[close(t,1428,1154,10)]
  out[k]=b.round(6).reshape(-1).tolist()
 (D/(name+'.json')).write_text(json.dumps(out,separators=(',',':')),'utf-8')
if __name__=='__main__':writeview(scene(),'inicio')
