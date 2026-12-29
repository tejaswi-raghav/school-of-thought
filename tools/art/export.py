import cv2,json,numpy as np,os,glob
O='/home/claude/school-of-thought/public/art/'; os.makedirs(O,exist_ok=True)
HW=dict(soc=(215,163),nie=(180,140),kri=(185,134),mar=(195,152),lao=(172,138),viv=(173,135)); M={}
# Socrates' small heads have no shoulders on the sheet: set them on the shoulders of his front drawing
f=cv2.imread('cut/soc-front.png',-1).astype(np.float32)
for e in('e1','e2','e3','e4','e5'):
    h=cv2.imread(f'cut/soc-{e}.png',-1); k=215/163*.985; h=cv2.resize(h,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC).astype(np.float32); hh=int(h.shape[0]*.885); h=h[:hh]
    H,W=f.shape[:2]; c=np.zeros_like(f); b=f.copy(); b[:int(H*.60)]=0
    # keep shoulders above the cut, drop the old head
    yy,xx=np.mgrid[0:H,0:W]; keep=(yy>H*.60)|((yy>H*.5)&(np.abs(xx-W*.47)>W*.30)); b=f*keep[...,None]
    x0=int(W*.475-h.shape[1]*.5); y0=int(H*.765-h.shape[0]); c[:]=b
    ys=slice(max(0,y0),y0+h.shape[0]); src=h[max(0,-y0):]; xs=slice(max(0,x0),min(W,x0+h.shape[1])); src=src[:,max(0,-x0):max(0,-x0)+xs.stop-xs.start]; a=src[...,3:]/255
    fade=np.clip((src.shape[0]-np.arange(src.shape[0]))/26.,0,1)[:,None,None]; a=a*fade; reg=c[ys,xs]; ra=reg[...,3:]/255; oa=a+ra*(1-a); reg[...,:3]=np.where(oa>0,(src[...,:3]*a+reg[...,:3]*ra*(1-a))/np.maximum(oa,1e-4),0); reg[...,3:]=oa*255
    cv2.imwrite(f'cut/socb-{e}.png',c.clip(0,255).astype(np.uint8))
for w in HW:
    for i,p in enumerate(['front','three','side','e1','e2','e3','e4','e5']):
        s=f'cut/socb-{p}.png' if w=='soc' and i>2 else f'cut/{w}-{p}.png'; im=cv2.imread(s,-1); row=0 if i<3 or w=='soc' else 1
        hw=HW[w][row]*3; H,W=im.shape[:2]; tgt=330.; k=min(1,tgt/hw); out=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
        cv2.imwrite(O+f'{w}-{p}.webp',out,[cv2.IMWRITE_WEBP_QUALITY,80]); M[f'{w}-{p}']=[round(W/hw,3),round(H/hw,3)]
def plate(n,w,q=74):
    im=cv2.imread(f'plates/{n}.webp',-1); k=w/im.shape[1]; im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA) if k<1 else im; cv2.imwrite(O+n+'.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q])
for f_ in glob.glob('plates/*.webp'):
    n=os.path.basename(f_)[:-5]; plate(n,2000 if n[:3] in('pov','wid') else 1400 if n!='povm' else 1000)
# ink overlays for close-ups
rng=np.random.default_rng(5); S=1200; yy,xx=np.mgrid[0:S,0:S].astype(np.float32); dx,dy=xx-S*.5,yy-S*.56; r=np.hypot(dx,dy); a=np.arctan2(dy,dx)
def ns(s): return cv2.resize(rng.random((S//s+2,S//s+2)).astype(np.float32),(S,S),interpolation=cv2.INTER_CUBIC)
N=150; j=rng.random(N); jj=rng.random(N); t=(a/(2*np.pi)+.5)*N+(ns(60)-.5)*.35; ix=np.floor(t).astype(int)%N; d=np.abs(t%1-.5)*2
rays=np.clip(((r-(250+260*j[ix]))/(420+300*jj[ix])).clip(0,1)**.8*1.25-d+(ns(9)-.5)*.25,0,.12)/.12
hat=np.zeros((S,S)); dark=np.clip(1.15-yy/S*1.25+(ns(300)-.5)*.5,0,1)
for an,sp,th in((58,11,.15),(-34,12,.42),(12,10,.66)):
    q=np.radians(an); c=(xx*np.sin(q)-yy*np.cos(q)+(ns(120)-.5)*26)/sp; e=np.abs(c%1-.5)*2; hat=np.maximum(hat,np.clip(((dark-th)*1.5-e+.1)*4,0,1)*(dark>th))
for n,m in(('rays',rays),('night',hat)):
    im=np.dstack([np.full((S,S),25),np.full((S,S),30),np.full((S,S),33),m*255]).astype(np.uint8); cv2.imwrite(O+n+'.webp',cv2.GaussianBlur(im,(0,0),.6),[cv2.IMWRITE_WEBP_QUALITY,70])
json.dump(M,open('figs.json','w')); print(json.dumps(M)); print(sum(os.path.getsize(x) for x in glob.glob(O+'*'))//1024,'KB')
