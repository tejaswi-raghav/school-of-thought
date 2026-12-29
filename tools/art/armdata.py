# Takes the two arms out of the MakeHuman base body (assets CC0 1.0, github.com/makehumancommunity/makehuman) into arm.npz.
import json,numpy as np,sys
D=sys.argv[1]; V=[];F=[];g=None
for l in open(D+'/3dobjs/base.obj'):
    p=l.split()
    if not p: continue
    if p[0]=='v': V.append([float(a) for a in p[1:4]])
    elif p[0]=='g': g=p[1]
    elif p[0]=='f' and g=='body': F.append([int(a.split('/')[0])-1 for a in p[1:]])
V=np.array(V); S=json.load(open(D+'/rigs/default.mhskel')); W=json.load(open(D+'/rigs/default_weights.mhw'))['weights']
B=['upperarm01','upperarm02','lowerarm01','lowerarm02','wrist']+[f'metacarpal{i}' for i in range(1,5)]+[f'finger{i}-{j}' for i in range(1,6) for j in(1,2,3)]
out={}
for s in 'LR':
    w=np.zeros((len(V),len(B))); 
    for i,b in enumerate(B):
        for v,x in W[f'{b}.{s}']: w[v,i]=x
    t=w.sum(1); keep=t>.45; f=[q for q in F if all(keep[q])]; u=np.unique([v for q in f for v in q]); m=-np.ones(len(V),int); m[u]=range(len(u))
    out['v'+s]=V[u].astype(np.float32); out['w'+s]=(w[u]/t[u,None]).astype(np.float32); out['f'+s]=np.array([m[q] if len(q)==4 else list(m[q])+[-1] for q in f],np.int16)
    out['h'+s]=np.array([V[S['joints'][S['bones'][f'{b}.{s}']['head']]].mean(0) for b in B],np.float32); out['t'+s]=np.array([V[S['joints'][S['bones'][f'{b}.{s}']['tail']]].mean(0) for b in B],np.float32)
np.savez_compressed('arm.npz',bones=B,**out); print({k:v.shape for k,v in out.items()})
