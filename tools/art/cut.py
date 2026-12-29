import glob,json,numpy as np,cv2
from scipy import ndimage as nd
D='/tmp/claude-tool-results/fc30d58f-7c7b-575b-8085-a0b596d7baf7/'
S={'soc':'d5b0f615','nie':'7408824d','kri':'20193701','mar':'5312050a','lao':'8458d853','viv':'e371c902'}
NAMES=['front','three','side','e1','e2','e3','e4','e5']
SKIN={'soc':(214,158,120),'nie':(226,178,142),'kri':(196,142,100),'mar':(214,160,118),'lao':(226,186,138),'viv':(176,118,78)}
rng=np.random.default_rng(3); K=3; meta={}
def smooth(h,w,s):
    n=nd.gaussian_filter(rng.random((h,w)),s); return (n-n.min())/(n.max()-n.min())
for who,k in S.items():
    im=cv2.imread(glob.glob(D+'*'+k+'*')[0])[...,::-1].astype(np.float32)
    im=im[48:742,303:1224] if who!='viv' else im[28:762,92:1440]
    bg=np.median(im[im.mean(2)>200],axis=0); im=np.clip(im*(np.array([239,229,206])/bg),0,255)
    lum=im.mean(2); sat=im.max(2)-im.min(2)
    ink=(lum<188)|(np.abs(im-[239,229,206]).max(2)>44)
    lab,n=nd.label(nd.binary_dilation(ink,iterations=3)); 
    bx=[(i+1,s) for i,s in enumerate(nd.find_objects(lab)) if (s[0].stop-s[0].start)>150 and (s[1].stop-s[1].start)>90]
    # hand on viv sheet is separate: merge
    top=sorted([b for b in bx if b[1][0].start<150],key=lambda b:b[1][1].start); bot=sorted([b for b in bx if b[1][0].start>=150],key=lambda b:b[1][1].start)
    print(who,len(top),len(bot),[(b[1][1].start,b[1][1].stop,b[1][0].start,b[1][0].stop) for b in top+bot])
    for name,(l,s) in zip(NAMES,top[:3]+bot[:5]):
        y0,y1,x0,x1=max(0,s[0].start-3),s[0].stop+3,max(0,s[1].start-3),s[1].stop+3
        c=im[y0:y1,x0:x1]; m=(lab[y0:y1,x0:x1]==l)&ink[y0:y1,x0:x1]
        # silhouette: close gaps, fill holes
        p=12; mm=np.pad(m,p); r=9 if who!='viv' else 11
        cl=cv2.morphologyEx(mm.astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2))
        cl[-p-2:-p,:]|=0; f=nd.binary_fill_holes(cl)
        # seal bottom so the chest fills
        g=f.copy(); rows=np.where(f.any(1))[0]; yb=rows[-1]-5; xs=np.where(f[yb-14:yb+1].any(0))[0]; g[yb,xs[0]:xs[-1]]=1; f=nd.binary_fill_holes(g)
        f=nd.binary_opening(f,iterations=1)[p:-p,p:-p]|m
        h,w=f.shape; big=cv2.resize(c,(w*K,h*K),interpolation=cv2.INTER_CUBIC); a=cv2.resize(f.astype(np.float32),(w*K,h*K),interpolation=cv2.INTER_CUBIC)
        a=np.clip((cv2.GaussianBlur(a,(0,0),2.2)-.42)/.2,0,1)
        L=big.mean(2); L=L+1.1*(L-cv2.GaussianBlur(L,(0,0),3)); pass
        flat=cv2.morphologyEx(cv2.GaussianBlur(big,(0,0),2),cv2.MORPH_CLOSE,np.ones((13,13)))  # colour without lines
        fl=np.maximum(flat.mean(2),60); inkA=np.clip((.76-L/fl)/.30,0,1); paper=np.clip((flat.mean(2)-186)/22,0,1)[...,None]
        base=flat*(1-paper)+np.array([247,240,222])*paper
        H,Wd=h*K,w*K; yy,xx=np.mgrid[0:H,0:Wd]
        cxm=np.average(np.arange(Wd),weights=a[:int(H*.6)].sum(0)); r1=name in('front','three','side')
        fy=(.37 if r1 else .42) + (.05 if who in('lao','viv') else 0); fx=cxm+{'three':.05,'side':.13}.get(name,0)*Wd*(-1 if who=='viv' and name=='side' else 1)
        rad=((xx-fx)/(Wd*(.235 if r1 else .3)))**2+((yy-fy*H)/(H*(.25 if r1 else .30)))**2
        nz=smooth(H,Wd,26); w0=np.clip((1.12+.5*(nz-.5)-rad)/.12,0,1)
        neck=np.clip(1-((xx-fx+ (0 if name!='side' else .1*Wd))/(Wd*.16))**2-((yy-.68*H)/(H*.16))**2,0,1)>0
        w0=np.maximum(w0,nd.gaussian_filter(neck.astype(float),4)*.95)
        if who=='viv': w0=np.ones_like(w0)
        if who=='soc': w0=np.maximum(w0,(yy>.72*H)*1.) 
        shade=.72+.28*np.clip(smooth(H,Wd,60)*.6+ (xx-fx)/(Wd*.5)*-.5+.4,0,1)
        beard=1.
        if who in('soc','lao','kri'):   # leave pale hair and beard as paper
            if who!='kri': w0=w0*np.clip((.52*H-yy)/(.04*H)+(yy>.70*H)*9*(who=='soc'),0,1)
            else: w0=w0*np.clip((yy-.17*H)/(.05*H),0,1)
        if who=='lao': w0=w0*np.clip((yy-.17*H)/(.04*H),0,1)
        sk=np.array(SKIN[who]); amt=(w0*paper[...,0]*(1. if who in('viv','kri') else .72))[...,None]
        tint=np.array([247,240,222])*(1-(1-sk/247.)*(1.6-shade)[...,None]*1.12) ; base=base*(1-amt)+np.minimum(tint,247)*amt
        out=base*(1-inkA[...,None])+np.array([33,30,25])*inkA[...,None]
        rgba=np.dstack([np.clip(out,0,255),a*255]).astype(np.uint8)
        cv2.imwrite(f'cut/{who}-{name}.png',rgba[...,[2,1,0,3]]); meta[f'{who}-{name}']=[Wd,H]
json.dump(meta,open('cut/meta.json','w'))
