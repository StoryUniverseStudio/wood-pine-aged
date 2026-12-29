"""Rebuilds every .blend file in this repository.

Run from the repository folder:
    blender -b --factory-startup --python-exit-code 1 -P source/build.py

It needs wood-pine in a folder beside this one.
"""
import bpy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('OUT', os.path.dirname(HERE))
BESIDE = os.path.dirname(os.path.dirname(HERE))
KNOTTY = {'Worn pine': .66, 'Weathered pine': .70, 'Half-weathered pine': .06, 'Indoor pine': .30}   # window makers picked clear wood
LOOKS = {   # name: grey, colour when grey, dirt, streaks, raised grain
    'Indoor pine': dict(Grey=0., Tone=(.330, .262, .190), Dirt=.08, Streaks=0., Raised_grain=.1),
    'Worn pine': dict(Grey=.66, Tone=(.330, .262, .190), Dirt=.62, Streaks=.25, Raised_grain=.35),
    'Weathered pine': dict(Grey=.90, Tone=(.335, .318, .290), Dirt=.30, Streaks=.80, Raised_grain=1.),
    'Half-weathered pine': dict(Grey=(0., .90), Tone=(.335, .318, .290), Dirt=(.08, .30), Streaks=(0., .80), Raised_grain=(.1, 1.))}   # two numbers: indoors, and where the `weather` attribute is 1


