# Arms with real joints. Everything is worked out in the sitter's own frame: x his right, y towards the table, z up.
import numpy as np,os
D=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'arm.npz')); B=[str(b) for b in D['bones']]; I={b:i for i,b in enumerate(B)}
u=lambda v:np.asarray(v,float)/np.linalg.norm(v)
TO=np.array([[-1,0,0],[0,0,1],[0,1,0.]])   # MakeHuman (X left, Y up, Z front) -> sitter
def rot(k,a):
    k=u(k); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def frame(d,n): d=u(d); n=u(n-np.dot(n,d)*d); return np.stack([d,np.cross(n,d),n],1)
def arm(side,sh,el,wr,point,palm,curl,s=.155,thumb=(.1,.1,.1),spread=0.,hand=1.):
    """side R/L; joints in metres; point: where the hand points; palm: where the palm faces; curl: per finger (index..little) three bends in radians."""
    v=D['v'+side]@TO.T; w=D['w'+side]; h=D['h'+side]@TO.T; t=D['t'+side]@TO.T
    sh,el,wr=map(np.array,(sh,el,wr)); J=lambda b:h[I[b]]
    # hand
    d0=u((J('finger3-1')+J('finger4-1'))/2-J('wrist')); a0=u(J('finger2-1')-J('finger5-1')); n0=u(np.cross(d0,a0)); tip=t[I['finger3-3']]-J('finger3-1')
    if np.dot(tip,n0)<0 and abs(np.dot(tip,n0))>.02: n0=-n0
    if side=='L': pass
    H=frame(point,np.array(palm,float))@frame(d0,n0).T; sg=s*hand
    M={}  # bone -> (A, origin rest, origin target)
    wh=J('wrist'); M['wrist']=(H*sg,wh,wr)
    for i in range(1,5): M[f'metacarpal{i}']=M['wrist']
    for f in range(1,6):
        A,o0,o1=M['wrist']; bends=thumb if f==1 else curl[f-2]; R=np.eye(3)
        ax0=u(np.cross(n0,u(t[I[f'finger{f}-3']]-J(f'finger{f}-1')))) if f>1 else u(np.cross(n0,d0)*.35+n0*(.9 if np.dot(np.cross(n0,d0),a0)>0 else -.9))
        P=wr+H*sg@(J(f'finger{f}-1')-wh)
        if f>1: R=rot(n0,spread*(f-3.5)*(1 if np.dot(np.cross(n0,d0),a0)>0 else -1))
        for j in(1,2,3):
            b=f'finger{f}-{j}'; R=R@rot(ax0,-bends[j-1] if f>1 else bends[j-1]); M[b]=(H@R*sg,J(b),P); P=P+H@R@(t[I[b]]-J(b))*sg
    # limbs: bend plane from shoulder, elbow, wrist
    e0,s0=J('lowerarm01'),J('upperarm01'); pl0=u(np.cross(e0-s0,wh-e0)); pl=u(np.cross(el-sh,wr-el))
    def limb(p0,q0,p,q,n,n1): S=np.diag([np.linalg.norm(q-p)/np.linalg.norm(q0-p0),s,s]); return frame(q-p,n1)@S@frame(q0-p0,n).T
    U=limb(s0,e0,sh,el,pl0,pl); Lw=limb(e0,wh,el,wr,pl0,pl)
    # half the turn of the wrist happens in the forearm
    ref=H@pl0; d=u(wr-el); ref=u(ref-np.dot(ref,d)*d); c=u(pl-np.dot(pl,d)*d); mid=c+ref if np.linalg.norm(c+ref)>.3 else np.cross(d,c)
    L2=limb(e0,wh,el,wr,pl0,u(mid))
    for b in('upperarm01','upperarm02'): M[b]=(U,s0,sh)
    M['lowerarm01']=(Lw,e0,el); M['lowerarm02']=(L2,e0,el)
    out=np.zeros_like(v,float)
    for i,b in enumerate(B): A,o0,o1=M[b]; out+=w[:,i:i+1]*((v-o0)@A.T+o1)
    f=[[int(k) for k in q if k>=0] for q in D['f'+side]]
    handw=w[:,4:].sum(1)
    return out,f,handw
