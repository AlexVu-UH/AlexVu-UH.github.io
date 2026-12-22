"""Blender scene of the rev 6.1 power board. Units: 1 = 1 mm."""
import bpy, json, math, os, sys, csv, numpy as np
from mathutils import Vector, Matrix
R='/home/claude/v5/'; b=json.load(open('/home/claude/v4-repo/tools/render/board.json'))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
def lin(c): return tuple(((v/255)/12.92 if v/255<=.04045 else ((v/255+.055)/1.055)**2.4) for v in c)+(1,)
def mat(n,rgb,rough=.5,metal=0,coat=0,bump=0,scale=8,spec=.5,sss=0,coatr=.08,var=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; p=t.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=lin(rgb); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal; p.inputs['Coat Weight'].default_value=coat; p.inputs['Coat Roughness'].default_value=coatr; p.inputs['Specular IOR Level'].default_value=spec
    if sss: p.inputs['Subsurface Weight'].default_value=sss; p.inputs['Subsurface Scale'].default_value=.6; p.inputs['Subsurface Radius'].default_value=(.4,1,.5)
    if bump or var:
        g=t.nodes.new('ShaderNodeTexCoord'); z=t.nodes.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=scale; z.inputs['Detail'].default_value=5; t.links.new(g.outputs['Object'],z.inputs['Vector'])
        if bump: u=t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=bump; u.inputs['Distance'].default_value=.05; t.links.new(z.outputs['Fac'],u.inputs['Height']); t.links.new(u.outputs['Normal'],p.inputs['Normal'])
        if var: r=t.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value=rough-var; r.inputs['To Max'].default_value=rough+var; t.links.new(z.outputs['Fac'],r.inputs['Value']); t.links.new(r.outputs['Result'],p.inputs['Roughness'])
    return m
M=dict(solder=mat('solder',(205,207,208),.24,1,bump=.10,scale=2.2,var=.09), tin=mat('tin',(196,197,196),.33,1,bump=.06,scale=6), lead=mat('lead',(188,189,188),.30,1),
 screw=mat('screw',(196,196,192),.28,1,bump=.05,scale=3), copper=mat('copper',(196,112,66),.30,1,bump=.05,scale=3,var=.06), fr4=mat('fr4',(190,178,118),.62,bump=.25,scale=9), ic=mat('ic',(27,28,30),.56,bump=.10,scale=26), ferrite=mat('ferrite',(38,39,41),.62,bump=.22,scale=11),
 capb=mat('capb',(142,108,78),.42,coat=.25,bump=.05,scale=14), capg=mat('capg',(168,142,112),.42,coat=.25,bump=.05,scale=14), alu=mat('alu',(226,224,214),.55), rtop=mat('rtop',(18,18,20),.32,coat=.4), band=mat('band',(196,196,190),.6), ink=mat('ink',(214,214,208),.7), green=mat('green',(34,138,72),.36,sss=.12,bump=.05,scale=5,spec=.45), dark=mat('dark',(20,40,28),.8))
def mesh(n,V,I,m,smooth=True,uv=False):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in V],[],[tuple(int(k) for k in i) for i in I]); me.update(); ob=bpy.data.objects.new(n,me); col.objects.link(ob); me.materials.append(m)
    if uv: L=me.uv_layers.new(); [setattr(L.data[l.index],'uv',((me.vertices[l.vertex_index].co.x+29.6)/59.2,(me.vertices[l.vertex_index].co.y+12.25)/24.5)) for l in me.loops]
    return ob
def smooth(ob,ang=35):
    import bmesh
    bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for f in bm.faces: f.smooth=True
    for e in bm.edges: e.smooth = len(e.link_faces)==2 and e.calc_face_angle(0)<math.radians(ang)
    bm.to_mesh(ob.data); bm.free()
# ---- parts
P=dict(C1='C1206',C2='C1206',C3='C0805',C4='C0805',C5='C0805',C6='C0805',C7='C0805',C8='C1210',C9='C1210',D1='DSMA',J1='TERM',J2='TERM',L1='L',R1='R0805',R2='R0805',R3='R0805',R4='R0805',R5='R0805',R6='R0805',U1='SOIC')
MARK=dict(R1='3323',R2='6802',R3='4992',R4='0',R5='1042',R6='2001')
def pick(part,ref,c,size):
    r=c[0]
    if abs(r-.645)<.01: return M['screw'] if part=='TERM' else M['lead'] if part=='SOIC' else M['tin']
    if abs(r-.119)<.01: return M['capg'] if ref in('C7',) else M['capb']
    if abs(r-.778)<.01: return M['alu']
    if abs(r-.007)<.002: return M['rtop']
    if abs(r-.435)<.01: return M['band'] if part=='DSMA' else M['ic']
    if abs(r-.095)<.01: return M['green']
    return M['ferrite'] if part=='L' else M['ic']
