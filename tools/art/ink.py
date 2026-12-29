import OpenEXR,numpy as np,cv2,sys,glob,os
from scipy import ndimage as nd
INK=np.array([33,30,25.]); PAPER=np.array([244,236,216.])
FADE=(1.40,1.50)   # metres from the middle of the table
def load(f):
    e={}
    for p in OpenEXR.File(f).parts:
        for k,v in p.channels.items(): e[p.name()+'/'+k if '.' not in k else k]=v
    d={}
    def find(n):
        for k in e:
            if k.split('.')[-1]==n or k.endswith(n): return e[k].pixels
    names=list(e)
    g=lambda key:next((e[k].pixels for k in names if key.lower() in k.lower()),None)
    return e,names,g
def noise(h,w,s,rng): 
    n=cv2.resize(rng.random((max(2,int(h/s)+2),max(2,int(w/s)+2))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC); return n
def ink(f,out,layer=False,seed=1,mode='room',q=82):
    E={}
    for p in OpenEXR.File(f).parts:
        for k_,v in p.channels.items(): E[k_.replace('ViewLayer.','')]=v.pixels
    st=lambda n:np.dstack([E[n+'.'+a] for a in 'XYZ']) if n+'.X' in E else E[n]
    comb=E['Combined']; al=comb[...,3]; N=st('Normal'); pos=st('Position'); col=E['Diffuse Color'][...,:3]; z=E['Depth.Z'].astype(np.float32); idx=E['Object Index.X']
    H,W=z.shape; k=W/1600.; rng=np.random.default_rng(seed); u=cv2.resize
    up=2 if W<1300 else 1
    lin=comb[...,:3]; hit=al>.5
    lum=lin.mean(2)/np.maximum(col.mean(2),.03); emis=hit&(col.mean(2)<.002)
    lum=cv2.bilateralFilter(np.clip(lum,0,3).astype(np.float32),7,.35,4); lum=cv2.GaussianBlur(lum,(0,0),1.3*k+.4)
    zf=np.where(hit,np.minimum(z,60),60)
    # contours
    gz=np.maximum(np.abs(zf-np.roll(zf,1,1)),np.abs(zf-np.roll(zf,1,0)))/np.maximum(zf,.5)
    curv=np.maximum(np.abs(np.roll(zf,1,1)+np.roll(zf,-1,1)-2*zf),np.abs(np.roll(zf,1,0)+np.roll(zf,-1,0)-2*zf))/np.maximum(zf,.5)
    gn=np.maximum(np.linalg.norm(N-np.roll(N,1,1),axis=2),np.linalg.norm(N-np.roll(N,1,0),axis=2))
    gi=(idx!=np.roll(idx,1,1))|(idx!=np.roll(idx,1,0))
    heavy=(curv>.035); thin=(gn>.35)|(gi&(curv>.0009))|(gi&(np.abs(col-np.roll(col,1,1)).max(2)+np.abs(col-np.roll(col,1,0)).max(2)>.03))
    far=np.clip((zf-3)/7,0,1)
    def grow(m,r): return np.clip((r+.6-nd.distance_transform_edt(~m)),0,1)
    wv=noise(H,W,42*k,rng)
    L1=grow(heavy,1.0*k+1.6*k*wv); L2=grow(thin,(.15*k+.95*k*noise(H,W,30*k,rng))*(1-.45*far))
    L2=L2*(1-.5*far)
    line=np.maximum(L1,L2)
    # tone -> pen strokes. Direction follows the surface.
    tone=np.clip(lum/(.95 if mode=='room' else 1.0),0,1)**.62
    n=N/np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-6); ax=np.abs(n).argmax(2)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); wob=(noise(H,W,120*k,rng)-.5)*16*k+(noise(H,W,26*k,rng)-.5)*2.6*k
    curve=(n[...,0]*18+n[...,2]*10)*k
    def strokes(ang,sp,t,ph=0):
        a=np.radians(ang); c=(xx*np.sin(a)-yy*np.cos(a)+wob+curve+ph); al_=xx*np.cos(a)+yy*np.sin(a)
        d=np.abs(((c/sp)%1)-.5)*2; row=np.floor(c/sp)
        br=np.sin(al_/(34*k)+row*2.4)+.5*np.sin(al_/(13*k)+row*5.1)   # strokes lift off the page
        width=np.clip(t,0,1)
        return np.clip((width*.92-d*1.0+ (br*.07))*sp*.55+.25,0,1)*(t>.02)
    A=np.choose(ax,[62,-38,8]); B=np.choose(ax,[-28,48,-24]); sp=5.4*k*(1-.12*far)
    dark=1-tone
    h1=np.zeros((H,W)); h2=h1.copy(); h3=h1.copy()
    for a in(62,-38,8): h1=np.where(A==a,strokes(a,sp,(dark-.24)*1.35),h1)
    for b in(-28,48,-24): h2=np.where(B==b,strokes(b,sp*1.08,(dark-.50)*1.5,3),h2)
    h3=strokes(88,sp*.95,(dark-.68)*1.9,7)
    solid=np.clip((dark-.80)/.06+ (noise(H,W,7*k,rng)-.5)*1.6,0,1)
    I=np.maximum.reduce([line,h1,h2,h3,solid])
    speck=(rng.random((H,W))<.0009*np.clip(dark*2,0,1)); I=np.maximum(I,grow(speck,.6*k))
    I=np.where(emis,np.maximum(L1,L2)*1.0,I); I=np.where(hit,I,L1 if layer else 1.)
    I=cv2.GaussianBlur(I.astype(np.float32),(0,0),.55)
    # spot colour, printed slightly off register
    c=np.clip(col,0,1)**(1/2.2)*255; c=np.where(emis[...,None],np.array([252,240,205.]),c)
    sh=int(round(2*k)); c=np.roll(c,(sh,-sh),(0,1)); c=cv2.GaussianBlur(c.astype(np.float32),(0,0),1.1*k)
    wash=.80+.22*noise(H,W,150*k,rng)+.10*noise(H,W,22*k,rng); hi=np.clip((tone-.93)/.07,0,1)*.42
    amt=np.clip(wash,0,1)*(1-hi); c=PAPER*(1-amt[...,None])+c*amt[...,None]
    c=c*(1-.20*np.clip((dark-.3)*1.6,0,1)[...,None]*np.array([.75,.9,1.]))
    rgb=c*(1-I[...,None])+INK*I[...,None]
    if layer:
        a=np.clip(cv2.GaussianBlur((nd.binary_dilation(hit,iterations=max(1,int(1.4*k)))).astype(np.float32),(0,0),.7),0,1); 
        # Upper arms belong behind the drawn figure: fade them out at the elbow. The same arm is on the back plate, so nothing jumps.
        near=nd.distance_transform_edt(~hit,return_distances=False,return_indices=True); ar=idx[tuple(near)]>=20000; hz=np.hypot(pos[...,0],pos[...,1])[tuple(near)]
        a=a*np.where(ar,np.clip((FADE[1]-hz)/(FADE[1]-FADE[0]),0,1),1)
        rgb=np.where((~hit)[...,None],INK,rgb); cv2.imwrite(out+'.webp',np.dstack([rgb[...,::-1],a*255]).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q])
    else: cv2.imwrite(out+'.webp',rgb[...,::-1].clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q])
if __name__=='__main__':
    os.makedirs('plates',exist_ok=True)
    for f in sorted(glob.glob('exr/*.exr')):
        n=os.path.basename(f)[:-4]
        if len(sys.argv)>1 and n not in sys.argv[1].split(','): continue
        ink(f,'plates/'+n,layer=n in('povT','povmT','wideT','oppT','otsT'),mode='sym' if n.startswith('sym') else 'room'); print(n,os.path.getsize('plates/'+n+'.webp'))
