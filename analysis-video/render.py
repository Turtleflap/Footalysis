import sys,json,cv2,numpy as np,subprocess,re,os
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,".");from analyse import *;from ballspor import bane,lokal
SRC="clips/utdrag_%s.mp4"
F=lambda n,s:ImageFont.truetype(f"fonts/{n}.ttf",s)
INK=(20,35,43);YEL=(99,230,240);TC=dict(BRA=(255,222,40),NOR=(235,50,62));NAME=dict(BRA="BRASIL",NOR="NORGE");BC=[(159,211,216),(59,147,160),(11,79,92)];BW=["HØY BLOKK","MIDTBLOKK","LAV BLOKK"]
W=json.loads(re.sub(r"^window\.NET=|;$","",open("../site/data/model.js").read()));W={k:np.array(v) for k,v in W.items()}
lin=lambda n,x:x@W[n+".weight"].reshape(-1,x.shape[-1]).T+W[n+".bias"];relu=lambda x:np.maximum(x,0)
def block(P,L=105.):z=relu(lin("b",relu(lin("a",np.c_[(L/2-P[:,0])/50,P[:,1]/34]))));v=lin("d",relu(lin("c",np.r_[z.mean(0),z.max(0)])));e=np.exp(v-v.max());return e/e.sum()
def ma(a,n):
    a=np.asarray(a,float);o=np.full(a.shape,np.nan)
    for i in range(len(a)):
        q=a[max(0,i-n):i+n+1]
        if np.isfinite(q).any():o[i]=np.nanmean(q,0)
    return o
class Clip:
    def __init__(s,a,side,drop=()):                                   # side: [(frå sek, lag som forsvarar, mål +1 høgre/-1 venstre)]
        s.hide=[(0,21.6,'HØYT PRESS')] if str(a)=='2' else ();s.py=158 if str(a)=="5" else 126;s.a=a;s.d=json.load(open(f"data/d{a}.json"));s.G,s.sp,*_=grounds(s.d);s.K,s.T=tracks(s.d,s.G);s.B=bane(a,s.d,s.G,s.K);s.n=s.d["n"];s.side=side
        s.T=[t for j,t in enumerate(s.T) if t["team"] in("BRA","NOR") and j not in drop];s.T.sort(key=lambda t:-len(t["i"]))
        m=len(s.K);s.q=np.full((m,3),np.nan);s.last,s.front,s.wid,s.vis=[np.full(m,np.nan) for _ in range(4)]
        for j in range(m):
            k,g=s.who(j/10);X=s.at(j,k)[0]
            s.vis[j]=len(X)
            if len(X)<6:continue
            P=X*g;s.q[j]=block(P);x=np.sort(P[:,0]);s.last[j],s.front[j],s.wid[j]=52.5-x[-1],52.5-x[0],np.ptp(P[:,1])
        s.brk=[int(t*10) for t,_,_ in side]
        def seg(v,n):
            o=np.array(v,float)
            for b,e in zip(s.brk,s.brk[1:]+[m]):o[b:e]=ma(v[b:e],n)
            return o
        s.q,s.last,s.front,s.wid=seg(s.q,9),seg(s.last,2),seg(s.front,4),seg(s.wid,6);c=[-1 if np.isnan(p[0]) else int(p.argmax()) for p in s.q];s.c=c[:]
        for j in range(1,m):                                          # byt blokk først når modellen er tydeleg på den nye i 0,8 s
            k=s.c[j-1];new=c[j]
            if j in s.brk or k<0 or new<0 or new==k:s.c[j]=new;continue
            w=[q for q in s.q[j:j+8] if np.isfinite(q[0])];s.c[j]=new if min(q[new] for q in w)>.57 or min(q[new]-q[k] for q in w)>.2 else k
    def who(s,t):r=[q for q in s.side if q[0]<=t+1e-6][-1];return r[1],r[2]
    def at(s,j,k):
        X,B=[],[]
        for t in s.T:
            if t["team"]!=k:continue
            i0,i1=t["i"][0],t["i"][-1]
            if i0<=j<=i1 and t["gap"][int(j-i0)]<=2:u=j-i0;a=int(u);w=u-a;b=min(a+1,len(t["p"])-1);X.append(t["p"][a]*(1-w)+t["p"][b]*w);B.append(t["b"][a]*(1-w)+t["b"][b]*w)
        keep=[]                                                       # same spelar funnen to gonger: behald det lengste sporet
        for q in range(len(B)):
            x=B[q];dup=False
            for r in keep:
                y=B[r];iw=min(x[2],y[2])-max(x[0],y[0]);ih=min(x[3],y[3])-max(x[1],y[1])
                if iw>0 and ih>0 and iw*ih>.55*min((x[2]-x[0])*(x[3]-x[1]),(y[2]-y[0])*(y[3]-y[1])) and np.linalg.norm(X[q]-X[r])<.8:dup=True
            if not dup:keep.append(q)
        return np.array([X[q] for q in keep]).reshape(-1,2),np.array([B[q] for q in keep]).reshape(-1,4)
