"""Материалы (Cycles + корректный экспорт в glTF)"""
import bpy, os
TEX=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'textures')
def img(name,data=False):
    p=os.path.join(TEX,name)
    if not os.path.exists(p): return None
    i=bpy.data.images.load(p,check_existing=True)
    if data: i.colorspace_settings.name='Non-Color'
    return i
def mk(name,tex=None,scale=(1,1),color=(.8,.8,.8),rough=.5,metal=0,bump=0,dist=.02,emit=0,ecol=None,coat=0,trans=0,ior=1.5,sheen=0,tint=None,spec=.5,bevel=0,mrough=.25,fine=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; m['p']=dict(tex=tex or '',sx=float(scale[0]),sy=float(scale[1]),c=list(map(float,color)),tint=list(map(float,tint or (1,1,1))),r=float(rough),m=.35 if metal=='map' else float(metal),e=float(emit),ec=list(map(float,ecol or color))); n=m.node_tree.nodes; l=m.node_tree.links; p=n['Principled BSDF']; I=p.inputs
    I['Base Color'].default_value=(*color,1); I['Roughness'].default_value=rough; I['Metallic'].default_value=0 if metal=='map' else metal; I['IOR'].default_value=ior; I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.06
    I['Transmission Weight'].default_value=trans; I['Sheen Weight'].default_value=sheen; I['Specular IOR Level'].default_value=spec
    nrm=None
    if tex:
        uv=n.new('ShaderNodeUVMap'); uv.uv_map='UVMap'; mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/scale[0],1/scale[1],1); l.new(uv.outputs[0],mp.inputs[0])
        def t(s,d): 
            i=img(f'{tex}_{s}.jpg',d)
            if not i: return None
            q=n.new('ShaderNodeTexImage'); q.image=i; l.new(mp.outputs[0],q.inputs[0]); return q
        c=t('c',False); out=c.outputs[0]
        if tint: x=n.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; l.new(out,x.inputs[6]); x.inputs[7].default_value=(*tint,1); out=x.outputs[2]
        l.new(out,I['Base Color'])
        if emit: l.new(out,I['Emission Color']); I['Emission Strength'].default_value=emit
        M=t('m',True) if metal=='map' else None
        if M:
            l.new(M.outputs[0],I['Metallic']); r=n.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value=rough; r.inputs['To Max'].default_value=mrough; l.new(M.outputs[0],r.inputs[0]); l.new(r.outputs[0],I['Roughness'])
        h=t('h',True) if bump else None
        if h: b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=dist; l.new(h.outputs[0],b.inputs['Height']); nrm=b
    elif emit: I['Emission Color'].default_value=(*(ecol or color),1); I['Emission Strength'].default_value=emit
    if fine:   # мелкая фактура поверхности
        tc=n.new('ShaderNodeTexCoord'); z=n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=fine[0]; z.inputs['Detail'].default_value=4; l.new(tc.outputs['Object'],z.inputs['Vector']); b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=fine[1]; b.inputs['Distance'].default_value=.01; l.new(z.outputs[0],b.inputs['Height'])
        if nrm: l.new(nrm.outputs[0],b.inputs['Normal'])
        nrm=b
    if bevel:
        v=n.new('ShaderNodeBevel'); v.samples=4; v.inputs['Radius'].default_value=bevel
        if nrm: l.new(v.outputs[0],[q for q in n if q.type=='BUMP'][0].inputs['Normal'])
        else: nrm=v
    if nrm: l.new(nrm.outputs[0],I['Normal'])
    return m
