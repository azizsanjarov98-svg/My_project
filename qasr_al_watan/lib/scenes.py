import bpy, math, importlib, time, os; from mathutils import Vector
import mats as MT
CAMS={ # имя: (позиция, цель, фокус мм, сдвиг y)
 'ext':dict(front=((0,-88,1.7),(0,0,1.7),27,.20),hero=((-52,-62,2.2),(6,20,2.2),24,.17),portal=((-17,-31,1.7),(1.5,6,1.7),20,.28),aerial=((-150,-250,95),(4,5,16),30,0),aerial2=((120,-150,62),(0,30,14),28,0),night=((0,-76,1.6),(0,0,1.6),25,.19),arcade=((45.2,17.5,1.7),(90,17.1,1.9),28,.08)),
 'hall':dict(main=((0,-25.5,2.4),(0,10,2.4),15,.15),up=((0,-9,1.5),(0,2,24),14,0),diag=((-11,-21,1.8),(12,14,1.8),15,.17),detail=((-9,-7,2),(-21,8,8),28,0)),
 'collab':dict(main=((0,-18.9,3.3),(0,10,3.3),16.5,.10),up=((3,-9,1.6),(0,1,15),15,0),table=((-11.5,-9.5,2.0),(6,8,2.6),24,.05)),
 'library':dict(main=((0,-10.9,2.2),(0,6,2.2),15.5,.13),up=((0,-5,1.4),(0,3,12),15,0),desk=((-5.5,-6.5,1.6),(2,5,2.4),26,.04)),
}
def camera(sc,name):
    for n,(p,t,f,sh) in CAMS[sc].items():
        c=bpy.data.cameras.new(n); c.lens=f; c.shift_y=sh; c.clip_end=2000000; c.clip_start=.05; o=bpy.data.objects.new('Камера_'+n,c); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o)
        if n==name: bpy.context.scene.camera=o
def light(k,name,loc,e,col=(1,.8,.55),size=.3,rot=None,sy=None,spot=None):
    l=bpy.data.lights.new(name,k); l.energy=e; l.color=col
    if k=='AREA':
        l.size=size
        if sy: l.shape='RECTANGLE'; l.size_y=sy
    elif k!='SUN': l.shadow_soft_size=size
    if spot: l.spot_size=spot; l.spot_blend=.7
    o=bpy.data.objects.new(name,l); o.location=loc
    if rot: o.rotation_euler=rot
    bpy.context.scene.collection.objects.link(o); return o
def world(day=True,strength=1,elev=17,rot=0,flat=None):
    w=bpy.data.worlds.new('Небо'); bpy.context.scene.world=w; w.use_nodes=True; n=w.node_tree.nodes; bg=n['Background']
    if flat: bg.inputs[0].default_value=(*flat,1); bg.inputs[1].default_value=strength; return
    if day:
        s=n.new('ShaderNodeTexSky'); s.sky_type='MULTIPLE_SCATTERING'; s.sun_elevation=math.radians(elev); s.sun_rotation=math.radians(rot); s.sun_disc=True; s.sun_size=math.radians(.8); s.altitude=0; s.air_density=1; s.aerosol_density=.6; s.ozone_density=2.2; w.node_tree.links.new(s.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=strength
    else:
        tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); r=n.new('ShaderNodeValToRGB'); L=w.node_tree.links; L.new(tc.outputs['Generated'],sp.inputs[0]); L.new(sp.outputs[2],r.inputs[0]); L.new(r.outputs[0],bg.inputs[0]); e=r.color_ramp.elements; e[0].position=.0; e[0].color=(.075,.065,.17,1); e[1].position=.55; e[1].color=(.006,.007,.05,1); q=e.new(.16); q.color=(.022,.020,.11,1); bg.inputs[1].default_value=strength
PANO=dict(day=('ext',(0,-46,2.0)),night=('ext',(0,-36,2.0)),hall=('hall',(0,-3,2.1)),collab=('collab',(0,-7.2,2.0)),library=('library',(0,-1.2,1.8)))
def pano(name):
    c=bpy.data.cameras.new('pano'); c.type='PANO'; c.clip_end=2000000
    try: c.panorama_type='EQUIRECTANGULAR'
    except AttributeError: c.cycles.panorama_type='EQUIRECTANGULAR'
    o=bpy.data.objects.new('Панорама',c); o.location=PANO[name][1]; o.rotation_euler=(math.pi/2,0,0); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera=o
