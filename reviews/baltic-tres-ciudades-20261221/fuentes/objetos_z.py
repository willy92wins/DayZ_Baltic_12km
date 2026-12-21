from parcelas_z import *
DD=Path('E:/codex-tmp/baltic-poblamiento-1712/taller/datos')
ct=read(DD/'modelos.json')
nombres=["misc_bench1","misc_bench2","misc_bench3","misc_bench4","misc_bench5","misc_table_camp","misc_woodtable_outdoor","misc_table_camp_small","misc_boxwooden","misc_doghouse","misc_well","misc_well_pump_blue","misc_well_pump_yellow","misc_postbox1","misc_postbox2","misc_noticeboard1","misc_noticeboard2","misc_advertcolumn","lamp_city1","lamp_city2","lamp_city3","lamp_ind","power_pole_wood1","misc_seesaw","misc_sandbox","city_stand_fastfood","city_stand_news1","city_stand_news2","city_stand_grocery","garage_small","busstop_village","busstop_village_sign","busstop_city","sign_parking","sign_speed20","misc_pallets1","misc_pallets2","misc_pallets3","misc_pallet","misc_hutch","misc_greenhouse","misc_chickencoop","misc_woodblock","misc_woodpile1","misc_woodreserve","misc_toilet_dry","misc_timbers1","misc_timbers4","misc_boardspack1","misc_boardspack2","misc_tirepile","misc_tirepile_group","garbage_container","garbage_container_glass","garbage_container_paper","garbage_bin","garbage_pile2","garbage_pile3","wall_fenr_3","wall_fenr_pole","wall_stone","wall_stoned","wall_cbrk_5","wall_cbrk_5_d","wall_cbrk_end","wall_cgrylow_5","wall_cgrylow_end1","wall_cgrylow_end2","wall_wood2_5","wall_wood2_5_d","wall_woodvil_4","wall_woodvil_4_2","wall_wood3_4","wall_woodf_5","wall_tin_4","wall_tin_4_2","wall_fen1_5","wall_fen1_5_hole","wall_vilvar2_4","wall_vilvar2_4_d","wall_vilvar2_4_end","wall_wood1d_5","wall_wood1d_5_2","wreck_sed01_aban2_wine","wreck_sed01_aban2_white","wreck_hb01_aban2_white","wreck_hb02_aban1_black","wreck_offroad02_aban1","wreck_truck01_aban2_blue","wreck_truck01_aban1_orange","wreck_caravan_wbrown","container_1aoh","shed_closed","shed_w1","shed_w2","shed_w3","shed_w4","shed_w5","shed_w6","shed_m1","shed_m2","shed_m3","shed_m4","shed_open_small","shed_open_sideroof","workshop_box","sidewalk1_1m","sidewalk1_5m","sidewalk1_10m","sidewalk2_5m","sidewalk3_wide_4m","sidewalk3_narrow_4m"]
def catalogar():
 cat={}
 for n in nombres:
  if n not in ct:print('NO',n);continue
  d=ct[n];f=forma(d['path']);assert f.sha==d['sha']
  a,b=f.aabb();c=.5*(a+b);c[1]=0.
  pr=f.v['V']-c
  # Conservar los pies reales de cada pieza, incluida la parte hincada en la tierra.
  umbral=max(a[1]+.06,min(.2,a[1]+.24))
  suelo=pr[pr[:,1]<umbral]
  ap=sh.convex_hull(sh.multipoints(suelo[:,::2])).simplify(.05)
  visual=np.vstack([f.v[u]for u in ('G','V')if u in f.v])-c
  forma0=sh.convex_hull(sh.multipoints(visual[:,::2])).simplify(.009)
  v1=pr[pr[:,1]<a[1]+.082];v1=np.unique(np.round(v1,3),axis=0)
  pt=np.array(d['puntos']) if len(d['puntos'])else None
  if len(v1)>54:
   v1=v1[np.unique(np.argmin(np.linalg.norm(v1[:,None,::2]-sh.get_coordinates(ap)[None,:,:],axis=2),axis=0))]
  puertas=[(np.mean([l,h],0)-c).round(2).tolist()for nn,(l,h)in d['puertas']if nn.startswith('doors')and l[1]<.85 and h[1]>1.35]
  cat[n]=dict(n=n,path=d['path'],sha=d['sha'],cen=c,c=f.c,bb=b-a,base=a[1],h=b[1],pie=v1,pol=sh.get_coordinates(forma0)[:-1],salidas=puertas,prop=f.pr,icono=f.icon)
  print(n,','.join(str(q)for q in (b-a).round(1)),round(a[1],2),''.join(f.v),f.icon,' '.join('%.1f,%.1f'%(x,z)for x,y,z in puertas[:3]),flush=True)
 save(T/'datos/objetos.json',cat)
if __name__=='__main__':catalogar()
