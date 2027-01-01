import sys;sys.path.insert(0,".");from lag import *
R=(255,255,255);p=lambda x,y:("p",(x,y))
S=[
 ("slate","3 AV 6  ·  72. MINUTT  ·  0–0","GJENNOM DET HØYE PRESSET","Brasil går opp for å vinne ballen nær Norges mål","Se på Ajer, som har ballen bakerst. Hva skjer når stopperen selv fører forbi de første som presser?",4.5),
 ("play",3.0,19.6,[(3.0,"Keeperen venter med ballen i hendene, og forsvarerne sprer seg ut."),(8.0,"De fremste brasilianerne går opp for å stenge de korte pasningene."),(10.3,"Norge setter i gang kort likevel, og lokker presset nærmere."),(13.6,"Kameraet ser bare de fremste brasilianerne, så modellen måler ikke lagformen ennå."),(16.8,"Ajer får ballen uten noen tett på seg, og fører selv.")]),
 ("freeze",19.6,[("line",[p(658,500),p(737,700)],BC[0]),("arrow",p(610,540),("m",(-3,-19.5)),TC["NOR"],0,.55),("dist",p(737,700),p(1653,615)),("tag",(610,540),"Ajer","v"),("tag",(658,500),"Neymar","h"),("tag",(737,700),"Vinícius Jr.","u"),("tag",(1215,475),"Midtbanen er opptatt","o")],"Stopperen fører ballen ut av presset","Ajer fører forbi Neymar og Vinícius Jr. Neste brasilianer på den siden er {0} meter bak, så en midtbanespiller må slippe mannen sin.",7),
 ("play",19.6,25.0,[(19.6,"Ajer fører ballen rundt 35 meter, helt til midtstreken. Flere brasilianere må løpe etter ham."),(22.9,"Brasil takler og vinner ballen, men laget er strukket.")]),
 ("freeze",25.0,[("ring",(1160,650),YEL),("arrow",p(1260,700),p(1160,650),TC["NOR"],0,.3),("arrow",p(1063,530),p(1160,650),TC["NOR"],0,.3),("dist",p(1160,650),p(780,650)),("tag",(1260,700),"Bobb","h"),("tag",(1063,530),"Ødegaard","v"),("tag",(780,650),"Ajer","u"),("tag",(485,640),"Tre er foran ballen","u")],"Gjenvinning","Norge går rett i gjenpress, med Bobb og Ødegaard nærmest. Brasilianerne som jaget Ajer, er på feil side av ballen.",7),
 ("play",25.0,37.6,[(25.0,"Ajer vinner ballen tilbake og sender den fram mens Brasil er i ubalanse."),(29.0,"Ødegaard fører mot bakre ledd. Modellen går fra midtblokk til lav blokk på få sekunder."),(33.5,"Høyt press ble til forsvar i eget felt på under 20 sekunder.")]),
]
if __name__=="__main__":build("2",2,[(0,"BRA",1)],S)