def make(a):
    t=time.time(); M=MT.library(); mod=importlib.import_module(dict(ext='exterior',hall='great_hall',collab='collaboration',library='library_hall')[a.scene]); mod.build(M); cam=a.cam if a.cam in CAMS[a.scene] else next(iter(CAMS[a.scene])); camera(a.scene,cam); s=bpy.context.scene; exp=0
    if a.scene=='ext':
        if a.night:
            for m in M.values():
                if 'haze_em' in m.node_tree.nodes: m.node_tree.nodes['haze_em'].inputs[1].default_value=.02
            world(False,1.3); exp=.35
            for i,(x,y,z,e,r) in enumerate(mod.LIGHTS): light('POINT',f'св{i}',(x,y,z),e,(1,.66,.34),r)
            def aim(name,p,q,e,cone,col=(1,.87,.70),size=.25):
                light('SPOT',name,p,e,col,size,(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler(),spot=math.radians(cone))
            for s_ in(-1,1):
                aim('прожектор портала',(s_*9,-13,.3),(s_*13,0,20),26000,62); aim('прожектор портала',(s_*23,-11,.3),(s_*17,0,24),26000,55)
                aim('угол портала',(s_*17,-1.9,16.6),(s_*16.5,0,27),5200,90,(1,.80,.52))
                aim('заливка',(s_*48,-62,10),(s_*4,0,21),26000,46,(1,.94,.86),1); aim('купол портала',(s_*34,-40,14),(0,10,40),34000,26,(.93,.97,1),.6)
                aim('купол 2',(s_*19,23.5,33),(0,45,42),16000,80,(1,.95,.86)); aim('купол 3',(s_*25,70,40),(0,95,52),30000,80,(1,.95,.86)); aim('башни',(s_*20,40,33),(s_*16,68,36),16000,90)
                for x in(15.5,20): aim('пилон',(s_*x,-6.2,1),(s_*x,-2.6,10),3800,80)
                for x in(25.5,31,47,55,63,71,79,87): aim('крыло',(s_*x,12.6,.3),(s_*x,20,13),5200,95)
                for x in(21,27,33,39,46,52,64,78,86): aim('ярус',(s_*x,17.6 if x>42 else 24,11 if x>42 else 20.9),(s_*x,20 if x>42 else 35,17 if x>42 else 26),1500,110,(1,.82,.56))
                for y in(-15,-5,5): aim('боковое крыло',(s_*83,y,.3),(s_*91,y,13),5200,95)
                aim('павильон',(s_*38.5,-3,.3),(s_*38.5,6,11),6500,80); aim('башня крыла',(s_*104,-46,.3),(s_*104,-34,15),22000,80)
                for x,y,z in((41.5,35.8,29),(27,53,33.5)): light('POINT','купол-м',(s_*x,y,z),900,(1,.72,.38),.3)
            aim('павильон центр',(0,-22,.3),(0,-13,8),5200,70)
            n=MT.mk('lit2',color=(1,.72,.4),emit=4,ecol=(1,.62,.28))
            for o in bpy.data.objects:
                if o.type=='MESH':
                    for sl in o.material_slots:
                        if sl.material and sl.material.name=='niche_lit': sl.material=n
        else:
            for k in('warm',): M[k].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=2
            if cam!='front': q=M['plaza'].node_tree.nodes['Principled BSDF'].inputs; q['Roughness'].default_value=.42; q['Coat Weight'].default_value=.05
            world(True,.085,24 if cam.startswith('aer') else 19,218 if not cam.startswith('aer') else 205); exp=-.15
    else: mod.lights(light,world); exp=getattr(mod,'EXP',0)
    s.render.engine='CYCLES'; c=s.cycles; c.samples=a.spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.015; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=8; c.diffuse_bounces=4; c.glossy_bounces=4; c.transmission_bounces=6; c.sample_clamp_indirect=6; c.caustics_reflective=False; c.caustics_refractive=False; c.use_light_tree=True
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=exp; s.render.threads_mode='FIXED' if a.threads else 'AUTO'
    if a.threads: s.render.threads=a.threads
    if a.pano: pano(a.pano)
    s.render.resolution_x,s.render.resolution_y=map(int,a.res.split('x')); s.unit_settings.system='METRIC'
    print('polys',sum(len(m.polygons) for m in bpy.data.meshes),'objs',len(bpy.data.objects),'build',round(time.time()-t,1),flush=True)
    if a.blend: bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend),compress=True); print('blend',os.path.getsize(a.blend)>>20,'MB')
    if a.out: s.render.filepath=a.out; s.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True); print('render',round(time.time()-t,1),flush=True)
