from orden import *
def paseo(m):
 # Bordillo, encintado, portal. La coordenada de trazado se toma de la cornisa frontal.
 for serie,patron in [('Ma',[2,10,10,10,10,5,2]),('Mb',[2,10,10,10,2]),('Mc',[2,10,10,10,10,2]),('Md',[2,10,10,1,1,1,2]),('Me',[2,10,10,5,2])]:
  sol=[o for o in m.lista()if o.serie==serie]
  f=sol[0]
  izq,der=f.a_local(f.p)[0]-f.w/2,f.a_local(sol[-1].p)[0]+sol[-1].w/2
  # El remate toca el módulo central por su canto recto sin pisarse.
  largo=sum(patron)
  d=(der+izq-largo)*.5-(.88 if serie=='Md'else 0.)
  for i,t in enumerate(patron):
   k='sidewalk1_end'if t==2 else 'sidewalk1_'+str(t)+'m'
   x,z=f.rel(d+t*.5,-f.l/2-1.42)
   p=Pieza(serie+'p'+str(i),k,x,z,f.a-90.+(180 if i==0 else 0),'calle',serie)
   m.insertar(p)
   d+=t
def moskovski(m):
 paseo(m)
 # Mobiliario sobre el paseo entre las calles, no delante de las puertas.
 for j,(k,x,z,a)in enumerate([
 ('bench1',8727.6,10005.,164),('bench1',8731.,10016.,-16),
 ('bench2',8737.3,10035.,161),('bench3',8740.5,10046.3,72),
 ('bench1',8751.7,10080.,74),('bench1',8753.6,10083.6,62),
 ('bench2',8739.,10101.,-18),('bench1',8760.6,10104.3,150),
 ('bench3',8758.6,10107.6,150),('bench2',8708.1,10156.3,176),
 ('advertcolumn',8729.,10031.,12),('noticeboard1',8752.4,10101.7,171),
 ('postbox1',8712.,10021.,57),('well_pump_yellow',8723.8,10108.,-57),
 ('table_camp',8749.,10064.,76),('bench3',8750.,10063.75,76),('bench3',8748.,10064.25,256)]):
  m.marca('M-c'+str(j),k,x,z,a,r=2.2 if j<14 else .55)
 # El patio occidental se reconoce por el juego infantil, con una salida a la calle del reloj.
 for j,(k,x,z,a) in enumerate([
 ('sandbox',8730.,10104.3,26),('carousel_small',8735.2,10105.9,113),('seesaw',8731.3,10109.,-23),
 ('bench2',8724.9,10104.,-70),('bench2',8738.8,10107.,109)]):
  m.marca('M-j'+str(j),k,x,z,a,r=2.4)
 for j,(x,z,a) in enumerate([
 (8726,9997.2,73),(8735.,10026.,73),(8741,10046.,73),(8750,10072,71),
 (8759.6,10087.4,71),(8746.,10127.,160),(8708.2,10108.7,44),(8723.1,10087.2,48),
 (8680.5,10003.,-54.),(8713.,10033.2,-54.),(8677.7,10004.,126),
 (8695.,10134.,180),(8696.,10168.,180),(8766.,10004.7,-88)]):
  k='lamp_city2'if j<4 else 'lamp_city1'
  m.colocar('M-l'+str(j),k,x,z,a,radio=3.0)
 for j,(x,z,a)in enumerate([(8798.,10068.,-12.),(8803.,10095.,-12.),(8780.3,10050.2,164.)]):
  m.colocar('M-r'+str(j),'lamp_rail',x,z,a,radio=3.)
 for j,(k,x,z,a)in enumerate([
 ('garbage_bin',8746.4,10059,76),('garbage_bin',8750.9,10098.3,7),
 ('garbage_bin',8757.4,10103.3,30),('garbage_bin',8673,9997.3,36),
 ('garbage_container',8724.2,10124.,69),('garbage_container_glass',8724.6,10126.,76),
 ('garbage_container_plastic',8706.,10024.9,-51.),('garbage_container',8704.6,10023.6,-53),
 ('garbage_container',8769.1,10048,72),('garbage_container_paper',8769.6,10050,70),
 ('misc_pallets2',8705.4,9989.2,36),('misc_tirepile',8708.,9990.,151),('misc_pallet',8741,10142.,56),
 ('misc_boxwooden',8802.2,10087.,53),('misc_pallets3',8804.,10082.,45),('misc_tirepile',8799.,10084.,55),
 ('wreck_sed01_aban1_wine',8711.,9999.,135.),('wreck_hb02_aban2_blue',8755.,10016.1,-44.),
 ('wreck_sed02_aban1_grey',8712.,10161.,24),('wreck_hb01_aban1_white',8766.,10081.,-21.),
 ('power_transformer_build',8701.8,10061.7,85)]):
  m.colocar('M-a'+str(j),k,x,z,a,'anexo' if 'transformer'in k else'detalle',radio=3.6)