def grass(img):
    h=cv2.cvtColor(cv2.resize(img,(960,540)),cv2.COLOR_BGR2HSV);m=((h[...,0]>31)&(h[...,0]<80)&(h[...,1]>55)).astype("u1")*255;line=((h[...,1]<70)&(h[...,2]>150)).astype("u1")*255
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),"u1"));big=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),"u1"));m=np.maximum(m,np.minimum(big,line));return cv2.resize(cv2.GaussianBlur(m,(3,3),0),(1920,1080)).astype("f4")/255
def paint(img,lay,al,gm):a=(al*gm)[...,None];return img*(1-a)+lay*a
bgr=lambda c:tuple(int(v) for v in c[::-1])
def poly(G,X,n=10):Q=np.concatenate([np.linspace(X[i],X[(i+1)%len(X)],n,endpoint=False) for i in range(len(X))]);return app(G,Q)
def I(u):return np.round(np.asarray(u)*8).astype("i4")
def ring(al,lay,G,x,c,r=.9,th=4,a=.95):
    t=np.linspace(0,2*np.pi,40);u=app(G,np.c_[x[0]+r*np.cos(t),x[1]+r*np.sin(t)]);cv2.polylines(lay,[I(u)],True,bgr(c),th,cv2.LINE_AA,3);cv2.polylines(al,[I(u)],True,a,th,cv2.LINE_AA,3)
def fillp(al,lay,u,c,a):cv2.fillPoly(lay,[I(u)],bgr(c),cv2.LINE_AA,3);cv2.fillPoly(al,[I(u)],a,cv2.LINE_AA,3)
def stroke(al,lay,u,c,th,a=1.,closed=False):cv2.polylines(lay,[I(u)],closed,bgr(c),th,cv2.LINE_AA,3);cv2.polylines(al,[I(u)],closed,a,th,cv2.LINE_AA,3)
def garrow(al,lay,G,p,q,c,w=.7,a=.95,bend=0.):                      # pil på graset, i meter
    p,q=np.array(p,float),np.array(q,float);d=q-p;L=np.linalg.norm(d);n=np.array([-d[1],d[0]])/L;s=np.linspace(0,1,24)[:,None];C=p+(q-p)*s+n*bend*4*s*(1-s);T=np.gradient(C,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];N=np.c_[-T[:,1],T[:,0]];h=min(2.2,L*.35);keep=np.linalg.norm(C-q,axis=1)>h*.8;C2,N2=C[keep],N[keep];e=T[-1]
    u=app(G,np.r_[C2+N2*w/2,[q-e*h+N[-1]*w*1.9],[q],[q-e*h-N[-1]*w*1.9],(C2-N2*w/2)[::-1]]);fillp(al,lay,u,c,a)
