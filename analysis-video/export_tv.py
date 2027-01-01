import sys,json;sys.path.insert(0,".");sys.argv=["x"]
exec(open("web.py").read().split("out={}")[0])
B10=json.load(open("data/ball10.json"));WEB=json.load(open("data/ferdig.json"));TV={}
SIDE.setdefault("6",[(0,"NOR",1)])
for a in "612345":
    key="0" if a=="6" else a;C=Clip(a,SIDE[a]);t0=TXT[a]["span"][0];n=WEB[key]["n"];f0=int(round(t0*30));f1=min(int(round((t0+(n-1)/5)*30))+3,C.n-1);H=[]
    for f in range(f0,f1+1):
        G=C.G[f]
        if G is None:H.append(0);continue
        G=np.array(G,float);c=G@np.array([*app(np.linalg.inv(G),[[960,700]])[0],1]);G=G/c[2];G[:2]/=1920                 # w>0 framfor kamera, biletbreidd = 1
        H.append([float("%.6g"%v) for v in G.ravel()])
    J=int(round(t0*10));B=[]
    for j in range((n-1)*2+1):
        q=B10[a][J+j] if J+j<len(B10[a]) else None;B.append(0 if q is None else [round(float(v),2) for v in (list(q)+[0])[:3]])
    TV[key]=dict(h=H,ball=B);Q=[(x,y) for x,y in zip(B,B[1:]) if x and y];print(key,a,t0,len(H),"utan kamera",sum(h==0 for h in H),"utan ball",sum(b==0 for b in B),"maks ballhopp/0,1 s",round(max(np.hypot(x[0]-y[0],x[1]-y[1]) for x,y in Q),1),flush=True)
open("../site/tv/cam.js","w").write("window.TV="+json.dumps(TV,separators=(",",":"))+";\n")
