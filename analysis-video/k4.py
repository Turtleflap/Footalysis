import sys;sys.path.insert(0,".");from lag import *
R=(255,255,255);p=lambda x,y:("p",(x,y))
S=[
 ("slate","5 AV 6  ·  90. MINUTT  ·  0–1","DEFENSIV OMSTILLING","Brasil jakter utligning og har flyttet laget høyt","Se på rommet foran Brasils bakre ledd når Norge kontrer. Det er der Haaland stopper opp.",4),
 ("play",0,5.9,[(0,"Norge kontrer med Schjelderup på venstresida. Bare seks brasilianske utespillere er med hjem."),(3.0,"Bakre ledd faller mot egen sekstenmeter for å beskytte rommet bak seg.")]),
 ("freeze",5.9,[("line",[p(922,390),p(1115,440),p(1145,500),p(1295,620)],YEL),("dist",p(822,490),p(1145,500)),("tag",(803,375),"Schjelderup","v"),("tag",(822,490),"Haaland","u"),("arrow",p(803,375),p(822,490),R),("tag",(365,565),"Nærmeste midtbanespiller","o"),("tag",(215,700),"Ødegaard","o")],"Dekke rommet bak, eller støte ut?","Bakre ledd faller for å dekke rommet bak seg. Da får Haaland ballen vendt mot mål, {0} meter fra nærmeste stopper.",7),
 ("play",5.9,11.3,"To stoppere kommer imot for å blokke, men for sent. Haaland skyter lavt forbi keeper fra kanten av feltet: 0–2."),
]
if __name__=="__main__":build("4",4,[(0,"BRA",1)],S,note="I OMSTILLING")