def make(name,T=None):   # short names for adding nodes, in a new material or in a node group
    m=None
    if T is None: m=bpy.data.materials.new(name); T=m.node_tree
    N=T.nodes; L=T.links.new; b=N.get('Principled BSDF'); x=[0]
    class K: pass
    k=K(); k.m,k.b,k.L,k.N=m,b,L,N
    def n(t,**kw):
        q=N.new(('' if t.startswith('NodeGroup') else 'ShaderNode')+t); x[0]+=1; q.location=(-2400+(x[0]%8)*240,500-(x[0]//8)*330)
        for a,v in kw.items(): setattr(q,a,v)
        return q
    def put(v,s):
        if isinstance(v,(int,float)): s.default_value=v
        elif isinstance(v,tuple): s.default_value=(*v,1) if len(s.default_value)==4 else v
        else: L(v,s)
    def math(op,*a,clamp=False):
        q=n('Math',operation=op,use_clamp=clamp); [put(v,q.inputs[i]) for i,v in enumerate(a)]; return q.outputs[0]
    def rng(v,a,c,d,e): q=n('MapRange'); [put(w,q.inputs[i]) for i,w in enumerate((v,a,c,d,e))]; return q.outputs[0]
    def mix(f,a,c,mode='MIX'): q=n('Mix',data_type='RGBA',blend_type=mode); put(f,q.inputs[0]); put(a,q.inputs[6]); put(c,q.inputs[7]); return q.outputs[2]
    def att(a): q=n('Attribute',attribute_name=a); return q.outputs[2]
    def noise(v,sc,det=4,r=.6): q=n('TexNoise'); put(v,q.inputs['Vector']); q.inputs['Scale'].default_value=sc; q.inputs['Detail'].default_value=det; q.inputs['Roughness'].default_value=r; return q.outputs[0]
    def mp(v,rot,sc): q=n('Mapping'); put(v,q.inputs[0]); q.inputs[2].default_value=(0,0,rot); q.inputs[3].default_value=sc; return q.outputs[0]
    def hsv(c,s,v): q=n('HueSaturation'); q.inputs['Saturation'].default_value=s; put(v,q.inputs['Value']); put(c,q.inputs['Color']); return q.outputs[0]
    def bump(h,dist,st=1.,nrm=None):
        q=n('Bump'); q.inputs['Strength'].default_value=st; q.inputs['Distance'].default_value=dist; put(h,q.inputs['Height'])
        if nrm is not None: L(nrm,q.inputs['Normal'])
        return q.outputs[0]
    k.n,k.put,k.math,k.rng,k.mix,k.att,k.noise,k.mp,k.hsv,k.bump=n,put,math,rng,mix,att,noise,mp,hsv,bump
    k.ob=n('TexCoord').outputs['Object']; k.uv=n('UVMap',uv_map='UVMap').outputs[0]; return k


def age():
    """Turns new wood old: greyed by light, dirtied by use, and worn down between the hard lines of the grain."""
    g=bpy.data.node_groups.new('Wood age','ShaderNodeTree'); I=g.interface
    def S(n,t,d=None,out=False,tip=''):
        s=I.new_socket(n,in_out='OUTPUT' if out else 'INPUT',socket_type='NodeSocket'+t); s.description=tip
        if d is not None: s.default_value=d
        return s
    S('Color','Color',(.3,.2,.1,1)); S('Roughness','Float',.7); S('Normal','Vector').hide_value=True; S('Tone','Color',(.33,.26,.19,1),tip='The colour the wood fades to')
    for n,d,tip in(('Grey',.6,'How far the new colour has gone'),('Dirt',.5,'Dirt trodden in and rubbed on'),('Streaks',.3,'Dark lines along the grain, from rain'),('Raised grain',.4,'Soft wood wears away first and leaves the hard lines standing')): s=S(n,'Float',d,tip=tip); s.min_value,s.max_value,s.subtype=0,1,'FACTOR'
    S('Color','Color',out=True); S('Roughness','Float',out=True); S('Normal','Vector',out=True)
    k=make('',g); i=k.n('NodeGroupInput').outputs; o=k.n('NodeGroupOutput').inputs; M=k.math; mul=lambda a,*r:mul(M('MULTIPLY',a,r[0]),*r[1:]) if r else a; add=lambda a,*r:add(M('ADD',a,r[0]),*r[1:]) if r else a; sub=lambda *a:M('SUBTRACT',*a); tint=lambda f,c,t:k.mix(f,c,k.mix(1.,c,t,'MULTIPLY'))
    own=k.n('ObjectInfo').outputs['Random']; sh=k.n('CombineXYZ'); k.put(mul(own,53.),sh.inputs[0]); k.put(mul(own,17.),sh.inputs[1]); v=k.n('VectorMath',operation='ADD'); k.put(k.uv,v.inputs[0]); k.put(sh.outputs[0],v.inputs[1]); p=v.outputs[0]   # every board has aged differently
    bw=k.n('RGBToBW'); k.put(i['Color'],bw.inputs[0]); lum=bw.outputs[0]; line=k.rng(lum,.10,.42,.42,1.30); dull=k.n('Mix',data_type='RGBA',blend_type='MULTIPLY'); dull.inputs[0].default_value=1.; k.put(i['Tone'],dull.inputs[6]); g3=k.n('CombineColor'); [k.put(line,g3.inputs[z]) for z in range(3)]; k.put(g3.outputs[0],dull.inputs[7])
    uneven=k.rng(k.noise(k.mp(p,0,(1.1,4.,1.)),1,5,.6),.3,.7,.72,1.18); c=k.mix(M('MINIMUM',mul(i['Grey'],uneven),1.),i['Color'],dull.outputs[2]); c=k.hsv(c,1.,k.rng(own,0,1,.84,1.14))
    big=k.noise(k.mp(p,0,(2.3,5.5,1.)),1,7,.66); fine=k.noise(p,70,5,.7); dirt=mul(i['Dirt'],k.rng(add(mul(big,.72),mul(fine,.28)),.40,.62,.10,1.),k.rng(lum,.08,.40,1.15,.62)); c=tint(M('MINIMUM',dirt,1.),c,(.42,.35,.28))
    streak=add(mul(k.noise(k.mp(p,0,(1.6,95.,1.)),1,5,.62),.6),mul(k.noise(k.mp(p,0,(4.,340.,1.)),1,3,.6),.4)); st=mul(i['Streaks'],k.rng(streak,.50,.68,0.,.85)); c=tint(st,c,(.46,.43,.40))
    scuff=mul(k.rng(k.noise(k.mp(p,.6,(8.,120.,1.)),1,3,.6),.64,.74,0.,1.),k.rng(big,.40,.62,.6,0.),i['Dirt'],.30); c=k.mix(scuff,c,k.mix(1.,i['Tone'],(1.45,1.45,1.45),'MULTIPLY')); c=k.mix(mul(k.att('wear'),.38),c,k.mix(1.,i['Tone'],(1.35,1.32,1.25),'MULTIPLY'))
    c=k.mix(mul(k.att('cavity'),.85),c,(.030,.024,.018)); c=k.mix(mul(k.att('grime'),.8),c,(.07,.055,.04)); c=k.mix(mul(k.att('soot'),.92),c,(.02,.018,.016))
    k.put(c,o['Color']); k.put(M('MINIMUM',add(mul(i['Roughness'],.35),k.rng(dirt,0,1,.44,.56),mul(scuff,-.2)),1.),o['Roughness']); h=add(mul(k.rng(lum,.10,.42,1.,0.),.7),mul(st,-.5),mul(fine,.12)); k.put(k.bump(mul(h,i['Raised grain']),.00075,1.,i['Normal']),o['Normal']); return g


KNOTS = ((.213, .020, .05), (.325, .022, .05), (.298, .060, .05), (.184, .073, .05), (.240, .183, .11), (.230, .390, .11), (.312, .525, .08), (.285, .602, .05), (.205, .643, .05), (.176, .693, .05), (.230, .800, .11), (.298, .973, .06))   # every knot in the wood picture: across, down, and how much grain bends around it


def varied():
    """The wood picture is 70 cm wide, and all its knots are in one strip. This builds each board from the clear part, shuffled, and then places knots one at a time."""
    g=bpy.data.node_groups.new('Varied grain','ShaderNodeTree'); I=g.interface; I.new_socket('Vector',in_out='INPUT',socket_type='NodeSocketVector'); s=I.new_socket('Knots',in_out='INPUT',socket_type='NodeSocketFloat'); s.default_value=.4; s.min_value,s.max_value,s.subtype=0,1,'FACTOR'; s.description='How many knots. Some boards always have more than others'
    for n,t in(('Vector A','Vector'),('Vector B','Vector'),('Blend','Float'),('Knot','Vector'),('Knot blend','Float'),('Side A','Vector'),('Side B','Vector'),('Knot side','Vector')): I.new_socket(n,in_out='OUTPUT',socket_type='NodeSocket'+t)
    k=make('',g); M=k.math; i=k.n('NodeGroupInput').outputs; o=k.n('NodeGroupOutput').inputs; own=k.n('ObjectInfo').outputs['Random']; mul=lambda a,b:M('MULTIPLY',a,b); add=lambda a,*r:add(M('ADD',a,r[0]),*r[1:]) if r else a; sub=lambda a,b:M('SUBTRACT',a,b)
    def xyz(*a): q=k.n('CombineXYZ'); [k.put(v,q.inputs[j]) for j,v in enumerate(a)]; return q.outputs[0]
    def sep(v): q=k.n('SeparateXYZ'); k.put(v,q.inputs[0]); return q.outputs
    def rnd(a,b,c): q=k.n('TexWhiteNoise',noise_dimensions='3D'); k.put(xyz(a,b,add(mul(own,977.),c)),q.inputs['Vector']); return sep(q.outputs['Color'])
    flip=lambda r:sub(mul(M('GREATER_THAN',r,.5),2.),1.)
    u,v,_=sep(i[0]); wob=k.noise(i[0],9.,3); fuzz=k.noise(i[0],34.,3); t=add(mul(u,2.),mul(own,13.))
    for j,half in enumerate((0.,.5)):   # clear wood, in overlapping lengths of 35 cm
        cell=M('FLOOR',add(t,half)); at=sub(M('FRACT',add(t,half)),.5); r=rnd(cell,j*41.,0.); z=rnd(cell,j*41.,5.); fu,fv=flip(z[0]),flip(z[1]); k.put(xyz(add(mul(mul(at,fu),.5),.68,mul(r[0],.06)),add(mul(v,fv),r[1]),0.),o[('Vector A','Vector B')[j]]); k.put(xyz(fu,fv,1.),o[('Side A','Side B')[j]])
    far=add(M('ABSOLUTE',sub(M('FRACT',t),.5)),mul(sub(wob,.5),.16)); q=k.n('MapRange',interpolation_type='SMOOTHSTEP'); [k.put(w,q.inputs[z]) for z,w in enumerate((far,.19,.33,0.,1.))]; k.put(q.outputs[0],o['Blend'])
    LU,LV=.75,.17; a=add(M('DIVIDE',u,LU),mul(own,31.)); ring=M('FLOOR',a); w=rnd(ring,3.,11.); b=add(M('DIVIDE',v,LV),mul(w[1],7.),mul(own,17.)); row=M('FLOOR',b); r=rnd(ring,row,23.); z=rnd(ring,row,37.); p=rnd(ring,row,53.)   # branches grow in rings, so knots do too
    size=k.rng(z[0],0,1,.72,1.22); du=mul(sub(M('FRACT',a),add(.28,mul(w[0],.44),mul(sub(p[0],.5),.12))),LU); dv=mul(sub(M('FRACT',b),add(.5,mul(sub(r[2],.5),.36))),LV); fu,fv=flip(z[1]),flip(z[2])
    ramp=k.n('ValToRGB'); e=ramp.color_ramp; e.interpolation='CONSTANT'
    while len(e.elements)<len(KNOTS): e.elements.new(.5)
    for j in range(len(KNOTS)): e.elements[j].position=j/len(KNOTS)
    for j,(x,y,far_) in enumerate(KNOTS): e.elements[j].color=(x,1-y,far_,1)
    k.put(r[1],ramp.inputs[0]); c=k.n('SeparateColor'); k.put(ramp.outputs[0],c.inputs[0]); c=c.outputs; k.put(xyz(add(c[0],M('DIVIDE',mul(du,fu),size)),add(c[1],M('DIVIDE',mul(dv,fv),size)),0.),o['Knot']); k.put(xyz(fu,fv,1.),o['Knot side'])
    d=M('SQRT',add(M('POWER',M('DIVIDE',du,mul(c[2],size)),2.),M('POWER',M('DIVIDE',dv,mul(size,.034)),2.))); q=k.n('MapRange',interpolation_type='SMOOTHSTEP'); [k.put(w_,q.inputs[n]) for n,w_ in enumerate((add(d,mul(sub(fuzz,.5),.35)),.50,.94,1.,0.))]
    many=mul(i['Knots'],k.rng(rnd(1.,2.,71.)[0],0,1,.25,1.75)); k.put(mul(q.outputs[0],M('LESS_THAN',r[0],many)),o['Knot blend']); return g


def unrepeat(m,knots=.66):
    """Swaps each wood picture for a shuffled one."""
    T=m.node_tree; g=bpy.data.node_groups.get('Varied grain') or varied(); q=T.nodes.new('ShaderNodeGroup'); q.node_tree=g; q.name=q.label='Varied grain'; q.inputs['Knots'].default_value=knots; L=T.links.new; pics=[x for x in T.nodes if x.type=='TEX_IMAGE']; L(pics[0].inputs[0].links[0].from_socket,q.inputs[0]); q.location=(pics[0].location.x-240,pics[0].location.y)
    for x in pics:
        out=[l.to_socket for l in x.outputs[0].links]; got=[]
        for j,(v,side) in enumerate((('Vector A','Side A'),('Vector B','Side B'),('Knot','Knot side'))):
            y=x if not j else T.nodes.new('ShaderNodeTexImage'); y.image=x.image; y.interpolation=x.interpolation; y.location=(x.location.x,x.location.y-280*j); L(q.outputs[v],y.inputs[0]); c=y.outputs[0]
            if 'Normal' in x.image.name:   # a flipped piece of wood needs its bumps flipped back
                h=T.nodes.new('ShaderNodeVectorMath'); h.operation='MULTIPLY_ADD'; L(q.outputs[side],h.inputs[0]); h.inputs[1].default_value=(-.5,-.5,-.5); h.inputs[2].default_value=(.5,.5,.5); n=T.nodes.new('ShaderNodeVectorMath'); n.operation='MULTIPLY_ADD'; L(c,n.inputs[0]); L(q.outputs[side],n.inputs[1]); L(h.outputs[0],n.inputs[2]); c=n.outputs[0]
            got.append(c)
        a=got[0]
        for f,b in(('Blend',got[1]),('Knot blend',got[2])): mix=T.nodes.new('ShaderNodeMix'); mix.data_type='RGBA'; L(q.outputs[f],mix.inputs[0]); L(a,mix.inputs[6]); L(b,mix.inputs[7]); a=mix.outputs[2]
        [L(a,z) for z in out]


def over(m,name,g,look):
    """Puts the ageing between the wood's textures and its surface."""
    m.name=name; T=m.node_tree; b=T.nodes['Principled BSDF']; q=T.nodes.new('ShaderNodeGroup'); q.node_tree=g; q.name=q.label='Wood age'; q.location=(b.location.x-60,b.location.y+260); b.location.x+=220; T.nodes['Material Output'].location.x+=260
    for a,z in(('Base Color','Color'),('Roughness','Roughness'),('Normal','Normal')): l=b.inputs[a].links[0]; T.links.new(l.from_socket,q.inputs[z]); T.links.new(q.outputs[z],b.inputs[a])
    out=None
    for n,v in look.items():
        s=q.inputs[n.replace('_',' ')]
        if not isinstance(v,tuple): s.default_value=v
        elif len(v)==3: s.default_value=(*v,1)
        else:   # follows the weather attribute, with an uneven edge
            if out is None:
                a=T.nodes.new('ShaderNodeAttribute'); a.attribute_name='weather'; w=T.nodes.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=38.; w.inputs['Detail'].default_value=5.; u=T.nodes.new('ShaderNodeUVMap'); u.uv_map='UVMap'; T.links.new(u.outputs[0],w.inputs['Vector']); m1=T.nodes.new('ShaderNodeMath'); m1.operation='MULTIPLY_ADD'; T.links.new(w.outputs[0],m1.inputs[0]); m1.inputs[1].default_value=.5; T.links.new(a.outputs[2],m1.inputs[2]); out=m1.outputs[0]
            z=T.nodes.new('ShaderNodeMapRange'); T.links.new(out,z.inputs[0]); [setattr(z.inputs[i+1],'default_value',e) for i,e in enumerate((.55,.95,*v))]; T.links.new(z.outputs[0],s)


CUT_ENDS = (.70, .715, 1.03)   # the picture of the cut end is yellower than the boards, so this matches them. It is darker too, because cut ends soak up oil and dirt


def match(m):
    """Brings the cut end of the wood in line with the colour of the boards, before the ageing."""
    T=m.node_tree; b=T.nodes['Principled BSDF']; l=b.inputs['Base Color'].links[0]; q=T.nodes.new('ShaderNodeMix'); q.data_type='RGBA'; q.blend_type='MULTIPLY'; q.name=q.label='Match the boards'; q.inputs[0].default_value=1.; q.inputs[7].default_value=(*CUT_ENDS,1); q.location=(b.location.x-260,b.location.y+260); T.links.new(l.from_socket,q.inputs[6]); T.links.new(q.outputs[2],b.inputs['Base Color'])


def save(name):
    for m in bpy.data.materials: m.asset_mark(); m.use_fake_user = True
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name + '.blend'), compress=True, relative_remap=True)


