import sys;sys.path.insert(0,".");from lag import *
R=(255,255,255);p=lambda x,y:("p",(x,y))
S=[
 ("slate","6 AV 6  ·  90+1. MINUTT  ·  0–2","BESKYTTE EN TOMÅLSLEDELSE","Norge leder 2–0 og forsvarer eget felt","Norge er laget uten ball igjen. Se hvor lavt og smalt de står, og hvor få som blir igjen foran.",4.5),
 ("play",12.5,23.0,[(12.5,"Brasil sender ballen fram på sin høyreside. Norge løper hjemover."),(16.0,"Bakre ledd faller helt inn i eget felt. Alle prioriterer å tette foran mål."),(20.0,"Brasil må hente ballen ut igjen. Norge blir stående lavt i stedet for å støte.")]),
 ("freeze",23.0,[("zone",[p(275,440),p(322,450),p(735,400),p(768,345),p(917,345),p(765,470),p(480,560)],BC[2]),("dist",p(1683,530),p(765,470)),("tag",(1683,530),"Haaland","o"),("tag",(480,560),"Bobb","u")],"Kompakt foran eget mål","Med to måls ledelse trenger ikke Norge å vinne ballen høyt. Haaland er oppspillspunktet, {0} meter fra nærmeste medspiller.",7,"nede"),
 ("play",23.0,28.6,"Brasil slår inn i feltet. Norge har folk nok til å være først på ballen og på andreballen."),
 ("freeze",28.6,[("zone",[p(590,520),p(720,410),p(825,360),p(1077,290),p(1220,335),p(1172,410),p(822,480)],BC[2]),("tag",(776,600),"Vinícius Jr.","u"),],"Folk foran mål","Åtte norske utespillere er innenfor 20 meter fra eget mål. Vinícius Jr. har ballen, men ingen åpen vei mot mål.",7,"nede"),
 ("play",28.6,31.9,"Brasil må flytte ballen langs kanten av feltet for å lete etter skuddrom. Haaland er ute av bildet her, så modellen ser ham ikke."),
]
if __name__=="__main__":build("5",5,[(0,"NOR",-1)],S)