ZT=.07; parts=[]; pos={}
for q in csv.DictReader(open('/tmp/rel/Buck_rev6_release/assembly/Buck_rev6_pick_and_place.csv')): pos[q['Ref']]=(float(q['PosX'])-132.2,float(q['PosY'])+99.75,float(q['Rot']))
font=bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') else None
def text(s,size,parent,loc,rot=0,sx=1):
    cu=bpy.data.curves.new('t','FONT'); cu.body=s; cu.size=size; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=.004
    if font: cu.font=font
    o=bpy.data.objects.new('t',cu); col.objects.link(o); cu.materials.append(M['ink']); o.parent=parent; o.location=loc; o.rotation_euler=(0,0,rot); o.scale=(sx,1,1); return o
for ref,part in P.items():
    z=np.load(f'{R}parts/{part}.npz'); mt=json.load(open(f'{R}parts/{part}.json')); x,y,rot=pos[ref]; e=bpy.data.objects.new(ref,None); col.objects.link(e); e.location=(x,y,ZT); e.rotation_euler=(0,0,math.radians(rot)); parts.append(e)
    for j,q in enumerate(mt):
        o=mesh(ref+str(j),z[f'v{j}'],z[f'i{j}'],pick(part,ref,q['color'],q)); smooth(o); o.parent=e
        if part in('C0805','C1206','C1210','R0805','L','TERM','DSMA') : bv=o.modifiers.new('b','BEVEL'); bv.width=.035 if part!='TERM' else .09; bv.segments=2; bv.limit_method='ANGLE'; bv.angle_limit=math.radians(50); bv.harden_normals=False
    if ref in MARK: text(MARK[ref],.62,e,(0,0,.462),0,.8)
text_u=[o for o in parts if o.name=='U1'][0]; text('54331',.92,text_u,(.05,-.1,1.757),math.pi/2); text('TI 25A',.55,text_u,(1.05,-.1,1.757),math.pi/2)
d=[o for o in parts if o.name=='D1'][0]; text('B340A',.72,d,(.45,0,2.232),math.pi/2)
l=[o for o in parts if o.name=='L1'][0]; text('120',2.3,l,(0,0,6.01))
# ---- solder: a concave fillet from each part's metal end down to the edge of its pad
END=dict(C0805=(1.0,.62,.75),C1206=(1.6,.8,.95),C1210=(1.6,1.25,1.15),R0805=(1.0,.6,.4),DSMA=(2.5,.75,.6),L=(6.0,2.5,.35),SOIC=(3.0,.2,.22))
for ref,part in P.items():
    if part=='TERM': continue
    ex,ey,Hh=END[part]; x0,y0,rot=pos[ref]; a=math.radians(rot); ca,sa=math.cos(a),math.sin(a); e=[o for o in parts if o.name==ref][0]
    for pd in b['parts'][ref]:
        dx,dy=pd['x']-x0,pd['y']-y0; lx,ly=dx*ca+dy*sa,-dx*sa+dy*ca; w,h=(pd['w'],pd['h']) if abs(sa)<.5 else (pd['h'],pd['w']); s=1 if lx>0 else -1; yc=ly if part=='SOIC' else 0
        n=26; V=[]; mx=max(lx*s+w/2-ex,.12); my=max(h/2-ey,.1)
        inner=ex-(.42 if part!='SOIC' else .75)
        for i in range(n+1):
            for j in range(n+1):
                px=lx-w/2+w*i/n; py=ly-h/2+h*j/n; ox=px*s; qx=max(0,ox-ex)/mx if ox>ex else max(0,inner-ox)/max(.15,inner-(lx*s-w/2)); qy=max(0,abs(py-yc)-ey)/my; t=min(1,math.hypot(qx,qy)); edge=max(0,min(1,min(w/2-abs(px-lx),h/2-abs(py-ly))/.12))
                V.append((px,py,-.035+(.035+.05*min(1,edge)**.5)+Hh*(1-t)**2.1*min(1,edge*1.3)))
        I=[(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1) for i in range(n) for j in range(n)]; o=mesh('s',V,I,M['solder']); [setattr(f,'use_smooth',True) for f in o.data.polygons]; o.parent=e; o['solder']=1
# ---- board layers, cut from the real outlines
def layer(n,polys,z,t,m,uv=False):
    obs=[]; cu=bpy.data.curves.new(n,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=t/2
    for p in polys:
        for r in (p if isinstance(p[0],list) else [p]):
            s=cu.splines.new('POLY'); q=[(r[i]/100,r[i+1]/100) for i in range(0,len(r),2)]; s.points.add(len(q)-1); s.use_cyclic_u=True; [setattr(s.points[i],'co',(a,c,0,1)) for i,(a,c) in enumerate(q)]
    o=bpy.data.objects.new(n,cu); col.objects.link(o); me=bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o); o=bpy.data.objects.new(n,me); col.objects.link(o); me.materials.clear(); me.materials.append(m); o.location.z=z
    if uv: L=me.uv_layers.new(name='uv'); [setattr(L.data[l.index],'uv',((me.vertices[l.vertex_index].co.x+29.6)/59.2,(me.vertices[l.vertex_index].co.y+12.25)/24.5)) for l in me.loops]
    return o
