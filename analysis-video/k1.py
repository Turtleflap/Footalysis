import sys;sys.path.insert(0,".");from lag import *
R=(255,255,255);p=lambda x,y:("p",(x,y))
S=[
 ("slate","2 AV 6  ·  20. MINUTT  ·  0–0","KOMPAKT MIDTBLOKK","Brasil uten ball, Norge bygger tålmodig","Se på avstanden mellom leddene, og på hvor mye plass som blir igjen på den siden der ballen ikke er.",4.5),
 ("play",0,8.0,[(0,"Det fargede feltet viser formen på laget uten ball. Den lyseblå linja er bakre ledd."),(4.2,"Brasil faller ned og lar Norge ha ballen foran seg.")]),
 ("freeze",8.0,[("line",[p(98,780),p(348,600),p(556,480),p(845,370)],YEL),("line",[p(685,820),p(924,640),p(1014,510),p(1101,415)],R),("line",[p(1549,670),p(1912,590)],BC[0]),("dist",p(348,600),p(924,640),"x"),("dist",p(924,640),p(1549,670),"x"),("tag",(98,780),"Bakre ledd","o"),("tag",(685,820),"Midtbaneledd","u"),("tag",(1549,670),"Første pressledd","u"),("tag",(638,590),"Haaland","h"),("tag",(752,690),"Nusa","u")],"4-4-2 i midtblokk","To firere med {0} meter mellom seg, og to på topp. Haaland og Nusa leter etter rom akkurat der.",7),
 ("play",8.0,14.0,"Norge spiller seg framover på høyresida. Brasil forskyver hele laget mot ballen."),
 ("freeze",14.0,[("line",[p(209,486),p(678,453),p(586,375)],YEL),("dist",p(515,733),p(1604,901)),("tag",(1604,901),"Møller Wolfe","v"),("tag",(515,733),"Rayan","u"),("tag",(486,713),"Berg","v")],"Hele blokken forskyver","Brasil flytter seg mot ballen, og Rayan trekker inn og tar Berg. Da har Møller Wolfe {0} meter til nærmeste brasilianer.",7),
 ("play",14.0,28.0,[(14.0,"Laget krymper i begge retninger, og mellomrommet blir trangt."),(19.5,"Blokken synker. Nå er bakre ledd under 25 meter fra eget mål, og modellen leser lav blokk."),(24.5,"Norge flytter ballen rundt blokken, men kommer ikke gjennom.")]),
 ("freeze",28.0,[("line",[p(237,570),p(413,490),p(950,395)],YEL),("line",[p(718,700),p(812,545),p(888,465),p(1117,410)],R),("line",[p(1392,585),p(1354,455)],BC[0]),("dist",p(718,700),p(1672,870)),("arrow",p(1135,380),p(1672,870),TC["NOR"],1.5,.4),("tag",(1672,870),"Møller Wolfe","u"),("tag",(718,700),"Rayan","v"),("tag",(587,595),"Berg","v"),("tag",(383,540),"Haaland","v")],"Ballfjern side er fortsatt åpen","Møller Wolfe har {0} meter til nærmeste brasilianer i bildet. Svaret på en så smal blokk er en rask spillvending.",7),
 ("play",28.0,31.9,"Norge velger støttepasningen bakover, og Brasil får tid til å skyve opp igjen."),
]
if __name__=="__main__":build("1",1,[(0,"BRA",-1)],S)
