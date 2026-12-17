sc.render.engine='BLENDER_EEVEE_NEXT'
sc.eevee.taa_render_samples=int(os.environ.get('SAMPLES','8'))
sc.render.resolution_percentage=int(os.environ.get('SIZE',100))
sc.render.image_settings.compression=7
sc.view_settings.view_transform='Khronos PBR Neutral'
sc.view_settings.exposure=.03
def node(nt,k,x,y):
 o=nt.nodes.new('ShaderNode'+k);o.location=(x,y);return o
def connect(nt,source,output,dest,input):nt.links.new(source.outputs[output],dest.inputs[input])
def ramp(nt,source,out,start,stop,c1,c2,x=0,y=0):
 r=node(nt,'ValToRGB',x,y);r.color_ramp.elements[0].position=start;r.color_ramp.elements[0].color=c1;r.color_ramp.elements[1].position=stop;r.color_ramp.elements[1].color=c2
 connect(nt,source,out,r,0);return r
def mul(c,x):return tuple(v*x for v in c[:3])+(1,)
def material(c,kind):
 m=b.data.materials.new(kind);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=c;bs.inputs['Roughness'].default_value=.61;bs.inputs['Specular IOR Level'].default_value=.24
 if kind in ['wood','plank','cloth','rock','water','brass','ice','paint']:
  tc=node(nt,'TexCoord',-1330,0);vm=node(nt,'VectorMath',-1120,0);vm.operation='MULTIPLY'
  vm.inputs[1].default_value={'wood':(2,18,26),'plank':(38,7,2),'water':(.95,4,1),'ice':(7,7,7),'rock':(4,4,4),'paint':(9,9,9),'cloth':(48,48,48),'brass':(8,8,8)}[kind]
  connect(nt,tc,'Generated' if kind in ('wood','plank','ice') else 'Object',vm,0)
  noise=node(nt,'TexNoise',-895,0);noise.inputs['Scale'].default_value=2.3;noise.inputs['Detail'].default_value=3;noise.inputs['Roughness'].default_value=.63
  connect(nt,vm,0,noise,0)
  r=ramp(nt,noise,'Fac',.27,.73,mul(c,.39 if kind in ['wood','plank','water','ice'] else .67),mul(c,1.32),-645,0)
  connect(nt,r,0,bs,'Base Color')
  bump=node(nt,'Bump',-581,-290);connect(nt,noise,'Fac',bump,'Height');bump.inputs['Distance'].default_value=.037 if kind=='water' else .007;bump.inputs['Strength'].default_value=.4 if kind=='water' else .23
  connect(nt,bump,0,bs,'Normal')
 if kind in ('water','brass','ice'):
  bs.inputs['Metallic'].default_value=.55 if kind=='brass' else .19;bs.inputs['Roughness'].default_value=.33;bs.inputs['Coat Weight'].default_value=.18
 if kind=='actor':
  lw=node(nt,'LayerWeight',-920,0);r=ramp(nt,lw,'Facing',.61,.69,c,rgb('241732'),-640,0)
  connect(nt,r,0,bs,'Base Color');connect(nt,r,0,bs,'Emission Color');bs.inputs['Emission Strength'].default_value=.21
  bs.inputs['Specular IOR Level'].default_value=.1
 if kind=='light':
  bs.inputs['Emission Color'].default_value=c;bs.inputs['Emission Strength'].default_value=4
 return m
def setup():
 global sky,key,rim
 mats={}
 for o in list(sc.objects):
  if o.type not in ('MESH','FONT','CURVE'): continue
  c=tuple(o.color);h=''.join('%02x'%round(v**(1/2.2)*255) for v in c[:3])
  kind='paint'
  if o.get('surface'):kind=o['surface']
  elif o.parent in (girl.body,boy.body,girl.head,boy.head,girl.mouth,boy.mouth) or h==ink:kind='actor'
  elif o.parent in blocks+chips:kind='ice'
  elif o.parent in (bell,coin) or h=='668294':kind='brass'
  elif o.parent in [base,front]+[g for pair in sides for g in pair]:kind='cloth'
  elif h==sea or o in (water,drop,puddle,trail):kind='water'
  elif h in [tan,wood,'bc6436','da8141','e19751','ecaa61']:kind='wood'
  elif h in ['0d7880','117075']:kind='plank'
  elif h in [milk,white]:kind='matte'
  if (c,kind) not in mats:mats[c,kind]=material(c,kind)
  m=mats[c,kind]
  if not o.data.materials:o.data.materials.append(m)
  o.material_slots[0].link='OBJECT';o.material_slots[0].material=m
 def light(name,typ,loc,target,energy,col,size):
  l=b.data.lights.new(name,typ);o=b.data.objects.new(name,l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(target)-V(loc)).to_track_quat('-Z','Y').to_euler();l.energy=energy;l.color=col
  if typ=='AREA':l.shape='DISK';l.size=size
  if typ=='SUN':l.angle=size
  return l
 key=light('Sun','SUN',(-7,-6,6),(0,0,0),3.65,(1,.82,.61),.15)
 rim=light('Harbour bounce','AREA',(2.3,2,4.6),(0,-.45,3),430,(1,.65,.37),3)
 light('Window','AREA',(-1,-4,4.4),(0,0,2.9),115,(.9,.93,1),4)
 sc.world.use_nodes=True;nt=sc.world.node_tree;bg=nt.nodes.get('Background');bg.inputs[0].default_value=(.41,.57,.89,1);bg.inputs[1].default_value=.43
 tc=node(nt,'TexCoord',-1300,390);sep=node(nt,'SeparateXYZ',-1120,390);connect(nt,tc,'Normal',sep,0)
 remap=node(nt,'MapRange',-916,399);remap.inputs['From Min'].default_value=-.62;remap.inputs['From Max'].default_value=.03;connect(nt,sep,2,remap,0)
 sky=ramp(nt,remap,0,.11,.93,(.014,.086,.57,1),(.41,.85,1.17,1),-690,380)
 vis=node(nt,'Background',-300,400);connect(nt,sky,0,vis,0)
 lp=node(nt,'LightPath',-325,-310);mix=node(nt,'MixShader',0,251);connect(nt,lp,0,mix,0);connect(nt,bg,0,mix,1);connect(nt,vis,0,mix,2);connect(nt,mix,0,nt.nodes.get('World Output'),0)
setup()
