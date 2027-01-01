import sys,importlib;sys.path.insert(0,".");from render import *
TXT=json.load(open("data/web_en.json"));SIDE={"1":[(0,"BRA",-1)],"2":[(0,"BRA",1)],"3":[(0,"BRA",1)],"4":[(0,"BRA",1)],"5":[(0,"NOR",-1)]};dm=lambda v:int(round(float(v)*10))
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
out={}
for a in sys.argv[1:]:
    k=importlib.import_module("k"+a);C=Clip(a,SIDE[a]);d=C.d;m=len(C.K);T=[];E=TXT[a];t0,t1=E["span"];j0,j1=int(t0*10),min(int(t1*10),m-1);J=list(range(j0,j1+1,2))
    vis=[];                                                           # same utval som i videoen
    for j in J:
        s={}
        for q in("BRA","NOR"):
            X,_=C.at(j,q)
            for n,t in enumerate(C.T):
                if t["team"]==q and t["i"][0]<=j<=t["i"][-1]:
                    p=t["p"][j-t["i"][0]]
                    if len(X) and np.abs(X-p).sum(1).min()<1e-6:s[n]=p
        vis.append(s)
    for n,t in enumerate(C.T):
        run=None
        for u in range(len(J)+1):
            p=vis[u].get(n) if u<len(J) else None
            if p is not None:
                if run is None:run=dict(t=0 if t["team"]=="BRA" else 1,i=u,p=[])
                run["p"]+=[dm(p[0]),dm(p[1])]
            elif run is not None:
                if len(run["p"])>=6:T.append(run)
                run=None
    b=ball(d,C.G,C.K)
    if "ball_m" in E:                                                 # sett for hand frå biletet der modellen ikkje ser ballen
        Q=sorted([(t,np.array([x,y],float)) for t,x,y in E["ball_m"]]+[(t,app(np.linalg.inv(C.G[int(round(t*30))]),[[x,y]])[0]) for t,x,y in E["ball_px"]],key=lambda q:q[0]);tt=[q[0] for q in Q];XX=np.array([q[1] for q in Q]);b=[np.array([np.interp(j/10,tt,XX[:,0]),np.interp(j/10,tt,XX[:,1])]) if j/10<=tt[-1]+.05 else None for j in range(m)]
    b=ma(np.array([x if x is not None else [np.nan]*2 for x in b]),1);bb=[[dm(b[j][0]),dm(b[j][1])] if np.isfinite(b[j][0]) else 0 for j in J];nn=lambda v:[None if np.isnan(v[j]) else round(float(v[j]),1) for j in J]
    M=[]
    for s in k.S:
        if s[0]!="freeze" or not t0<=s[1]<=t1:continue
        t=s[1];G=C.G[int(round(t*30))];XB=[(q,*C.at(t*10,q)) for q in("BRA","NOR")];P=np.concatenate([x for _,x,_ in XB]);B=np.concatenate([x for *_,x in XB]);tm=sum([[q]*len(x) for q,x,_ in XB],[]);ix=lambda u:np.linalg.norm(np.c_[(B[:,0]+B[:,2])/2,(B[:,1]+B[:,3])/2]-np.array(u[1]),axis=1).argmin();g=lambda u:P[ix(u)] if u[0]=="p" else np.array(u[1],float);r=lambda x:[round(float(v),1) for v in x];e=E["notes"][str(t)];o=dict(t=round(t-t0,2),h=e[0],lines=[],zones=[],dist=[],arrows=[],tags=[])
        for q in s[2]:
            if q[0]=="line":o["lines"].append([r(g(u)) for u in q[1]])
            if q[0]=="zone":o["zones"].append([r(x) for x in cv2.convexHull(np.array([g(u) for u in q[1]],"f4"))[:,0]])
            if q[0]=="dist":
                x,y=g(q[1]),g(q[2]);y=np.array([y[0],x[1]]) if len(q)>3 else y;o["dist"].append([r(x),r(y),int(round(np.linalg.norm(x-y)))])
            if q[0]=="arrow":o["arrows"].append([r(g(q[1])),r(g(q[2])),q[4] if len(q)>4 else 0,"ball" if q[3]==(255,255,255) else "run"])
            if q[0]=="tag":i=ix(("p",q[1]));o["tags"].append([r(P[i]),E["names"].get(q[2],q[2]),0 if tm[i]=="BRA" else 1])
        o["p"]=e[1].format(*[x[2] for x in o["dist"]]);M.append(o);print(a,t,o["p"])
    out[a]=dict(title=E["title"],clock=E["clock"],score=E["score"],def_=0 if SIDE[a][0][1]=="BRA" else 1,g=SIDE[a][0][2],rate=5,n=len(J),full=bool(E.get("full")),c=[3 if E.get("transition") else 4 if "hide" in E and E["hide"][0]<=j/10<E["hide"][1] else C.c[j] for j in J],last=nn(C.last),len=nn(C.front-C.last),wid=nn(C.wid),tracks=T,ball=bb,say=[[round(x[0]-t0,2),x[1]] for x in E["say"]],notes=M);print(a,len(T),"ball",round(np.mean([x!=0 for x in bb]),2))
s="window.GAME="+json.dumps(out,separators=(",",":"),ensure_ascii=False).replace('"def_"','"def"')+";";open("data/game.js","w").write(s);print(len(s)//1000,"kB")