def library():
    g=(.83,.55,.20); M={}
    def a(k,**kw): M[k]=mk(k,**kw)
    a('stone',tex='ashlar',tint=(.88,.81,.71),scale=(4.8,4.8),rough=.55,bump=.35,dist=.03,bevel=.03)
    a('stone_p',color=(.74,.665,.565),rough=.5,fine=(6,.12),bevel=.03)
    a('carved',tint=(.86,.79,.69),tex='carved',scale=(2.4,4.157),rough=.55,bump=.9,dist=.05)
    a('carved_arab',tint=(.86,.79,.69),tex='arab_stone',scale=(3,3),rough=.55,bump=.9,dist=.05)
    a('glass_dark',color=(.03,.042,.05),rough=.06,spec=.9); a('glass_blue',color=(.0,.13,.22),rough=.08,emit=1.2,ecol=(.0,.20,.34)); a('glass_lit',color=(.3,.2,.1),rough=.1,emit=3,ecol=(1,.62,.28))
    a('frame',color=(.025,.022,.02),rough=.35,metal=.6); a('gold',color=g,rough=.24,metal=1); a('gold_matte',color=(.72,.50,.24),rough=.42,metal=.85); a('bronze',color=(.16,.10,.055),rough=.35,metal=.9)
    a('dome',tex='dome',scale=(1,1),rough=.28,metal='map',bump=.5,dist=.05,coat=.3)
    a('plaza',tex='plaza',tint=(.62,.55,.47),scale=(1,1),rough=.13,coat=.3,spec=.5,fine=(.7,.03))
    for k,sc in dict(gird_gold=(1.6,2.771),gird_blue=(1.6,2.771),star_gold=(1.2,1.2),star_brown=(1.2,1.2),arab_cream=(3,3),arab_brown=(2,2),arab_gold=(2,2),arab_blue=(2,2),zigzag=(1,1)).items(): a(k,tex=k,scale=sc,rough=.42,metal='map',bump=.55,dist=.03)
    a('hex_beige',tex='hex_beige',scale=(1.2,2.078),rough=.35,bump=.4,dist=.02); a('lattice',tex='lattice',scale=(2,2),rough=.5,emit=1.5); a('carpet_geo',tex='carpet_geo',scale=(2.4,4.157),rough=.95,sheen=.3)
    a('marble_white',tex='marble_white',scale=(4.8,4.8),rough=.1,coat=.3); a('marble_beige',tex='marble_beige',scale=(3,3),rough=.12,coat=.3); a('marble_brown',tex='marble_brown',scale=(2.5,2.5),rough=.1,coat=.3); a('marble_blue',tex='marble_blue',scale=(2.4,2.4),rough=.1,coat=.4)
    a('floor_hall',tex='floor_hall',rough=.07,coat=.4); a('floor_lib',tex='floor_lib',rough=.08,coat=.4); a('carpet_ring',tex='carpet_ring',rough=.95,sheen=.3)
    a('plaster',color=(.86,.80,.70),rough=.6,bevel=.02); a('plaster_gold',color=(.80,.66,.43),rough=.5,bevel=.02); a('wood',tex='wood',scale=(1.6,1.6),rough=.28,coat=.35,bevel=.01); a('wood_dark',tex='wood_dark',scale=(1.2,1.2),rough=.3,coat=.4)
    a('leather',tex='leather',scale=(.6,.6),tint=(1.25,.95,.75),rough=.42,bevel=.03); a('black',color=(.01,.01,.012),rough=.08); a('screen',color=(.01,.012,.016),rough=.12); a('mirror',color=(.9,.9,.92),rough=.02,metal=1); a('navy',color=(.012,.03,.13),rough=.7); a('silk_white',color=(.72,.78,.86),rough=.6,sheen=.3); a('grey_cloth',color=(.33,.34,.36),rough=.9)
    a('warm',color=(1,.75,.45),emit=14,ecol=(1,.66,.34)); a('cove',color=(1,.9,.75),emit=7,ecol=(1,.86,.66)); a('coolglow',color=(.9,.95,1),emit=5,ecol=(.86,.94,1))
    a('crystal',color=(1,.97,.92),rough=.02,trans=.85,ior=1.6,emit=.5,ecol=(1,.82,.6)); a('water',color=(.02,.09,.11),rough=.03,spec=.6)
    return M