for end in ('', ' - 4K', ' - 1K'):
    bpy.ops.wm.read_factory_settings(use_empty=True); g = age(); f = os.path.join(BESIDE, 'wood-pine/Pine wood' + end + '.blend')
    if not os.path.exists(f): sys.exit(f'Missing Pine wood{end}.blend. Get it with asset_tool.py fetch wood-pine-aged')
    for name, look in LOOKS.items():
        with bpy.data.libraries.load(f, link=False) as (src, dst): dst.materials = ['Pine', 'Pine end grain']
        wood, cut = dst.materials; unrepeat(wood, KNOTTY[name]); over(wood, name, g, look); match(cut); over(cut, name + ' end grain', g, look)
    for i in list(bpy.data.images):   # both looks use the same pictures
        base, dot, n = i.name.rpartition('.')
        if n.isdigit() and base in bpy.data.images: i.user_remap(bpy.data.images[base]); bpy.data.images.remove(i)
    save('Aged pine' + end)
    for i in bpy.data.images: i.filepath = '//../wood-pine/maps/' + bpy.path.abspath(i.filepath).replace('\\', '/').split('/wood-pine/maps/')[1]   # the pictures stay in wood-pine
    bpy.ops.wm.save_mainfile(compress=True); print('MADE Aged pine' + end, [m.name for m in bpy.data.materials], [i.filepath for i in bpy.data.images])
