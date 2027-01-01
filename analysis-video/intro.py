import sys;sys.path.insert(0,".");from lag import *
def bg(a,t):
    c=cv2.VideoCapture(SRC%a);c.set(1,int(t*30));_,im=c.read();b=cv2.resize(cv2.GaussianBlur(cv2.resize(im,(480,270)),(0,0),9),(1920,1080)).astype("f4")*.28+np.array(INK[::-1],"f4")*.72
    return Image.fromarray(np.clip(b[...,::-1],0,255).astype("u1"))
def ring(d,x,y,col):d.ellipse((x-34,y-13,x+34,y+13),outline=col,width=6)
Y=(255,222,40);R=(235,50,62)
def intro():
    im=bg(1,0);d=ImageDraw.Draw(im);d.rectangle((150,210,162,826),fill=YEL);d.text((200,206),"FOOTALYSIS  ·  VM 2026, ÅTTEDELSFINALE",font=F("semi",36),fill=YEL);ct(d,(196,242),"BRASIL–NORGE 1–2",F("cond",132),"white")
    d.text((200,408),"Seks situasjoner, lest av modellen",font=F("semi",40),fill=(190,206,214));y=500
    ring(d,240,y+28,Y);ring(d,330,y+28,R);d.text((420,y),"Spillerne modellen har funnet, Brasil i gult og Norge i rødt",font=F("reg",40),fill="white");y+=84
    d.polygon([(206,y+44),(250,y+4),(350,y+10),(364,y+50),(280,y+58)],fill=(59,147,160),outline="white");d.text((420,y),"Blokken, altså formen på laget som forsvarer",font=F("reg",40),fill="white");y+=84
    d.line((206,y+28,364,y+28),fill=YEL,width=9);d.text((420,y),"Bakerste forsvarsledd, og avstanden derfra til eget mål",font=F("reg",40),fill="white");y+=84
    d.ellipse((240,y+22,330,y+56),outline="white",width=8);d.polygon([(285,y+22),(262,y-10),(308,y-10)],fill="white");d.text((420,y),"Spilleren med ballen, merket for hånd fra TV-bildet",font=F("reg",40),fill="white")
    return np.array(im)[...,::-1].astype("f4")
def slutt():
    im=bg(5,20);d=ImageDraw.Draw(im);d.rectangle((150,330,162,760),fill=YEL);d.text((200,322),"SLIK ER TALLENE MÅLT",font=F("semi",36),fill=YEL);ct(d,(196,362),"FRA PIKSLER TIL METER",F("cond",132),"white");y=540
    for l in wrap(d,"Modellen finner spillerne ti ganger i sekundet og bruker linjene på banen til å regne ut hvor de står. Den måler bare dem kameraet ser. Posisjonene er ikke kontrollert mot offisielle sporingsdata.",F("reg",44),1480):d.text((200,y),l,font=F("reg",44),fill="white");y+=58
    return np.array(im)[...,::-1].astype("f4")
def lag(S,dur,o):
    n=int(dur*30);p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1920x1080","-r","30","-i","-","-f","lavfi","-i",f"anullsrc=r={SR}:cl=stereo","-shortest","-c:v","libx264","-preset","fast","-threads","2","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k",o],stdin=subprocess.PIPE)
    for i in range(n):p.stdin.write(np.clip(S*min(1,(i+1)/8,(n-i)/8),0,255).astype("u1").tobytes())
    p.stdin.close();p.wait()
A,B=intro(),slutt();os.makedirs("out",exist_ok=True);cv2.imwrite("out/intro.jpg",cv2.resize(np.vstack([A,B]),(960,1080)))
if len(sys.argv)>1:lag(A,7,"out/0.mp4");lag(B,6,"out/7.mp4")
