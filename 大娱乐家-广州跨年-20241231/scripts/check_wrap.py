import numpy as np
from wrap_path import raw
def pair(k,half):
    p=np.array([raw(t,k)[:2] for t in np.linspace(0,1,1801)])
    v=np.gradient(p,axis=0)
    n=np.column_stack([-v[:,1],v[:,0]])/np.linalg.norm(v,axis=1)[:,None]
    return p+half*n,p-half*n
def inside(edge,p):
    a=edge;b=np.roll(a,-1,axis=0)
    d=b-a
    ok=[]
    for block in np.array_split(p,36):
        x,y=block.T
        test=((a[:,1,None]>y)!=(b[:,1,None]>y)) & (x<a[:,0,None]+(y-a[:,1,None])*d[:,0,None]/(d[:,1,None]+1e-15))
        ok.extend(test.sum(0)%2)
    return sum(ok)
p=np.vstack(pair(3,.43))
for edge in pair(2,.45):
    print('inside return',inside(edge,p),len(p))
    print('minimum XY rail spacing',min(np.linalg.norm(edge[None,:,:]-q[:,None,:],axis=2).min() for q in np.array_split(p,36)))