def ct(d,xy,t,font,fill):                                          # fonten har feil breidde på Ø: teikn bokstav for bokstav med breidda til O
    x,y=xy
    for i,ch in enumerate(t):
        o={"Ø":"O","ø":"o"}.get(ch,ch);w=d.textlength(t[:i+1].replace("Ø","O").replace("ø","o"),font=font)-d.textlength(t[:i].replace("Ø","O").replace("ø","o"),font=font)
        g=w*.07 if ch in"Øø" else 0;x+=g
        if ch in"Øø":b=d.textbbox((0,0),ch,font=font);b2=d.textbbox((0,0),o,font=font);d.text((x+(b2[0]+b2[2])/2-(b[0]+b[2])/2,y),ch,font=font,fill=fill)
        else:d.text((x,y),ch,font=font,fill=fill)
        x+=w+g*.2
class UI:
    def __init__(s):s.c={}
    def text(s,key,fn):
        if key not in s.c:
            if len(s.c)>400:s.c.clear()
            s.c[key]=np.array(fn()).astype("f4")
        return s.c[key]
    def put(s,img,im,x,y,op=1.):
        h,w=im.shape[:2];x,y=int(x),int(y);x0,y0=max(x,0),max(y,0);x1,y1=min(x+w,1920),min(y+h,1080)
        if x1<=x0 or y1<=y0:return
        p=im[y0-y:y1-y,x0-x:x1-x];a=p[...,3:]/255*op;r=img[y0:y1,x0:x1];r[:]=r*(1-a)+p[...,2::-1]*a
U=UI()
def panel(k,c,last,length,wid,vis,note=None):
    def f():
        w,h=640,172;im=Image.new("RGBA",(w,h),(0,0,0,0));d=ImageDraw.Draw(im);d.rectangle((0,0,w,h),fill=INK+(238,));d.text((30,14),f"{NAME[k].capitalize()} uten ball",font=F("reg",24),fill=(190,206,214));ct(d,(28,36),(note or BW[c]).capitalize(),F("cond",60),"white")
        for x,lab,v in ((30,"Rom bak forsvaret",last),(250,"Fremst til bakerst",length),(460,"Side til side",wid)):d.text((x,108),"–" if v is None else f"{v} m",font=F("cond",34),fill="white");d.text((x,142),lab,font=F("reg",20),fill=(176,194,202))
        return im
    return U.text(("p",k,c,last,length,wid,note),f)
def wrap(d,t,f,w):
    o=[""]
    for q in t.split():
        if d.textlength((o[-1]+" "+q).strip(),font=f)>w:o.append(q)
        else:o[-1]=(o[-1]+" "+q).strip()
    return o
def caption(t,head=None,w=1060,fs=33):
    def f():
        d=ImageDraw.Draw(Image.new("RGBA",(9,9)));L=wrap(d,t,F("reg",fs),w-60);H=len(L)*(fs+10)+36+(54 if head else 0);ww=int(max([d.textlength(l,font=F("reg",fs)) for l in L]+[d.textlength(head,font=F("cond",44)) if head else 0]))+62;im=Image.new("RGBA",(ww,H),(0,0,0,0));d=ImageDraw.Draw(im);d.rectangle((0,0,ww,H),fill=INK+(245,));d.rectangle((0,0,8,H),fill=YEL+(255,));y=14
        if head:ct(d,(30,y-4),head,F("cond",44),YEL);y+=54
        for l in L:d.text((30,y),l,font=F("reg",fs),fill="white");y+=fs+10
        return im
    return U.text(("c",t,head,w,fs),f)
def tag(t,c=INK,fg="white",fs=26):
    def f():d=ImageDraw.Draw(Image.new("RGBA",(9,9)));w=int(d.textlength(t,font=F("semi",fs)))+22;im=Image.new("RGBA",(w,fs+14),tuple(c)+(240,));ImageDraw.Draw(im).text((11,3),t,font=F("semi",fs),fill=fg);return im
    return U.text(("t",t,c,fg,fs),f)
