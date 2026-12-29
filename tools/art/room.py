import bpy,math,random,sys,json,os
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
random.seed(7); OUT='/home/claude/st/exr/'; os.makedirs(OUT,exist_ok=True)
SC=float(os.environ.get('SC','.5')); want=sys.argv[1].split(',') if len(sys.argv)>1 else []
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
def hx(h): return tuple(((int(h[i:i+2],16)/255)**2.2) for i in(1,3,5))+(1,)
C=dict(wood='#B98A54',dark='#6E4B32',wall='#EFE5CE',floor='#D8BE92',red='#B43D32',must='#D6A63C',ind='#35455E',moss='#626B48',ter='#B77B65',paper='#F6EFDC',black='#2A2620',glow='#FFF6DC',brown='#9A5B32',grey='#A9AEB3',steel='#8E9296',c_soc='#96602F',c_nie='#5E6844',c_kri='#A3A8AC',c_mar='#A84436',c_lao='#33465F',c_viv='#CB9C42',s_soc='#D9A27A',s_nie='#E0B08C',s_kri='#C08A60',s_mar='#D9A27A',s_lao='#DDB586',s_viv='#A66E48')
M={}
def mat(n):
    if n not in M:
        m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); d=nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=hx(C[n]); nt.links.new(d.outputs[0],o.inputs[0]); M[n]=m
    return M[n]
G={}
def reg(o,n,g,bev=0):
    o.data.materials.append(mat(n)); G.setdefault(g,[]).append(o)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2
    return o
import bmesh
from mathutils import Euler
_c={}
def mk(me,x,y,z,sc,rot,n,g,smooth=False,bev=0):
    o=bpy.data.objects.new('o',me); S.collection.objects.link(o); o.location=(x,y,z); o.rotation_euler=rot; o.scale=sc
    if smooth: me.shade_smooth()
    G.setdefault(g,[]).append(o); o.data.materials.append(mat(n))
    return o
def bmm(f):
    me=bpy.data.meshes.new('m'); bm=bmesh.new(); f(bm); bm.to_mesh(me); bm.free(); return me
def box(x,y,z,sx,sy,sz,n,g,rz=0,rx=0,ry=0,bev=0):
    def f(bm):
        bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
        if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=2,affect='EDGES',profile=.5)
    return mk(bmm(f),x,y,z,(1,1,1),(rx,ry,rz),n,g)
def cyl(x,y,z,r,h,n,g,rx=0,ry=0,rz=0,v=64,r2=None):
    o=mk(bmm(lambda bm:bmesh.ops.create_cone(bm,cap_ends=True,segments=v,radius1=r,radius2=r if r2 is None else r2,depth=h)),x,y,z,(1,1,1),(rx,ry,rz),n,g)
    for p in o.data.polygons: p.use_smooth=len(p.vertices)==4
    return o
def ball(x,y,z,sx,sy,sz,n,g,rz=0): return mk(bmm(lambda bm:bmesh.ops.create_uvsphere(bm,u_segments=48,v_segments=24,radius=1)),x,y,z,(sx,sy,sz),(0,0,rz),n,g,True)
def tor(x,y,z,R,r,n,g,rx=0,ry=0,rz=0):
    a,b=72,14; vs=[((R+r*math.cos(2*math.pi*j/b))*math.cos(2*math.pi*i/a),(R+r*math.cos(2*math.pi*j/b))*math.sin(2*math.pi*i/a),r*math.sin(2*math.pi*j/b)) for i in range(a) for j in range(b)]
    me=bpy.data.meshes.new('t'); me.from_pydata(vs,[],[(i*b+j,((i+1)%a)*b+j,((i+1)%a)*b+(j+1)%b,i*b+(j+1)%b) for i in range(a) for j in range(b)]); return mk(me,x,y,z,(1,1,1),(rx,ry,rz),n,g,True)