def begunitsy(m):
 # Frente cívico. El centro reserva la línea de visión cuando se llega desde el sur.
 for i,(k,x,z,a) in enumerate([
 ('well_pump_blue',5703.7,8116.5,92),('bench1',5706.1,8118.9,191.),
 ('noticeboard2',5700.5,8117.8,189),('postbox1',5715.,8103.7,6),
 ('bench2',5715.4,8119.2,187),('bench3',5699.3,8112.,92),
 ('table_camp',5684.6,8116.5,17),('bench3',5684.3,8117.4,196),('bench3',5684.9,8115.6,16)]):
  m.marca('B-c'+str(i),k,x,z,a,r=1.65 if i<6 else .55)
 for i,(k,x,z,a) in enumerate([
 ('busstop_village_sign',5714.9,8104.6,-1.),('garbage_bin',5708.,8102.4,8),
 ('garbage_container',5685.1,8123.6,22),('misc_pallets2',5686.,8126.,51),
 ('misc_pallets1',5687.3,8127.2,8),('wreck_offroad02_aban2',5692.4,8109.,-74),
 ('wreck_truck01_aban1_green',5569.,8068.,13),('misc_through_trailer',5585.2,8079.,-37),
 ('misc_haybale',5560.,8078.,27),('misc_haybale',5562.,8078.7,25),('misc_haybale_decayed',5564.,8078.8,97),
 ('misc_haystack',5564.,8099.,-14),('misc_haystack',5557.7,8094.,27.),
 ('misc_haystack',5599.,8094.,58),('misc_haystack',5602.,8097.6,-14),('misc_haybale',5611.5,8091.,49),
 ('misc_haybale',5616.,8090.,26),('misc_haybale_decayed',5623.,8090.,18),
 ('lamp_city1',5711.,8103.6,266.),('lamp_city1',5698.,8113.5,78)]):
  m.colocar('B-a'+str(i),k,x,z,a,radio=2.5)
