"""python sonido.py EPISODIO SALIDA.wav  — voz + música y efectos sintetizados aquí."""
import sys,subprocess,wave,numpy as np
ep,sal=sys.argv[1:3]; R=48000; FIN=dict(gimnasio=7.9,nevera=8.4,alarma=7.5,movil=7.3)[ep]; N=int(FIN*R); D=__file__.rsplit('/',1)[0] if '/' in __file__ else '.'
rng=np.random.default_rng(7); T=lambda d:np.arange(int(d*R))/R; fx=np.zeros(N); mu=np.zeros(N)
def pon(b,t,x,v=1.,vuelta=False):
    i=int(t*R)
    if vuelta: np.add.at(b,(i+np.arange(len(x)))%N,x*v); return
    x=x[:max(0,N-i)]; b[i:i+len(x)]+=x*v
def banda(x,a,b):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/R);return np.fft.irfft(F/(1+(a/np.maximum(f,1))**4)/(1+(f/b)**4),len(x))
rui=lambda d,a,b:banda(rng.standard_normal(int(d*R)),a,b)
tono=lambda f,d,c,arm=((1,1),(2,.3)):sum(a*np.sin(2*np.pi*f*k*T(d)) for k,a in arm)*np.exp(-T(d)*c)*np.minimum(1,T(d)/.004)
pizz=lambda m,d=.5:tono(440*2**((m-69)/12),d,9,((1,1),(2,.45),(3,.2),(4,.08)))
def barrido(f0,f1,d,c=4): t=T(d);f=f0*(f1/f0)**(t/d);return np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-t*c)*np.minimum(1,t/.005)
pop=lambda f=420:barrido(f,f*2.1,.11,14)
golpe=lambda:barrido(150,55,.28,11)+.25*rui(.28,200,2500)*np.exp(-T(.28)*40)
fus=lambda d=.3:rui(d,500,5000)*np.sin(np.pi*T(d)/d)**2*.5
cruj=lambda:np.concatenate([rui(.05,1800,9000)*np.exp(-T(.05)*70)*a for a in(1,.5,.8,.4)])
grillo=lambda:np.sin(2*np.pi*4300*T(.5))*(np.sin(2*np.pi*17*T(.5))>.2)*np.sin(np.pi*T(.5)/.5)
trist=lambda:np.concatenate([tono(f,d,3.2,((1,1),(2,.5),(3,.35),(5,.12))) for f,d in((311,.22),(294,.22),(277,.5))])
# música: pizzicato en compases que encajan justo en la duración
comp=4; neg=FIN/(comp*4); ac=[(48,[64,67]),(45,[60,64]),(41,[60,65]),(43,[59,65])]; mel={'gimnasio':[72,76,79,76],'nevera':[76,74,72,74],'alarma':[67,72,76,72],'movil':[69,72,76,74]}[ep]
for c,(b,a) in enumerate(ac):
    t0=c*4*neg
    for k,m in enumerate((b,b+7,b,b+7)): pon(mu,t0+k*neg,pizz(m,.45),.9 if k%2==0 else .6,True)
    for k in(.5,1.5,2.5,3.5):
        for m in a: pon(mu,t0+k*neg,pizz(m,.28),.34,True)
    for k,m in zip((0,1,1.5,3),mel): pon(mu,t0+k*neg,pizz(m+(0,-3,-3,-1)[c],.4),.42,True)
if ep=='gimnasio':
    pon(fx,0,golpe(),.6)
    for t in(.30,1.25,6.0): pon(fx,t,cruj(),.20)
    pon(fx,.97,np.concatenate([tono(1047,.09,18),tono(1568,.35,9)]),.35); pon(fx,2.95,fus(),.5); pon(fx,3.06,golpe(),.5)
    for t in(3.8,4.05,4.3,4.55): pon(fx,t,barrido(210,150,.16,9),.35)
    pon(fx,5.27,grillo(),.07); pon(fx,5.58,fus(.25),.4); pon(fx,5.92,pop(),.35)
if ep=='nevera':
    ab=lambda:barrido(90,160,.16,12)+.4*rui(.16,300,3000)*np.exp(-T(.16)*18); ce=golpe
    for t in(.88,1.68,2.40,4.60,7.52): pon(fx,t,ab(),.55)
    for t in(.28,1.42,2.14,4.44,6.40): pon(fx,t,ce(),.75)
    for t in(1.50,2.22): 
        for i in range(5): pon(fx,t+i*.035,tono(1900,.03,90),.22)
    for i in range(8): pon(fx,6.5+i*.11,tono(1900,.03,90),.15)
    pon(fx,3.0,fus(.25),.4); pon(fx,5.72,grillo(),.07); pon(fx,5.95,fus(.2),.35); pon(fx,6.47,pop(),.35)
if ep=='alarma':
    def ring(d): t=T(d); return (np.sin(2*np.pi*1480*t)+.6*np.sin(2*np.pi*1975*t)+.3*np.sin(2*np.pi*3150*t))*(.55+.45*np.sign(np.sin(2*np.pi*13*t)))*np.minimum(1,(d-t)/.01)
    pon(fx,0,ring(.93),.16); pon(fx,.92,golpe(),.9); pon(fx,1.92,np.concatenate([tono(1568,.08,20),tono(1047,.25,12)]),.28)
    pon(fx,2.97,ring(1.54),.13); pon(fx,3.15,barrido(220,760,.28,5),.35); pon(fx,4.50,golpe(),.9); pon(fx,5.3,fus(.2),.35); pon(fx,5.83,barrido(420,130,.4,5),.25); pon(fx,6.2,golpe(),.3); pon(fx,5.62,pop(),.35)
    for t in(2.1,6.55): pon(fx,t,rui(.6,120,700)*np.sin(np.pi*T(.6)/.6)**2*(.6+.4*np.sin(2*np.pi*26*T(.6))),.20)
if ep=='movil':
    av=lambda:np.concatenate([tono(880,.11,12),tono(660,.25,9)])
    pon(fx,.02,av(),.35); pon(fx,1.0,barrido(240,420,.4,2),.16); pon(fx,2.08,barrido(420,200,.25,6),.2); pon(fx,2.44,fus(.22),.4)
    for t in(2.75,3.2): pon(fx,t,av(),.22)
    pon(fx,3.95,tono(740,.12,12),.25); pon(fx,4.25,barrido(900,90,.38,5),.5); pon(fx,5.08,fus(.2),.35)
    for i in range(6): pon(fx,5.35+i*.13,tono(1300,.03,80),.25)
    pon(fx,5.42,pop(),.3)
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{D}/voz/{ep}.mp3','-ac','1','-ar',str(R),'-f','s16le','-'],capture_output=True,check=True).stdout,'<i2')/32768
v=v[:N]; v=np.pad(v,(0,N-len(v))); act=np.convolve(np.abs(v),np.ones(4800)/4800,'same')>.012; duc=np.convolve(act,np.ones(6000)/6000,'same')
rms=lambda x:np.sqrt((x[np.abs(x)>1e-4]**2).mean()); v*=.13/rms(v); mu*=.030/rms(mu); m=v+mu*(1-.45*duc)+fx*.30*(1-.45*duc)
i=int(.004*R); m[:i]*=np.linspace(0,1,i); i=int(.03*R); m[-i:]*=np.linspace(1,0,i); m=np.tanh(m*1.1)
w=wave.open(sal,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((m/np.abs(m).max()*.9*32767).astype('<i2').tobytes())