def tube(pts,r,n,g):
    cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; sp=cu.splines.new('NURBS'); sp.points.add(len(pts)-1); sp.use_endpoint_u=True; sp.order_u=4
    for p,q in zip(sp.points,pts): p.co=(*q,1)
    o=bpy.data.objects.new('t',cu); S.collection.objects.link(o); return reg(o,n,g)
# ---------- room ----------
W,D0,D1,HT=4.6,-5.2,3.6,4.6
def boards(g):
    x=-W
    while x<W:
        w=random.uniform(.2,.28); y=D0
        while y<D1: l=random.uniform(1.4,2.6); box(x+w/2,min(y+l/2,D1),-.02,w-.014,l-.014,.04,'floor',g); y+=l
        x+=w
    box(0,(D0+D1)/2,-.06,2*W,D1-D0,.04,'black',g)
def books(x0,x1,y,z,h,g,axis='x',depth=.2,s=1):
    x=x0
    while x<x1-.05:
        w=random.uniform(.03,.075); hh=h*random.uniform(.68,.95); lean=0 if random.random()<.88 else random.uniform(-.14,.14); n=random.choice(['brown','brown','ter','moss','ind','red','paper','dark','must','paper'])
        if random.random()<.07: x+=random.uniform(.06,.16); continue
        if axis=='x': box(x+w/2,y,z+hh/2,w-.006,depth,hh,n,g,ry=lean)
        else: box(y,x+w/2,z+hh/2,depth,w-.006,hh,n,g,rx=lean)
        x+=w
def shelf(x0,x1,y,g,axis='x',top=3.7,s=1):
    L=x1-x0; cx=(x0+x1)/2
    def b(a,bb,z,sa,sb,sz,n): 
        box(a,bb,z,sa,sb,sz,n,g) if axis=='x' else box(bb,a,z,sb,sa,sz,n,g)
    b(cx,y+.16*s,top/2,L,.03,top,'dark')
    for e in(x0,x1): b(e,y,top/2,.07,.36,top,'wood')
    z=.12
    while z<top: 
        b(cx,y,z,L,.34,.045,'wood'); 
        if z+.42<top: books(x0+.05,x1-.05,y,z+.025,.36,g,axis)
        z+=.44
    b(cx,y,top+.06,L+.16,.42,.12,'wood')
def window(x,w,z0,z1,g):
    y=D1; r=w/2
    # glowing panes
    mk(bmm(lambda bm:bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=.5)),x,y+.25,(z0+z1)/2,(w+.2,z1-z0+w+.3,1),(math.pi/2,0,0),'glow','pane')
    for i in range(4): box(x-r+i*w/3,y,(z0+z1)/2,.05,.12,z1-z0,'black',g)
    n=int((z1-z0)/.45)
    for i in range(n+1): box(x,y,z0+i*(z1-z0)/n,w,.1,.04,'black',g)
    for i in range(25):
        a=math.pi*i/24; box(x+math.cos(a)*(r+.1),y-.05,z1+math.sin(a)*(r+.1),.24,.34,.2,'wall',g,ry=math.pi/2-a)
    for a in(45,90,135): a=math.radians(a); box(x+math.cos(a)*r/2,y,z1+math.sin(a)*r/2,r,.06,.035,'black',g,ry=-a)
    for sx in(-1,1):
        for k in range(8): box(x+sx*(r+.1),y-.05,z0+(k+.5)*(z1-z0)/8,.24 if k%2 else .3,.34,(z1-z0)/8-.012,'wall',g)
    box(x,y-.12,z0-.06,w+.7,.5,.12,'wall',g)
