import sys;sys.path.insert(0,".");from lag import *
R=(255,255,255);p=lambda x,y:("p",(x,y))
S=[
 ("slate","1 AV 6  ·  8. MINUTT  ·  0–0","LAV BLOKK","Norge forsvarer eget felt fra start","Se på hvor smalt Norge står når ballen er på høyresida til Brasil. Hvem blir ledig på motsatt side?",4.5),
 ("play",0,15.0,[(0,"Brasil har ballen på midten, og Norge faller mot eget felt."),(1.9,"Ballen går ut i rommet på høyresida. Bakre ledd faller fra 19 til 5 meter fra eget mål på fem sekunder."),(7.6,"Brasil kommer inn i feltet, men ballføreren får tre nordmenn rundt seg med en gang."),(11.6,"Brasil får tak i ballen igjen på høyresida. Norge blir stående samlet.")]),
 ("freeze",15.0,[("zone",[p(649,541),p(281,400),p(1209,627),p(1356,604),p(609,371),p(871,441)],BC[2]),("dist",p(609,371),p(127,297)),("tag",(127,297),"Vinícius Jr.","o"),("tag",(1356,604),"Møller Wolfe","h"),("tag",(1209,627),"Nusa","v")],"Lavt og smalt","Ni utespillere innenfor 7 ganger 25 meter stenger midten. Vinícius Jr. er fri på motsatt side, {0} meter fra nærmeste nordmann.",7,"nede"),
 ("play",15.0,22.0,[(15.0,"Brasil kommer ikke gjennom, og trekker ballen ut av feltet igjen."),(20.1,"Så kommer vendingen, på tvers av hele blokken.")]),
 ("freeze",22.0,[("arrow",p(901,420),p(670,356),TC["NOR"],0,.5),("dist",p(901,420),p(670,356)),("tag",(670,356),"Vinícius Jr.","o"),("tag",(901,420),"Høyreback","h")],"Blokken må forskyve","Høyrebacken har {0} meter å løpe ut til Vinícius Jr. De andre må følge etter, ellers åpner det seg rom på innsida av ham.",7,"nede"),
 ("play",22.0,31.6,[(22.0,"Høyrebacken rekker fram og takler, men Vinícius Jr. beholder ballen."),(26.3,"Medspillerne har kommet over for å hjelpe. Han kommer forbi, men bare langs dødlinja."),(30.4,"Ballen går ut over dødlinja, og Norge har forsvart seg ut av det.")]),
]
if __name__=="__main__":build("6",6,[(0,"NOR",1)],S)