def puerto(m):
 # La varada es de tierra. No se prolongan colisiones al canal.
 for i,(k,x,z,a) in enumerate([
 ('boat_small1',3002.3,8599.4,29.),('boat_small3',3009.5,8606.,59.),('boat_small2',3001.5,8595.,138.),
 ('boat_small2',3052.5,8616.6,120.),
 ('misc_pallet',3008.,8599.,85),('misc_tirepile',3004.8,8594.,145),('misc_pallets1',2991.,8589.,17),
 ('misc_boxwooden',2992.4,8587.,12),('misc_boxwooden',3000.7,8592.1,-40),('misc_pallets3',2999.,8589.3,93),
 ('misc_tirepile',3002.,8587.1,19),('misc_boardspack2',2993.3,8591.,94),
 ('misc_bench3',3046.,8604.4,151),('misc_bench1',3020.3,8611.4,39),
 ('misc_noticeboard1',3050.5,8574.3,46),('misc_well_pump_blue',3064.4,8556.2,38),
 ('misc_bench2',2966.,8536.1,24.),('misc_bench1',2987.5,8542.4,5.),
 ('lamp_rail',2986.,8532.,66.),('lamp_rail',2964.,8532.6,81.),
 ('lamp_rail',3036.5,8549.,118.),('lamp_city1',3066.1,8576.1,27.),
 ('misc_noticeboard1',2986.1,8538.3,51),('garbage_bin',2985.8,8540.4,82.),
 ('garbage_bin',3090.,8556.9,-51.),('garbage_container',3071.,8545.1,32.),
 ('misc_table_camp',3094.,8549.,9.),('misc_bench3',3093.8,8550.1,189.),('misc_bench3',3094.2,8547.9,9.),
 ('wreck_hb02_aban1_red',3098.,8552.,-7.),('wreck_caravan_mrust',3108.,8580.,-23),
 ('misc_tirepile',3026.,8536.,17),('misc_pallets2',3015.,8533.,47.),
 ('misc_through_trailer',3041.,8546.,-68),('misc_woodpile1',3066.,8596.,-59),
 ('misc_woodblock',3067.,8595.,-82)]):
  m.colocar('U-a'+str(i),k,x,z,a,uso='barca' if k.startswith('boat_')else 'detalle',radio=3.25 if i not in (26,27,28) else .55)
 # Patio de madera, paquetes por tipo y circulación central. Las caras abiertas miran a la calle.
 for i,(k,x,z,a)in enumerate([
 ('container_1aoh',3185.7,8808.5,-4.),('container_1d',3186.5,8815.2,-4.),
 ('container_2c',3186.5,8822.2,-2.),('container_1mo',3162.9,8785.9,93.),
 ('misc_timbers1',3171.7,8796.5,-1.),('misc_timbers3',3171.4,8803.3,-4.),
 ('misc_timbers4',3172.,8810.4,1.),('misc_timbers2',3172.,8817.1,-3.),
 ('misc_timbers_log2',3174.3,8808.,-5.),('misc_timbers_log1',3174.9,8809.,0),
 ('misc_timbers_log4',3174.8,8815.,1.),('misc_timbers_log2',3174.2,8817.,-4.),
 ('misc_boardspack1',3185.5,8779.1,-2.),('misc_boardspack1',3185.4,8775.5,-2.),
 ('misc_boardspack2',3187.4,8776.,-2.),('misc_boardspack2',3187.1,8772.7,1.),
 ('misc_pallets1',3189.4,8764.8,35.),('misc_pallets2',3189.6,8762.6,27.),
 ('misc_pallets3',3190.7,8758.,3.),('misc_pallet',3188.4,8760.5,-18.),
 ('misc_tirepile_group',3158.,8760.9,80.),('misc_coil',3168.,8776.,137),
 ('misc_boxwooden',3166.4,8771.6,27.),('misc_pallets2',3165.7,8773.0,23.),
 ('misc_tirepile',3171.3,8758.,31.),('garbage_container',3168.1,8747.3,77),
 ('misc_postbox2',3172.1,8755.1,84.),('lamp_ind',3173.4,8749.6,163.),
 ('lamp_ind',3186.1,8793.,-4.),('lamp_ind',3183.9,8761.,-5.),
 ('lamp_ind',3171.2,8786.,174.),('wreck_truck01_aban2_orange',3170.4,8765.,-13),
 ('wreck_sed02_aban2_red',3186.1,8752.4,103),('misc_toilet_mobile',3161.7,8752.,31.),
 ('misc_tirepile',3170.1,8769.1,274),('misc_concretepanels',3208.,8775.,4.)]):
  m.colocar('P-a'+str(i),k,x,z,a,uso='carga' if i<=19 or i==35 else 'detalle',radio=2.8)
def inicial():
 m=Orden()
 moskovski(m);begunitsy(m);puerto(m)
 return m
if __name__=='__main__':
 m=inicial();reporte(m);solapes(edificios())
 for j in 'MBUP':dibujo(j,m.lista(),4,ref='paso')