def room(g='room'):
    boards(g)
    ws=[(-3.35,1.1),(0,1.5),(3.35,1.1)]
    # back wall pieces around windows
    xs=[-W]+sum([[c-w/2-.02,c+w/2+.02] for c,w in ws],[])+[W]
    for i in range(0,len(xs),2): box((xs[i]+xs[i+1])/2,D1+.15,HT/2,xs[i+1]-xs[i],.3,HT,'wall',g)
    for c,w in ws:
        box(c,D1+.15,.35,w,.3,.7,'wall',g); window(c,w,.75,2.6,g)
        # spandrel over the arch
        for i in range(12):
            u=-w/2+(i+.5)*w/12; zt=2.6+math.sqrt(max(0,(w/2)**2-u*u)); box(c+u,D1+.15,(zt+HT)/2,w/12+.002,.3,HT-zt,'wall',g)
    for sx in(-1,1): shelf(sx*1.85-.72,sx*1.85+.72,D1-.2,g,'x',top=3.25)
    for sx in(-1,1):
        box(sx*(W+.1),(D0+D1)/2,HT/2,.2,D1-D0,HT,'wall',g); 
        for k in range(3): shelf(D1-.5-(k+1)*1.9,D1-.6-k*1.9,sx*(W-.2),g,'y',s=sx)
    for k in range(6): box(0,D1-.9-k*1.5,HT-.12,2*W,.26,.3,'dark','ceil')
    box(0,(D0+D1)/2,HT+.1,2*W,D1-D0,.1,'dark','ceil')
    for x,y,h in[(-3.9,2.9,5),(3.8,2.8,7),(-3.7,.3,4),(3.9,-.6,6)]:
        for i in range(h): box(x,y,.05+i*.085,.44,.32,.08,random.choice(['brown','ind','moss','red','paper','ter']),g,rz=random.uniform(-.5,.5))
TR=1.35
def table(g='table',r=TR):
    cyl(0,0,.74,r,.07,'wood',g,v=128); cyl(0,0,.675,r-.07,.07,'dark',g,v=128)
    cyl(0,0,.36,.2,.6,'dark',g,r2=.13); cyl(0,0,.06,.62,.1,'dark',g,r2=.45)
def clutter(g='table'):
    for x,y,a,n in[(-.45,.35,.3,3),(.5,.1,-.5,2),(.05,-.55,.1,2),(-.75,-.35,.9,1),(.72,.6,.4,1)]:
        for i in range(n): box(x+i*.05,y+i*.03,.782+i*.004,.3,.4,.004,'paper',g,rz=a+i*.35)
    for x,y,n in[(-.02,.27,2),(.80,-.66,2),(-.80,-.60,2)]:
        for i in range(n): box(x,y,.8+i*.055,.3,.22,.05,['red','ind','moss'][(i+n)%3],g,rz=random.uniform(-.6,.6))
    box(.12,-.05,.785,.24,.34,.014,'paper',g,rz=.2,ry=.10); box(-.1,-.09,.785,.24,.34,.014,'paper',g,rz=.2,ry=-.10)
    for x,y,h in[(.3,.45,.2),(.42,.52,.13),(-.4,-.1,.16)]: cyl(x,y,.78,.06,.02,'dark',g); cyl(x,y,.79+h/2,.024,h,'paper',g); ball(x,y,.80+h+.03,.011,.011,.032,'must',g)
    cyl(-.62,.02,.80,.045,.06,'black',g); 
def chair(x,y,face,n,g,s=1.18,tall=1.0):
    c,sn=math.cos(face),math.sin(face)
    def b(lx,ly,z,sx,sy,sz,rx=0): box(x+(lx*c-ly*sn)*s,y+(lx*sn+ly*c)*s,z*s,sx*s,sy*s,sz*s,n,g,rz=face,rx=0,bev=.006)
    b(0,0,.45,.46,.44,.05)
    for lx in(-.2,.2):
        b(lx,.19,.22,.045,.045,.45); b(lx,-.2,.54*tall,.05,.05,1.08*tall)
    for z in(.62,.78,.94): b(0,-.2,z*tall+.04,.4,.025,.09)
    b(0,0,.2,.38,.03,.03)