def radar(C,j,k,c):
    w,h=378,252;im=np.zeros((h,w,3),"u1");im[:]=(60,92,44);s=3.3;o=lambda X:np.round((np.asarray(X)*[1,-1]*s+[w/2,h/2])*8).astype("i4")
    L=(225,235,225)
    for a,b in(((-52.5,-34),(52.5,34)),((-52.5,-20.16),(-36,20.16)),((36,-20.16),(52.5,20.16)),((-52.5,-9.16),(-47,9.16)),((47,-9.16),(52.5,9.16))):cv2.rectangle(im,tuple(o(a).tolist()),tuple(o(b).tolist()),L,1,cv2.LINE_AA,3)
    cv2.line(im,tuple(o((0,-34)).tolist()),tuple(o((0,34)).tolist()),L,1,cv2.LINE_AA,3);cv2.circle(im,tuple(o((0,0)).tolist()),int(9.15*s*8),L,1,cv2.LINE_AA,3);D=C.at(j,k)[0]
    if len(D)>2 and c>=0:hu=cv2.convexHull(D.astype("f4"))[:,0];m=im.copy();cv2.fillPoly(m,[o(hu)],bgr(BC[c]),cv2.LINE_AA,3);im=cv2.addWeighted(m,.6,im,.4,0);cv2.polylines(im,[o(hu)],True,(255,255,255),1,cv2.LINE_AA,3)
    for q in("NOR","BRA"):
        for x in C.at(j,q)[0]:p=tuple(o(x).tolist());cv2.circle(im,p,44,(20,20,20),-1,cv2.LINE_AA,3);cv2.circle(im,p,34,bgr(TC[q]),-1,cv2.LINE_AA,3)
    return im
def goalline(G,g,X,last,al,lay):                                      # siste forsvarar: gul line over breidda til laget, prikkar inn mot mål
    x=g*(52.5-last);lo,hi=X[:,1].min(),X[:,1].max();stroke(al,lay,app(G,np.c_[np.full(30,x),np.linspace(lo,hi,30)]),YEL,6,.95);y=np.clip(X[np.abs(X[:,0]-x).argmin(),1],-14,14)
    for a in np.arange(0,last-.5,1.5):stroke(al,lay,app(G,[[x+g*a,y],[x+g*min(a+.7,last),y]]),YEL,4,.95)
    return app(G,[[x+g*min(last/2,9),y]])[0]
def bpos(C,t):
    u=t*10;i=int(u+1e-6);w=u-i
    if i>=len(C.B) or C.B[i] is None:return None
    q=C.B[min(i+1,len(C.B)-1)];return C.B[i] if q is None else C.B[i]*(1-w)+q*w
WEB=json.load(open("data/ferdig.json"));SP=json.load(open("data/web_en.json"))
def holder(C,t):                                                      # spelaren med ballen, merkt for hand: (meter, boks i biletet)
    a=str(C.a);v=WEB["0" if a=="6" else a];u=(t-SP[a]["span"][0])*5+1e-6
    for x,y,n in v["has"]:
        if not x<=u<y+1:continue
        q=v["tracks"][n];P=np.array(q["p"],float).reshape(-1,2)/10;k=min(max(u-q["i"],0),len(P)-1);i=int(k);w=k-i;p=P[i]*(1-w)+P[min(i+1,len(P)-1)]*w
        X,B=C.at(t*10,("BRA","NOR")[q["t"]])
        if not len(X):return None
        d=np.linalg.norm(X-p,axis=1);m=d.argmin();return (X[m],B[m]) if d[m]<1.8 else None
