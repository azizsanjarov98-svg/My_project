"""python export_web.py <ext|hall|collab|library> <out.glb> — облегчённый экспорт в glTF для браузера"""
import sys, os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib'))
import bpy, importlib; from PIL import Image
bpy.ops.wm.read_factory_settings(use_empty=True); import mats as MT, geo; geo.LITE=True
sc,out=sys.argv[1:3]; M=MT.library(); mod=importlib.import_module(dict(ext='exterior',hall='great_hall',collab='collaboration',library='library_hall')[sc]); mod.build(M,True) if sc=='ext' else mod.build(M)
tmp=os.path.join(os.path.dirname(os.path.abspath(out)),'_tex'); os.makedirs(tmp,exist_ok=True); big={'plaza':4096,'floor_hall':3072,'carpet_ring':2048,'dome':1024,'floor_lib':2048}; Image.MAX_IMAGE_PIXELS=None
for m in bpy.data.materials:   # простые материалы: текстура × оттенок
    if 'p' not in m: continue
    p=m['p'].to_dict(); t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); b=t.nodes.new('ShaderNodeBsdfPrincipled'); t.links.new(b.outputs[0],o.inputs[0]); I=b.inputs; I['Roughness'].default_value=p['r']; I['Metallic'].default_value=p['m']; I['Base Color'].default_value=(*p['c'],1)
    src=os.path.join(MT.TEX,p['tex']+'_c.jpg')
    if p['tex'] and os.path.exists(src):
        n=p['tex']+'_'+'_'.join(f'{int(x*100)}' for x in p['tint']); f=f'{tmp}/{n}.jpg'
        if not os.path.exists(f):
            im=Image.open(src).convert('RGB'); k=min(1,big.get(p['tex'],512)/im.width); im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS); im=im.point([min(255,int((v/255)*max(x,0)**(1/2.2)*255)) for x in p['tint'] for v in range(256)]); im.save(f,quality=84)
        q=t.nodes.new('ShaderNodeTexImage'); q.image=bpy.data.images.load(f,check_existing=True); u=t.nodes.new('ShaderNodeUVMap'); u.uv_map='UVMap'; mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/p['sx'],1/p['sy'],1); t.links.new(u.outputs[0],mp.inputs[0]); t.links.new(mp.outputs[0],q.inputs[0]); t.links.new(q.outputs[0],I['Base Color'])
    if p['e'] and not p['tex']: I['Emission Color'].default_value=(*p['ec'],1); I['Emission Strength'].default_value=min(p['e'],1)
for o in list(bpy.data.objects):
    if o.hide_render: bpy.data.objects.remove(o)
bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',export_apply=False,export_gpu_instances=True,export_cameras=False,export_lights=False,export_yup=True,export_image_format='AUTO'); print(os.path.getsize(out)>>20,'MB')