R=1.78; ANG=[175,141,107,73,39,5]; WHO=['soc','nie','kri','mar','lao','viv']; CL={w:'c_'+w for w in WHO}
SEAT={w:(R*math.cos(math.radians(a)),R*math.sin(math.radians(a))) for w,a in zip(WHO,ANG)}
def body(w,g,k=1.4,heads=False):
    x,y=SEAT[w]; f=math.atan2(-y,-x)-math.pi/2
    ball(x,y,.72,.235*k,.15*k,.37,CL[w],g,rz=f); ball(x,y,.60,.20*k,.17*k,.16,CL[w],g,rz=f)
    if heads:
        ball(x,y,1.2,.12*k,.13*k,.16*k,{'viv':'must','nie':'dark','mar':'black','lao':'paper','kri':'grey','soc':'ter'}[w],g,rz=f)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import arms as A
C.update(cuff='#EFE8D6')
# shoulder, elbow, wrist, where the hand points, where the palm faces, fingers, thumb. x: outwards, mirrored for the left arm. y: towards the table.
TT=.775
POSE=dict(
 soc=dict(R=((.29,-.03,1.05),(.47,.28,.89),(.20,.62,TT+.052),(-.25,1,-.02),(0,0,-1),A.rest,(.1,.1,.1)),
          L=((.29,-.03,1.05),(.41,.27,.89),(.13,.62,TT+.052),(-.05,1,-.03),(.15,0,-1),A.half,(.1,.1,.1))),       # fingers half curled
 nie=dict(R=((.31,-.03,1.05),(.40,.27,.90),(.10,.62,TT+.066),(-.25,1,-.10),(.1,0,-1),A.fist,(.5,.5,.5)),       # a fist
          L=((.31,-.03,1.05),(.46,.28,.89),(.20,.62,TT+.052),(-.35,1,-.03),(0,0,-1),A.rest,(.1,.1,.1))),
 kri=dict(R=((.29,-.03,1.05),(.45,.28,.89),(.17,.60,TT+.052),(-1,.55,-.03),(0,0,-1),A.rest,(.1,.1,.1)),        # one hand laid over the other
          L=((.29,-.03,1.05),(.45,.28,.89),(.15,.62,TT+.125),(-1,.50,-.16),(0,0,-1),A.drape,(.1,.1,.1))),
 mar=dict(R=((.30,-.03,1.05),(.46,.28,.89),(.19,.62,TT+.052),(-.30,1,-.03),(0,0,-1),A.flat,(.0,.0,.0)),
          L=((.30,-.03,1.05),(.46,.28,.89),(.17,.60,TT+.060),(-.55,1,-.05),(.55,0,-1),A.loose,(.2,.2,.2))),
 lao=dict(R=((.29,-.03,1.05),(.46,.27,.90),(.16,.60,TT+.052),(-.75,1,-.03),(0,0,-1),A.rest,(.1,.1,.1)),
          L=((.29,-.03,1.05),(.46,.28,.90),(.19,.61,TT+.060),(-.35,1,-.03),(.35,0,-1),A.loose,(.1,.1,.1))),
 viv=dict(R=((.31,-.03,1.05),(.47,.28,.89),(.20,.62,TT+.052),(-.30,1,-.03),(0,0,-1),A.flat,(.1,.1,.1)),
          L=((.31,-.03,1.05),(.46,.28,.90),(.18,.60,TT+.052),(-.55,1,-.03),(0,0,-1),A.rest,(.1,.1,.1))))