def ballring(C,G,t,al,lay):                                           # kvit ring på graset og eit kort spor bak ballen
    P=[bpos(C,t-k*.05) for k in range(13)];px=lambda q:(lambda p,k,f:p-[0,q[2]*k*np.sqrt(1-f*f)])(*lokal(G,q[0],q[1]))
    if P[0] is None:return
    for k in range(12,0,-1):
        if P[k] is not None and P[k-1] is not None and np.linalg.norm(P[k]-P[k-1])<2.2:stroke(al,lay,np.array([px(P[k]),px(P[k-1])]),(255,255,255),max(3,10-k//2),.75*(1-k/13))
    h=holder(C,t);p,k,f=lokal(G,*(h[0] if h else P[0][:2]));r=max(k*(1.3 if h else .8),26 if h else 20);a=np.linspace(0,2*np.pi,50);u=np.c_[p[0]+r*np.cos(a),p[1]+r*f*np.sin(a)];fillp(al,lay,u,(255,255,255),.42 if h else .3);stroke(al,lay,u,(255,255,255),8 if h else 5,1.,True)
def ballmerke(C,G,t,out,op=1.):                                       # trekant over spelaren med ballen; ring rundt ballen når han er i lufta
    w=holder(C,t)
    if w is None:
        q=bpos(C,t)
        if q is None or q[2]<=.8:return
        p,k,f=lokal(G,*q[:2]);a=p-[0,q[2]*k*np.sqrt(1-f*f)];x=out.copy();cv2.circle(x,tuple(I(a).tolist()),int(max(k*.5,18)*8),(255,255,255),4,cv2.LINE_AA,3);out[:]=x;return
    b=w[1];k=lokal(G,*w[0])[1];x=(b[0]+b[2])/2;h=max(30,k*.62);top=max(b[1]-12,h+4);T=np.array([[x,top],[x-h*.72,top-h],[x+h*.72,top-h]]);m=np.zeros(out.shape[:2],"f4");cv2.fillPoly(m,[I(T)],1.,cv2.LINE_AA,3);cv2.polylines(m,[I(T)],True,1.,7,cv2.LINE_AA,3);m2=np.zeros_like(m);cv2.fillPoly(m2,[I(T)],1.,cv2.LINE_AA,3);out[:]=out*(1-m[...,None]*op)+np.array(INK[::-1],"f4")*(m[...,None]*op);out[:]=out*(1-m2[...,None]*op)+255*(m2[...,None]*op)
def frame(C,img,t,cap=None,shape=True,rad=False,pan=True,note=None,fade=1.):
    for a,b,nt in getattr(C,'hide',()):
        if a<=t<b:shape=False;note=nt
    out=img.astype("f4");n=min(int(round(t*30)),C.n-1);j=min(n/3,len(C.K)-1);ji=int(j);G=C.G[n];k,g=C.who(t);c=C.c[ji];X,_=C.at(j,k);Y,_=C.at(j,"NOR" if k=="BRA" else "BRA");lab=None
    if G is not None:
        gm=grass(img);lay=np.zeros((1080,1920,3),"u1");al=np.zeros((1080,1920),"f4")
        if shape and len(X)>=6 and np.isfinite(C.last[ji]) and c>=0:
            h=cv2.convexHull(X.astype("f4"))[:,0];u=poly(G,h);fillp(al,lay,u,BC[c],.5);stroke(al,lay,u,(255,255,255),2,.9,True);out=paint(out,lay,al*fade,gm);lay[:]=0;al[:]=0;v=C.last[(ji//5)*5];lab=(goalline(G,g,X,C.last[ji],al,lay),v if np.isfinite(v) else C.last[ji])
        for x in Y:ring(al,lay,G,x,TC["NOR" if k=="BRA" else "BRA"],.8,3,.8)
        for x in X:ring(al,lay,G,x,TC[k],.95,5)
        ballring(C,G,t,al,lay);out=paint(out,lay,al*fade,gm);ballmerke(C,G,t,out,fade)
    if lab is not None:
        m=tag(f"{lab[1]:.0f} m til mål");q=lab[0];U.put(out,m,np.clip(q[0]-m.shape[1]/2,20,1900-m.shape[1]),np.clip(q[1]-m.shape[0]-10,330,1000),fade)
    if pan:
        r=(ji//5)*5;f=lambda v:None if np.isnan(v[r]) else int(round(v[r]));v=int(C.vis[max(r-4,0):r+5].max()) if r<len(C.vis) else len(X);U.put(out,panel(k,c if shape or not note else 0,*((f(C.last),f(C.front-C.last),f(C.wid)) if shape else (None,)*3),min(v,10),note if note else (None if c>=0 else "FOR FÅ I BILDET")),100,C.py,fade)
    if rad and G is not None:
        R=radar(C,j,k,c if shape else -1);y,x=1080-252-36,1920-378-40;out[y:y+252,x:x+378]=out[y:y+252,x:x+378]*(1-.97*fade)+R*.97*fade
    if cap:m=caption(cap);U.put(out,m,100,1040-m.shape[0],fade)
    return out
def freeze(C,img,t,spec,prog):                                        # spec: piksel i biletet -> næraste spelar
    n=min(int(round(t*30)),C.n-1);G=C.G[n];j=n/3;Gi=np.linalg.inv(G);XB=[(q,*C.at(j,q)) for q in("BRA","NOR")];P=np.concatenate([x for _,x,_ in XB]);B=np.concatenate([b for *_,b in XB]);tm=sum([[q]*len(x) for q,x,_ in XB],[])
    def pl(u):m=np.c_[(B[:,0]+B[:,2])/2,(B[:,1]+B[:,3])/2];i=np.linalg.norm(m-np.array(u),axis=1).argmin();return i
    def g(u):return P[pl(u[1])] if u[0]=="p" else np.array(u[1],float) if u[0]=="m" else app(Gi,[u[1]])[0]
    out=img.astype("f4")*.82;gm=grass(img);lay=np.zeros((1080,1920,3),"u1");al=np.zeros((1080,1920),"f4");tags=[];info=[]
    for s in spec:
        if s[0]=="zone":X=np.array([g(u) for u in s[1]]);u=poly(G,cv2.convexHull(X.astype("f4"))[:,0]);fillp(al,lay,u,s[2],.5);stroke(al,lay,u,(255,255,255),2,.8,True)
    out=paint(out,lay,al*min(prog*2,1),gm);lay[:]=0;al[:]=0
    for s in spec:
        if s[0]=="line":X=np.array([g(u) for u in s[1]]);stroke(al,lay,app(G,np.concatenate([np.linspace(a,b,10) for a,b in zip(X,X[1:])])),s[2],6)
        if s[0]=="ring":i=pl(s[1]);ring(al,lay,G,P[i],s[2],1.25,8,1.)
        if s[0]=="arrow":a,b=g(s[1]),g(s[2]);b=a+(b-a)*min(.05+prog*1.6,1);garrow(al,lay,G,a,b,s[3],bend=s[4] if len(s)>4 else 0,w=s[5] if len(s)>5 else .7)
        if s[0]=="dist":
            a,b=g(s[1]),g(s[2])
            if len(s)>3 and s[3]=="x":b=np.array([b[0],a[1]])
            v=np.linalg.norm(a-b);stroke(al,lay,app(G,np.linspace(a,b,12)),YEL,5);info.append(float(v));tags.append((app(G,[(a+b)/2])[0],f"{v:.0f} m",(255,255,255),INK,(.5,.5)))
        if s[0]=="tag":i=pl(s[1]);ps=s[3] if len(s)>3 else "o";q={"o":((B[i,0]+B[i,2])/2,B[i,1]-10,.5,1),"u":((B[i,0]+B[i,2])/2,B[i,3]+16,.5,0),"v":(B[i,0]-14,(B[i,1]+B[i,3])/2,1,.5),"h":(B[i,2]+14,(B[i,1]+B[i,3])/2,0,.5)}[ps];tags.append((q[:2],s[2],TC[tm[i]],INK if tm[i]=="BRA" else "white",q[2:]))
    for i,x in enumerate(P):ring(al,lay,G,x,TC[tm[i]],.9,4,.8)
    ballring(C,G,t,al,lay);out=paint(out,lay,al,gm);ballmerke(C,G,t,out)
    for p,tx,c,fg,up in tags:m=tag(tx,tuple(c),fg,28);U.put(out,m,p[0]-m.shape[1]*up[0],p[1]-m.shape[0]*up[1],min(prog*3,1))
    return out,info
