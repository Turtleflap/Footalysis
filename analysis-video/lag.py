import sys;sys.path.insert(0,".");from render import *
SR=48000
def slate(img,nr,title,sub,txt):
    b=cv2.GaussianBlur(cv2.resize(img,(480,270)),(0,0),9);b=cv2.resize(b,(1920,1080)).astype("f4")*.28+np.array(INK[::-1],"f4")*.72;im=Image.fromarray(np.clip(b[...,::-1],0,255).astype("u1"));d=ImageDraw.Draw(im)
    d.rectangle((150,330,162,330+430),fill=YEL);d.text((200,322),nr,font=F("semi",36),fill=YEL);ct(d,(196,362),title,F("cond",132),"white");d.text((200,528),sub,font=F("semi",40),fill=(190,206,214));y=610
    for l in wrap(d,txt,F("reg",44),1480):d.text((200,y),l,font=F("reg",44),fill="white");y+=58
    return np.array(im)[...,::-1].astype("f4")
def build(name,a,side,segs,drop=(),out=None,note=None,ovl=99.,only=None):
    C=Clip(a,side,drop);c=cv2.VideoCapture(SRC%a);c.set(1,0);_,first=c.read()
    pcm=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",SRC%a,"-f","s16le","-ac","2","-ar",str(SR),"-"],capture_output=True).stdout,"<i2").reshape(-1,2)
    o=out or f"out/{name}.mp4";os.makedirs("out",exist_ok=True)
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1920x1080","-r","30","-i","-","-c:v","libx264","-preset","fast","-threads","2","-crf","19","-pix_fmt","yuv420p",o+".v.mp4"],stdin=subprocess.PIPE);snd=[];w=lambda x:p.stdin.write(np.clip(x,0,255).astype("u1").tobytes());tot=0;pos=-1
    for s in segs:
        if s[0]=="slate":
            n=int(s[5]*30);S=slate(first,*s[1:5])
            for i in range(n):w(S*min(1,(i+1)/8,(n-i)/8))
            snd.append(np.zeros((n*SR//30,2)));tot+=n
        if s[0]=="play":
            f0,f1=int(round(s[1]*30)),min(int(round(s[2]*30)),C.n);c.set(1,f0);caps=s[3] if isinstance(s[3],list) else [(s[1],s[3])]
            for f in range(f0,f1):
                ok,im=c.read()
                if not ok:f1=f;break
                t=f/30;tx=[q for q in caps if q[0]<=t+1e-6];tx=tx[-1][1] if tx else None;fd=min(1,(f-f0+1)/10 if s[1]<.2 or s[1] in C.__dict__.get("fresh",()) else 1)
                w(frame(C,im,t,tx,note=note,fade=fd) if t<ovl else im if not tx else capt(im,tx))
            x=pcm[f0*SR//30:f1*SR//30].astype("f4");m=min(len(x)//2,SR//6);r=np.linspace(0,1,m)[:,None];x[:m]*=r;x[-m:]*=r[::-1];x=np.r_[x,np.zeros(((f1-f0)*SR//30-len(x),2))] if len(x)<(f1-f0)*SR//30 else x;snd.append(x);tot+=f1-f0
        if s[0]=="freeze":
            _,t,spec,head,tx,dur=s[:6];low=len(s)>6;c.set(1,int(round(t*30)));_,im=c.read();n=int(dur*30);_,info=freeze(C,im,t,spec,1.);tx=tx.format(*[f"{v:.0f}" for v in info]);print(name,t,info,"|",tx);last=None
            for i in range(n):
                pr=min(1,i/30)
                if pr<1 or last is None:fr,_=freeze(C,im,t,spec,pr);last=fr.copy() if pr>=1 else None
                else:fr=last.copy()
                m=caption(tx,head,1440,34);U.put(fr,m,100,1040-m.shape[0] if low else C.py-4,min(1,i/10));w(fr)
            snd.append(np.zeros((n*SR//30,2)));tot+=n
    p.stdin.close();p.wait();np.concatenate(snd).astype("<i2").tofile(o+".pcm")
    subprocess.run(["ffmpeg","-v","error","-y","-i",o+".v.mp4","-f","s16le","-ac","2","-ar",str(SR),"-i",o+".pcm","-c:v","copy","-c:a","aac","-b:a","160k",o],check=True);os.remove(o+".v.mp4");os.remove(o+".pcm");print(name,"ferdig",tot/30,"s",os.path.getsize(o)//1000,"kB")
def capt(im,tx):o=im.astype("f4");m=caption(tx);U.put(o,m,100,1040-m.shape[0]);return o