# cloth: radii at shoulder, elbow and cuff, how far down the arm it reaches, depth of folds, hang of the cuff
CLOTH=dict(soc=dict(R=((.095,.105,.115),.40,.009,.02),L=((.10,.115,.135),.56,.012,.03)),nie=((.095,.100,.080),.93,.006,0),kri=((.090,.092,.074),.95,.007,0),mar=((.095,.105,.115),.42,.008,.01),lao=((.10,.115,.150),.90,.011,.05),viv=((.10,.108,.105),.92,.010,.015))
def arms(w,g):
    x,y=SEAT[w]; f=math.atan2(-y,-x)-math.pi/2; c,s=math.cos(f),math.sin(f)
    def put(v,fs,n,sub=0):
        v=np.asarray(v); q=np.stack([x+v[:,0]*c-v[:,1]*s,y+v[:,0]*s+v[:,1]*c,v[:,2]],1); me=bpy.data.meshes.new('a'); me.from_pydata(q.tolist(),[],fs); me.validate(); me.shade_smooth()
        o=bpy.data.objects.new('a',me); S.collection.objects.link(o); reg(o,n,g)
        if sub: d=o.modifiers.new('s','SUBSURF'); d.levels=d.render_levels=sub
    for side in 'RL':
        m=1 if side=='R' else -1; sh,el,wr,pt,pm,cu,th=POSE[w][side]; X=lambda p:(p[0]*m,p[1],p[2])
        v,fs,_=A.arm(side,X(sh),X(el),X(wr),X(pt),X(pm),cu,s=.205,thumb=th); t=CLOTH[w]; t=t[side] if isinstance(t,dict) else t; put(v,A.bare(v,fs,X(sh),X(el),X(wr),t[1]-.12),'s_'+w,1); sv,sf=A.sleeve(X(sh),X(el),X(wr),t[0],t[1],t[2],seed=WHO.index(w)*2+(m>0),drop=t[3]); put(sv,sf,CL[w])
        if w=='nie': sv,sf=A.sleeve(X(sh),X(el),X(wr),(.09,.08,.068),.985,.002,seed=3); put(sv,sf,'cuff')
def light(t,loc,e,size=1,rot=(0,0,0),ang=.03):
    l=bpy.data.lights.new('l',t); l.energy=e
    if t=='AREA': l.size=size
    if t=='SUN': l.angle=ang
    if t in('SPOT',): l.spot_size=size; l.spot_blend=.25; l.shadow_soft_size=.05
    if t=='POINT': l.shadow_soft_size=.08
    o=bpy.data.objects.new('l',l); o.location=loc; o.rotation_euler=rot; S.collection.objects.link(o); return o
def aim(o,t): o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.07
room(); table(); clutter()
for k in WHO: x,y=SEAT[k]; f=math.atan2(-y,-x)-math.pi/2; chair(x*1.13,y*1.13,f,'dark','chairs',tall=1.12)
chair(0,-2.0,0,'must','seven')
for k in WHO: body(k,'bodies')
for k in WHO: arms(k,'arms')
for k in WHO: body(k,'heads',heads=True)
# ---- symbol sets, far away from the room ----
def stage(cx,g):
    cyl(cx,0,-.03,14,.06,'floor',g,v=96)
def sym_ai(cx,g):
    stage(cx,g); chair(cx,0,math.radians(198),'must',g,s=1.5)
    r=random.Random(4)
    for i in range(46):
        a=r.uniform(0,6.28); d=r.uniform(1.3,4.2); h=r.uniform(.05,.28)
        tube([(cx+r.uniform(-.22,.22),r.uniform(-.1,.12),r.uniform(.75,1.15)),(cx+math.cos(a)*.5,math.sin(a)*.5,r.uniform(.8,1.5)),(cx+math.cos(a)*.8,math.sin(a)*.8,h),(cx+math.cos(a+.5)*d*.7,math.sin(a+.5)*d*.7,.05),(cx+math.cos(a+r.uniform(-.8,.8))*d,math.sin(a)*d,.05),(cx+math.cos(a)*d*2.2,math.sin(a)*d*2.2,.05)],r.uniform(.018,.045),r.choice(['black','dark','ind','red','black']),g)
    box(cx,0,1.16,.62,.5,.46,'steel',g,rz=math.radians(18),bev=.05); 
    c,s=math.cos(math.radians(198)),math.sin(math.radians(198))
    for lx in(-.14,.14): cyl(cx+lx*.95,-.27,1.2,.075,.05,'glow',g,rx=math.pi/2,rz=math.radians(18)); cyl(cx+lx*.95,-.30,1.2,.03,.05,'black',g,rx=math.pi/2,rz=math.radians(18))
    for i in range(5): box(cx-.12+i*.06+.05,-.262,1.02,.02,.03,.07,'black',g,rz=math.radians(18))
