import sys,json,numpy as np,cv2
sys.path.insert(0,"../video");sys.argv=[sys.argv[0]]+sys.argv[1:]
COL=dict(BRA=(200,118,190),NOR=(125,185,160));REF=dict(black=(40,128,128),green=(130,85,150),purple=(75,150,95))
FW=np.array([.35,1.3,1.3])
def app(H,X):q=np.c_[X,np.ones(len(X))]@np.array(H).T;return q[:,:2]/q[:,2:]
def grounds(d,W=1920,H=1080,win=36):
    n=d["n"];C={int(k):v for k,v in d["C"].items() if v};pos=np.array([v["pos"] for v in C.values()]);med=np.median(pos,0)
    good={k:np.array(v["P"])[:,[0,1,3]] for k,v in C.items() if np.linalg.norm(np.array(v["pos"])-med)<9 and v["err"]<12}
    A=[np.eye(3)];brk=[0]
    for i,(M,inl,c) in enumerate(d["H"]):
        if M is None or inl<.35:brk.append(i+1);A.append(np.eye(3))
        else:A.append(np.array(M)@A[-1])
    seg=np.searchsorted(brk,np.arange(n),"right");G=[None]*n;sp=np.full(n,np.nan)
    u0=np.array([[x,y] for x in np.linspace(60,W-60,7) for y in np.linspace(380,H-40,5)])
    for t in range(n):
        ks=[k for k in good if abs(k-t)<=win and seg[k]==seg[t]]
        if not ks:                                                    # inga god måling i nærleiken: bruk dei næraste og følg kameraet frå bilete til bilete
            ks=sorted((k for k in good if abs(k-t)<=130 and seg[k]==seg[t]),key=lambda k:abs(k-t))[:6]
        if not ks:continue
        est=[];w=[]
        for k in ks:
            g=A[t]@np.linalg.inv(A[k])@good[k];est.append(app(np.linalg.inv(g),u0));w.append(1)
        E=np.array(est);m=np.median(E,0);e=np.median(np.linalg.norm(E-m,axis=2),1);keep=e<=max(np.median(e)*2,.4);E=E[keep];kk=np.array(ks)[keep];ww=np.exp(-((kk-t)/(max(win,abs(kk-t).min()*2)/2))**2);m=(E*ww[:,None,None]).sum(0)/ww.sum();sp[t]=np.median(np.linalg.norm(E-m,axis=2))
        G[t],_=cv2.findHomography(m,u0,0)
    return G,sp,len(good),len(C),med,brk
def team(c):
    c=np.array(c,float);D={k:np.linalg.norm((c-np.array(v))*FW) for k,v in {**COL,**REF}.items()};k=min(D,key=D.get);return k if D[k]<60 else "?"
def tracks(d,G,fix=None):
    from pipeline import track,smooth
    K=sorted(int(k) for k in d["D"]);F=[]
    for k in K:
        r=d["D"][str(k)]
        if G[k] is None or not r["b"]:F.append((np.zeros((0,2)),np.zeros((0,3)),np.zeros((0,4))));continue
        b=np.array(r["b"]);X=app(np.linalg.inv(G[k]),np.c_[(b[:,0]+b[:,2])/2,b[:,3]-.02*(b[:,3]-b[:,1])]);c=np.array(r["c"]);on=(abs(X[:,0])<53.5)&(abs(X[:,1])<35)
        F.append((X[on],c[on],b[on]))
    T=[t for t in track(F,.1,keep=1.4) if len(t["i"])>=5];out=[]
    for t in T:
        i,p,b=smooth(t,7);v=[team(c) for c in t["c"]];q=max(set(v),key=v.count);m=np.median(t["c"],0);q="NOR" if q in("black","?") and m[1]>143 and m[2]>136 and m[0]>85 else q;   # norsk drakt har mørke striper
        q="green" if q=="BRA" and m[2]<165 and m[0]<172 else q;   # grøn keeper
        s0=np.array(t["i"]);out.append(dict(gap=np.array([abs(s0-u).min() for u in range(int(i[0]),int(i[-1])+1)]),team=q,share=v.count(q)/len(v),i=i,p=p,b=b,c=np.median(t["c"],0)))
    return K,out
if __name__=="__main__":
    for a in sys.argv[1:]:
        d=json.load(open(f"data/d{a}.json"));G,sp,g,c,med,brk=grounds(d);K,T=tracks(d,G)
        print("klipp",a,"kalibrert",g,"/",c,"/",len(d["C"]),"kamera",med.round(1),"brudd",brk,"uten bane",sum(x is None for x in G),"spredning m: median",np.nanmedian(sp).round(2),"p95",np.nanpercentile(sp,95).round(2))
        for q in ("BRA","NOR"):
            n=[sum(t["team"]==q and t["i"][0]<=j<=t["i"][-1] for t in T) for j in range(len(K))];print(q,n[::10])
        print("andre",[(t["team"],len(t["i"]),t["c"].round().tolist(),t["p"].mean(0).round().tolist()) for t in T if t["team"] not in("BRA","NOR")][:14])
