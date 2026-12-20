from vanos import *
def juncos(root):
 good=read(D/'roll1/plantas.json')
 prev=grupo()
 out={}
 preparo(root)
 for i in conservar_original:
  s=prev[i];m=py.P3D(io.BytesIO(arch(s,True).read_bytes()))
  cnt=clumps(i,s,m,good[str(i)])
  if not cnt:continue
  # Tonos secos y grupos pequeños, solo en cotas emergidas. La geometría física queda idéntica.
  print(i,cnt)
  out[i]=save_model(root,i,m,matas=cnt)
 finish(root,out)
if __name__=='__main__':juncos(D/sys.argv[1])