def sym_split(cx,g):
    stage(cx,g)
    for i in range(6):   # a round table sawn into six, drifting apart
        a=math.radians(i*60+30); o=.42; pass
        me=bpy.data.meshes.new('w'); bm=bmesh.new(); ps=[(0,0)]+[(1.35*math.cos(math.radians(t)),1.35*math.sin(math.radians(t))) for t in range(-29,30,3)]
        lo=[bm.verts.new((*p,-.05)) for p in ps]; hi=[bm.verts.new((*p,.05)) for p in ps]; bm.faces.new(hi); bm.faces.new(lo[::-1])
        for k in range(len(ps)): bm.faces.new([lo[k],lo[(k+1)%len(ps)],hi[(k+1)%len(ps)],hi[k]])
        bm.normal_update(); bm.to_mesh(me); ob=bpy.data.objects.new('w',me); S.collection.objects.link(ob); z=.72+random.uniform(-.16,.2)
        ob.location=(cx+math.cos(a)*o,math.sin(a)*o,z); ob.rotation_euler=(random.uniform(-.12,.12),random.uniform(-.12,.12),a); reg(ob,'wood',g)
        X,Y=cx+math.cos(a)*(o+.85),math.sin(a)*(o+.85); cyl(X,Y,z/2,.05,z,'dark',g)
        X,Y=cx+math.cos(a)*(o+1.0),math.sin(a)*(o+1.0); cyl(X,Y,z+.4,.014,.75,'dark',g); 
        fl=box(X+.17,Y,z+.66,.34,.012,.2,['red','ind','must','moss','ter','grey'][i],g,ry=.05)
def sym_cage(cx,g):
    stage(cx,g); N=26
    for i in range(N):
        a=2*math.pi*i/N
        if 3.95<a<4.85: continue
        c,s=math.cos(a),math.sin(a); tube([(cx+c*1.15,s*1.15,0),(cx+c*1.15,s*1.15,.9),(cx+c*1.15,s*1.15,1.75),(cx+c*1.05,s*1.05,2.3),(cx+c*.5,s*.5,2.75),(cx,0,2.85)],.022,'black',g)
    for z in(.04,1.7): 
        t=tor(cx,0,z,1.15,.035,'black',g)
    tor(cx,0,3.02,.14,.03,'black',g,rx=math.pi/2)
    # door swung open
    for i in range(6): cyl(cx+.95+i*.13,-.95-i*.12,.86,.018,1.65,'red',g)
    for z in(.06,.86,1.68): box(cx+1.27,-1.25,z,.95,.04,.05,'red',g,rz=-.745)
    chair(cx,.1,math.pi+.35,'must',g,s=1.15)
def sym_candle(cx,g):
    stage(cx,g); cyl(cx,0,.05,.62,.06,'dark',g); cyl(cx,0,.42,.2,.7,'paper',g); ball(cx,0,.78,.21,.21,.06,'paper',g); cyl(cx,0,.86,.012,.12,'black',g); ball(cx,0,1.03,.07,.07,.19,'must',g)
    for a,h in[(0.3,.34),(1.6,.2),(2.9,.42),(4.4,.27),(5.3,.5)]: tube([(cx+math.cos(a)*.17,math.sin(a)*.17,.78),(cx+math.cos(a)*.215,math.sin(a)*.215,.7),(cx+math.cos(a)*.215,math.sin(a)*.215,.7-h),(cx+math.cos(a)*.21,math.sin(a)*.21,.66-h)],.03,'paper',g)
    for i in range(6): a=2*math.pi*i/6+.3; cyl(cx+math.cos(a)*1.5,math.sin(a)*1.5,.16,.09,.3,'paper',g); cyl(cx+math.cos(a)*1.5,math.sin(a)*1.5,.33,.01,.07,'black',g)
