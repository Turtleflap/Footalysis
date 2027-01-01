import json,numpy as np
def app(H,X):X=np.asarray(X,float).reshape(-1,2);q=np.c_[X,np.ones(len(X))]@np.asarray(H).T;return q[:,:2]/q[:,2:]
def ball(d,G,K):                                                      # finn den mest truverdige ballbanen: høg skår og mogleg fart
    N=[]
    for a,k in enumerate(K):
        if G[k] is None:continue
        for x,y,s in d["D"][str(k)]["ball"]:
            p=app(np.linalg.inv(G[k]),[[x,y]])[0]
            if s>=.2 and abs(p[0])<53 and abs(p[1])<33.3:N.append((a,p,s))
    if not N:return [None]*len(K)
    V=[];B=[]
    for i,(a,p,s) in enumerate(N):
        v,b=s,-1
        for j in range(i-1,-1,-1):
            da=a-N[j][0]
            if da==0:continue
            if da>25:break
            q=np.linalg.norm(p-N[j][1])
            if q<=3.2*da+.8 and V[j]+s-.012*q-.02*(da-1)>v:v,b=V[j]+s-.012*q-.02*(da-1),j
        V.append(v);B.append(b)
    i=int(np.argmax(V));P={}
    while i>=0:P[N[i][0]]=N[i][1];i=B[i]
    A=sorted(P);o=[None]*len(K)
    for a,b in zip(A,A[1:]):
        if b-a<=16:
            for t in range(a,b+1):o[t]=P[a]+(P[b]-P[a])*(t-a)/(b-a)
    return o

B10=json.load(open("data/ball10.json"))
def bane(a,d,G,K):                                                    # ballen ti gonger i sekundet: kontrollert bane der han finst, modellen sin bane elles
    o=[None if p is None else np.r_[p,0.] for p in ball(d,G,K)];k=B10.get(str(a),[])
    A=[i for i,p in enumerate(k) if p is not None]
    for i in range(len(o)):
        if i<len(k) and A and A[0]<=i<=A[-1]:o[i]=None if k[i] is None else np.array((list(k[i])+[0.])[:3],float)
    return o
def lokal(H,x,y):                                                     # piksel per meter langs biletet, og kor flat bakken ser ut
    e=.05;p=app(H,[[x,y],[x+e,y],[x,y+e]]);J=np.c_[p[1]-p[0],p[2]-p[0]]/e;s=np.linalg.svd(J,compute_uv=False);return p[0],s[0],min(s[1]/s[0],1)
