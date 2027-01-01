import sys;sys.path.insert(0,".");from lag import *
R=(255,255,255);p=lambda x,y:("p",(x,y))
S=[
 ("slate","4 AV 6  ·  79. MINUTT  ·  0–0","UNDERLAPP OG INNLEGG","Norge åpner Brasils høyreside","Se på høyrebacken til Brasil. Møller Wolfe drar ham vekk, og Schjelderup får plass til å slå inn.",4.5),
 ("play",0,20.4,[(0,"Norge starter bakfra mot en brasiliansk midtblokk."),(5.5,"Ballen går fra side til side for å flytte blokken. Brasil holder laglengden på drøyt 20 meter."),(12.0,"Schjelderup holder full bredde helt ute ved sidelinja. Det strekker bakre ledd."),(18.0,"Møller Wolfe spiller til Schjelderup og fortsetter løpet på innsida av ham.")]),
 ("freeze",20.4,[("dist",p(1030,412),p(1448,515)),("arrow",p(741,430),("m",(36,17)),TC["NOR"],-1),("tag",(665,387),"Schjelderup","v"),("tag",(741,430),"Møller Wolfe","u"),("tag",(1030,412),"Høyreback","h"),("tag",(1379,613),"Haaland","u")],"Underlappen gir høyrebacken to dårlige valg","Følger han Møller Wolfe innover, kan Schjelderup slå innlegg i fred. Går han ut på Schjelderup, er det {0} meter åpent til stopperen.",7),
 ("play",20.4,24.1,"Høyrebacken følger løpet innover. Schjelderup får en midtbanespiller mot seg, og kommer seg til innlegg."),
 ("freeze",24.1,[("arrow",p(617,427),("m",(46.5,-2)),R,2.5),("dist",p(1354,636),p(1410,784)),("tag",(617,427),"Schjelderup","v"),("tag",(808,452),"Møller Wolfe","o"),("tag",(1214,613),"Haaland","v"),("tag",(1278,597),"Gabriel","o"),("tag",(1410,784),"Bobb","h"),("tag",(712,725),"Ødegaard","v")],"Haaland i Gabriels blindsone","Gabriel er vendt mot innlegget og ser ikke Haaland bak skulderen. Venstrebacken har Bobb {0} meter lenger ut og kan ikke hjelpe.",7),
 ("play",24.1,30.5,[(24.1,"Haaland går fra blindsonen og inn foran Gabriel, vinner duellen og header inn 0–1."),(28.0,None)]),
]
if __name__=="__main__":build("3",3,[(0,"BRA",1)],S,ovl=27.2)