def sym_mirror(cx,g):
    stage(cx,g); 
    for x in(-.62,.62): box(cx+x,.5,1.2,.13,.13,2.3,'wood',g,bev=.02)
    for z in(.12,2.3): box(cx,.5,z,1.36,.15,.15,'wood',g,bev=.02)
    box(cx,.53,1.2,1.12,.02,2.05,'black',g)
    tor(cx,.5,1.35,.22,.012,'paper',g,rx=math.pi/2)
    r=random.Random(3)
    for i in range(11): a=2*math.pi*i/11; tube([(cx+.05,.51,1.35),(cx+math.cos(a)*.25,.51,1.35+math.sin(a)*.3),(cx+math.cos(a+.2)*.5,.51,1.35+math.sin(a+.15)*.75)],.007,'paper',g)
    chair(cx-.1,-.75,0,'must',g,s=1.2)
def sym_ladder(cx,g):
    stage(cx,g)
    for x in(-.3,.3): tube([(cx+x,-.4,0),(cx+x*.9,.2,2.2),(cx+x*.6,.9,4.6),(cx+x*.3,1.6,7)],.045,'must',g)
    for i in range(22): t=i/21; box(cx,-.4+2*t+.0*t,.25+6.6*t,.62*(1-.68*t),.05,.045,'must',g)
    for i in range(9): x=cx+random.uniform(-2.6,2.6); y=random.uniform(-.6,2.4); box(x,y,.2,.4,.4,.4 if abs(x-cx)>.6 else .02,'dark',g,rz=random.random())
SYM=dict(ai=sym_ai,split=sym_split,cage=sym_cage,candle=sym_candle,mirror=sym_mirror,ladder=sym_ladder)
for i,(k,f) in enumerate(SYM.items()): f(60+i*60,'sym_'+k)
SX={k:60+i*60 for i,k in enumerate(SYM)}
# pane light only for camera
for o in G['pane']: o.data.materials.clear(); m=bpy.data.materials.get('paneE') or bpy.data.materials.new('paneE'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); a=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value=1.; nt.links.new(e.outputs[0],a.inputs[0]); o.data.materials.append(m); o.visible_shadow=False; o.visible_diffuse=False
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; cam.sensor_fit='HORIZONTAL'
lights=[]
def setlights(kind,cx=0):
    for l in lights: bpy.data.objects.remove(l)
    lights.clear()
    if kind=='room':
        s=light('SUN',(0,0,5),4.2,ang=.02); s.rotation_euler=(Vector((.55,-.95,-.72))).to_track_quat('-Z','Y').to_euler(); lights.append(s)
        a=light('AREA',(-3.2,-3.2,3.9),190,1.2); aim(a,(0,.6,.9)); lights.append(a)
    else:
        a=light('SPOT',(cx-2.6,-2.6,5.2),1500,.62); aim(a,(cx,0,.6)); lights.append(a)
        b=light('AREA',(cx+4,-3,3),45,2); aim(b,(cx,0,.8)); lights.append(b)
        if kind=='candle': bpy.data.objects.remove(lights.pop(0)); p=light('POINT',(cx,-.02,1.35),160); lights.append(p)
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=int(os.environ.get('SP','20')); S.cycles.use_denoising=False; S.cycles.max_bounces=2; S.cycles.diffuse_bounces=1; S.cycles.use_adaptive_sampling=False; S.render.threads_mode='AUTO'; S.cycles.seed=1
S.render.film_transparent=True; S.view_settings.view_transform='Standard'
VL=S.view_layers[0]; VL.use_pass_normal=True; VL.use_pass_position=True; VL.use_pass_diffuse_color=True; VL.use_pass_object_index=True; VL.use_pass_z=True
i=1
for g in G.values():
    for o in g: o.pass_index=i; i+=1
