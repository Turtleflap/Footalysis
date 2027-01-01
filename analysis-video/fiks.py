# ferdig Brasil–Noreg-data: ballførar retta for hand mot TV-bileta, høgst ti utespelarar per lag, nøkkel 0 for den første situasjonen
import json
g=json.load(open("data/game.json"))
H={"6":[(0,1.2,0),(4.2,5.0,10),(5.8,6.8,9),(8.2,8.8,3),(13.0,17.0,9),(18.4,19.4,9),(22.4,24.2,14),(26.6,28.6,20),(29.2,30.6,25)],
"1":[(0,.4,24),(.6,1.4,21),(2.6,3.4,21),(5.2,8.8,17),(10.6,11.6,17),(12.4,14.0,18),(14.6,15.8,21),(16.6,23.0,18),(24.0,25.4,17),(30.2,31.0,40)],
"2":[(8.2,9.2,17),(11.8,19.8,16),(20.6,21.8,1),(25.0,25.6,42),(26.2,28.2,43),(30.4,31.0,35)],
"3":[(.4,1.2,25),(3.4,6.0,26),(7.8,9.4,36),(11.6,14.6,35),(16.0,17.2,24),(18.0,22.6,23)],
"4":[(2.2,5.2,10),(5.8,7.0,6)],
"5":[(2.0,3.2,5),(8.2,10.0,13),(11.0,12.2,15),(15.4,17.8,18),(18.6,19.2,19)]}
AT={"6":475.4,"1":1149.55,"2":4269.9,"3":4713.9,"4":5340.9};CL={"2":"71:10","3":"78:34"}                     # kampklokka når utdraget startar, lesen av TV-biletet
out={}
for k in "612345":
    v=g[k];v["clock"]=CL.get(k,v["clock"]);
    if k in AT:v["at"]=AT[k]
    T=v["tracks"];R=[]
    for a,b,t in H[k]:
        q=T[t];x,y=max(round(a*5),q["i"]),min(round(b*5),q["i"]+len(q["p"])//2-1)
        if (x,y)!=(round(a*5),round(b*5)):print(k,"avkorta",a,b,t,"->",x/5,y/5)
        if y-x>=1:R.append([x,y,t])
    hold={t for *_,t in R}
    for q in(0,1):
        while 1:
            on=[[n for n,t in enumerate(T) if t and t["t"]==q and t["i"]<=i<t["i"]+len(t["p"])//2] for i in range(v["n"])];F=[i for i,o in enumerate(on) if len(o)>10]
            if not F:break
            i=F[0];n=min((n for n in on[i] if n not in hold),key=lambda n:len(T[n]["p"]));t=T[n];L=len(t["p"])//2;a=i-t["i"];e=a
            while t["i"]+e+1 in F and e+1<L:e+=1
            A,B=t["p"][:2*a],t["p"][2*(e+1):];print(k,"lag",q,"over ti ved",i/5,"kuttar spor",n,"lengd",L,"->",a,L-e-1)
            T[n]=dict(t=q,i=t["i"],p=A) if a>=L-e-1 else dict(t=q,i=t["i"]+e+1,p=B)
            if len(T[n]["p"])<6:T[n]=None
    M={};N=[]
    for n,t in enumerate(T):
        if t:M[n]=len(N);N.append(t)
    v["def"]=v.pop("def_");v["tracks"]=N;v["has"]=[[x,y,M[t]] for x,y,t in R];out["0" if k=="6" else k]=v
old=open("../site/data/brazil-norway.js").read();i=old.index("{");h=old[:i];e=old[old.rindex("}")+1:];print(repr(h),repr(e))
open("../site/data/brazil-norway.js","w").write(h+json.dumps(out,ensure_ascii=False,separators=(",",":"))+e);json.dump(out,open("data/ferdig.json","w"),ensure_ascii=False)