def maskmat(n):
    m=mat('mask'+n,(15,96,52),.30,coat=.4,coatr=.09); t=m.node_tree; p=t.nodes['Principled BSDF']; u=t.nodes.new('ShaderNodeUVMap'); u.uv_map='uv'
    def img(f,nc): i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(R+n+f); i.interpolation='Cubic'; i.image.colorspace_settings.name='Non-Color' if nc else 'sRGB'; t.links.new(u.outputs['UV'],i.inputs['Vector']); return i
    A,Hm,S=img('_a.png',0),img('_h.png',1),img('_s.png',1); t.links.new(A.outputs['Color'],p.inputs['Base Color']); bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.55; bu.inputs['Distance'].default_value=.09; t.links.new(Hm.outputs['Color'],bu.inputs['Height']); t.links.new(bu.outputs['Normal'],p.inputs['Normal']); t.links.new(bu.outputs['Normal'],p.inputs['Coat Normal'])
    r=t.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value=.27; r.inputs['To Max'].default_value=.62; t.links.new(S.outputs['Color'],r.inputs['Value']); t.links.new(r.outputs['Result'],p.inputs['Roughness']); q=t.nodes.new('ShaderNodeMapRange'); q.inputs['To Min'].default_value=.38; q.inputs['To Max'].default_value=.05; t.links.new(S.outputs['Color'],q.inputs['Value']); t.links.new(q.outputs['Result'],p.inputs['Coat Weight']); return m
allp=lambda d:[p for v in d.values() for p in v] if isinstance(d,dict) else d
mask=layer('mask',b['mask'],.055,.03,maskmat('top'),True); bmask=layer('bmask',b['bmask'],-1.655,.03,maskmat('bot'),True)
cop=layer('copper',allp(b['top']),.02,.04,M['copper']); bcop=layer('bcopper',allp(b['bottom']),-1.62,.04,M['copper']); core=layer('core',b['core'],-.8,1.6,M['fr4'])
pads=[]                                       # tinned finish where the mask is open
for q in b['pads']:
    o=layer('pad',[q if not isinstance(q,dict) else q['poly']],.046,.012,M['solder']); o.scale=(.985,.985,1) if False else (1,1,1); pads.append(o)
# ---- light and camera
def area(n,loc,size,power,color=(1,1,1),sy=None):
    l=bpy.data.lights.new(n,'AREA'); l.size=size; l.shape='RECTANGLE'; l.size_y=sy or size; l.energy=power; l.color=color; o=bpy.data.objects.new(n,l); col.objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,0,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
rig=bpy.data.objects.new('rig',None); col.objects.link(rig)
for o in (area('key',(-70,-40,110),60,92000,(1,.985,.96)),area('rim',(30,130,120),170,60000,(.93,.96,1),60),area('fill',(110,-60,50),90,26000,(.95,.97,1)),area('top',(0,0,150),150,30000)): o.parent=rig
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.86,.9,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.42
fl=mesh('floor',[(-400,-400,0),(400,-400,0),(400,400,0),(-400,400,0)],[(0,1,2,3)],mat('floor',(235,238,243),.9)); fl.location.z=-1.68; fl.is_shadow_catcher=True
cam=bpy.data.cameras.new('c'); cam.lens=95; cam.sensor_width=36; co=bpy.data.objects.new('cam',cam); col.objects.link(co); sc.camera=co
def look(az,el,dist,target=(0,0,1)):
    a,e=math.radians(az),math.radians(el); t=Vector(target); co.location=t+Vector((dist*math.cos(e)*math.sin(a),-dist*math.cos(e)*math.cos(a),dist*math.sin(e))); co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler(); rig.rotation_euler=(0,0,a)
def apart(k):
    s=k*k*(3-2*k); g=7.2*s; Z=dict(parts=2.55*g,mask=1.3*g,cop=.5*g,core=-.35*g,bcop=-1.05*g,bmask=-1.75*g); mid=(Z['parts']+Z['bmask'])/2*.92
    for e in parts:
        e.location.z=ZT+Z['parts']
    for o in col.objects:
        if o.get('solder'): o.hide_render=k>.02
    mask.location.z=.055+Z['mask']; cop.location.z=.02+Z['cop']; core.location.z=-.8+Z['core']; bcop.location.z=-1.62+Z['bcop']; bmask.location.z=-1.655+Z['bmask']
    for o in pads: o.location.z=.046+Z['cop']
    fl.location.z=-1.68+Z['bmask']-.02; return mid
sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=7; c.diffuse_bounces=3; c.glossy_bounces=4; c.transmission_bounces=2; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; c.use_adaptive_sampling=True; c.adaptive_threshold=.02
sc.render.film_transparent=True; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=0; sc.render.threads_mode='AUTO'; sc.render.use_persistent_data=True
def shot(f,wd,ht,spp): sc.render.resolution_x=wd; sc.render.resolution_y=ht; sc.render.resolution_percentage=100; c.samples=spp; sc.render.filepath=f; bpy.ops.render.render(write_still=True)