for i,o in enumerate(G['arms']): o.pass_index=20000+i   # ink.py knows arms by this number
im=S.render.image_settings
try: im.media_type='MULTI_LAYER_IMAGE'
except Exception: pass
im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='32'; im.exr_codec='ZIP'
ALL=set(G)
def shot(name,loc,tgt,fov,wh,vis,cast=(),L='room',cx=0,roll=0):
    if want and name not in want: return
    setlights(L,cx); co.location=loc; aim(co,tgt); 
    if roll: co.rotation_euler.rotate_axis('Z',roll)
    cam.angle=math.radians(fov); S.render.resolution_x=int(wh[0]*SC); S.render.resolution_y=int(wh[1]*SC); S.render.resolution_percentage=100
    for g,os_ in G.items():
        on=g in vis or g in cast
        for o in os_: o.hide_render=not on; o.visible_camera=g in vis
    bpy.context.view_layer.update(); S.render.filepath=OUT+name; bpy.ops.render.render(write_still=True)
    pr=lambda p:world_to_camera_view(S,co,Vector(p))
    pos={}
    for k in WHO:
        x,y=SEAT[k]; a=pr((x,y,1.0)); b=pr((x,y,1.1)); top=pr((x,y,.80)); pos[k]=[round(a.x,4),round(1-a.y,4),round(abs(b.y-a.y)*wh[1]/wh[0]*10,4),round(a.z,3)]
    P=json.load(open('pos.json')) if os.path.exists('pos.json') else {}; P[name]=dict(wh=wh,seats=pos); json.dump(P,open('pos.json','w')); print('DONE',name,flush=True)
back=['room','ceil','pane','chairs','bodies','arms']; tb=['table','arms']
POV=((0,-3.35,1.72),(0,.75,1.12),63,(2000,1125))
shot('pov',*POV,back,['table'])
shot('povT',*POV,tb,back)
PM=((0,-3.5,3.55),(0,.30,.98),50,(1000,1300))
shot('povm',*PM,back,['table']); shot('povmT',*PM,tb,back)
WD=((1.7,-4.95,2.75),(-.1,.5,1.0),64,(2000,1125))
shot('wide',*WD,back,['table','seven']); shot('wideT',*WD,['table','seven','arms'],back)
shot('over',(0,-.45,6.3),(0,-.25,.7),50,(1600,1200),['room','table','chairs','heads','seven','arms'])
OP=((0,-2.35,1.12),(0,2,1.42),56,(1800,1100))
shot('opp',*OP,['room','ceil','pane'],['table']); shot('oppT',*OP,['table'],['room'])
OT=((-1.75,-1.35,1.5),(1.55,1.9,1.35),54,(1500,1200))
shot('ots',*OT,['room','ceil','pane'],['table']); shot('otsT',*OT,['table'],['room'])
shot('shelfL',(-1.2,.3,1.4),(-4.4,.9,1.75),58,(1200,1200),['room','ceil','pane'])
shot('shelfR',(1.0,-.6,1.4),(4.4,-1.3,1.9),58,(1200,1200),['room','ceil','pane'])
shot('win',(.6,-.6,1.2),(-1.7,3.6,2.1),62,(1200,1200),['room','ceil','pane'])
shot('chair',(1.15,-4.35,1.75),(-.05,-1.3,.72),52,(1200,1400),['room','ceil','pane','table','seven'])
shot('still',(-.55,-1.5,1.32),(.05,.25,.80),42,(1600,900),['room','ceil','pane','table','chairs'])
sy=dict(ai=((0,-4.0,1.9),(0,0,.85),44),split=((.0,-4.6,3.1),(0,.1,.62),46),cage=((-.7,-5.2,2.0),(0.1,0,1.4),46),candle=((0,-3.4,1.5),(0,0,.62),50),mirror=((.9,-4.0,1.9),(0,0,1.1),46),ladder=((.3,-4.6,1.0),(0,.4,2.3),58))
for k,(l,t,f) in sy.items():
    c=SX[k]; shot('sym-'+k,(l[0]+c,l[1],l[2]),(t[0]+c,t[1],t[2]),f,(1600,1200),['sym_'+k],L='candle' if k=='candle' else 'spot',cx=c)