def path(sh,el,wr,n=60,r=.28):
    """shoulder to wrist with a rounded elbow"""
    sh,el,wr=map(np.array,(sh,el,wr)); a=el+(sh-el)*r; b=el+(wr-el)*r; T=np.linspace(0,1,n); P=[]
    for x in T:
        if x<.4: P.append(sh+(a-sh)*x/.4)
        elif x<.6: q=(x-.4)/.2; P.append((1-q)**2*a+2*q*(1-q)*el+q*q*b)
        else: P.append(b+(wr-b)*(x-.6)/.4)
    return np.array(P)
def sleeve(sh,el,wr,rad,end=1.,folds=.012,seed=0,drop=0.,m=40,thick=.012,wave=40):
    """cloth over the arm. rad: radii at shoulder, elbow, cuff. drop: how far a wide cuff hangs."""
    P=path(sh,el,wr,90); K=int(90*end); P=P[:K]; T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; rg=np.random.default_rng(seed); ph=rg.random(8)*6.28
    x=np.linspace(0,end,K); R=np.interp(x,[0,.5,1],rad); vs=[]; up=np.array([0,0,1.])
    for i in range(K):
        a=u(np.cross(T[i],up)); b=np.cross(a,T[i]); near=np.exp(-((x[i]-.5)/.13)**2); cuff=np.exp(-((x[i]-end)/.12)**2); top=np.exp(-(x[i]/.16)**2)
        for j in range(m):
            q=2*np.pi*j/m
            # folds run round the elbow and gather at the cuff; long ones fall along the upper arm
            w=(.35+near*1.5+cuff*.7)*np.sin(x[i]*wave+2.2*np.sin(q+ph[0])+ph[1])*(.55+.45*np.sin(q*1+ph[2]))+.55*np.sin(3*q+ph[3]+5*x[i])*(1-near*.5)
            r=R[i]+folds*w; c=P[i]+a*np.cos(q)*r+b*np.sin(q)*r
            if drop: c=c-up*drop*max(0,-np.sin(q))*np.clip((x[i]-.5)/(end-.5),0,1)**1.5
            vs.append(c)
    # turn the edge back inside, so the cuff has thickness and a dark opening
    vs=np.array(vs); last=vs[-m:]; cen=P[-1]
    for k_,back in((1-thick/R[-1]*1.2,0.),(.80,.05),(.7,.14)): vs=np.vstack([vs,cen+(last-cen)*k_-T[-1]*back])
    first=vs[:m]; vs=np.vstack([vs,[P[0]-T[0]*R[0]*.4]]); n=K+3; f=[[i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j] for i in range(n-1) for j in range(m)]+[[len(vs)-1,(j+1)%m,j] for j in range(m)]
    return vs,f
def bare(v,f,sh,el,wr,start):
    """drop the skin that is under cloth, so a shoulder cannot poke through"""
    P=path(sh,el,wr,90); t=np.array([np.argmin(((P-q)**2).sum(1)) for q in v])/89
    return [q for q in f if min(t[k] for k in q)>=start]
flat=((.02,.05,.03),)*4
rest=((.12,.22,.12),(.15,.28,.15),(.18,.32,.18),(.22,.36,.2))
fist=((1.25,1.6,.9),(1.3,1.65,.95),(1.35,1.65,.95),(1.4,1.6,.9))
loose=((.5,.75,.4),(.6,.85,.5),(.7,.95,.5),(.75,.95,.5))
half=((.25,.35,.2),(.35,.45,.3),(.45,.5,.3),(.5,.5,.3))
drape=((.30,.30,.15),(.34,.34,.18),(.38,.36,.2),(.42,.4,.2))
