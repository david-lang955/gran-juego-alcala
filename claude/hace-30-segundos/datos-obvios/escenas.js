// Las cuatro escenas. Tiempos tomados de la voz (ver voz/tiempos.json).
function pildora(t,a,s){const k=reb(a,a+.25,t)*(t<FIN-.2?1:1);if(t<a)return;en(474,592,0,k,()=>{g.font='800 40px M';const w=g.measureText(s).width+64;f(rr(-w/2,-39,w,78,39),'#ffd92e',{dx:0,dy:-7});tx(s,0,1,40,K,{p:800})})}
function pesa(x,y,e,c='#4b5578',r=0){en(x,y,r,e,()=>{f(rr(-70,-12,140,24,8),'#c9cfe0',{dx:0,dy:-7});for(const s of[-1,1]){f(rr(s*82-20,-58,40,116,12),c);f(rr(s*118-14,-40,28,80,10),c)}})}
function tela(x,y,r,sx,sy){const a=i=>[x+sx*Math.cos(i*Math.PI/8)*r,y+sy*Math.sin(i*Math.PI/8)*r];g.globalAlpha=.9;for(let i=0;i<5;i++){const[q,s]=a(i);li(`M${x},${y}L${q},${s}`,'#fff',3.5)}for(const k of[.4,.7,.95]){let d='';for(let i=0;i<5;i++){const q=x+sx*Math.cos(i*Math.PI/8)*r*k,s=y+sy*Math.sin(i*Math.PI/8)*r*k;d+=i?`Q${x+sx*Math.cos((i-.5)*Math.PI/8)*r*k*.86},${y+sy*Math.sin((i-.5)*Math.PI/8)*r*k*.86} ${q},${s}`:`M${q},${s}`}li(d,'#fff',3)}g.globalAlpha=1}
function lampara(x,y,e,on=1){en(x,y,0,e,()=>{f(rr(-62,-14,124,26,12),'#6b4a7a');li('M0,-14V-520',K,24);li('M0,-14V-520','#8b6699',11);f('M-64,-700H64L104,-520H-104Z','#ffd98a',{dx:-12,dy:0});if(on)luz(0,-560,420,'#ffd27a',.45)})}
function bol(){f('M-78,-20H78C74,40 40,62 0,62C-40,62 -74,40 -78,-20Z','#5aa9e6');li('M-60,8Q0,30 60,8','#fff',7)}
function patatas(){const r=az(4);for(let i=0;i<13;i++)en(-62+r()*124,-26-r()*30,r()*6,1,()=>f('M-20,0Q0,-20 20,0Q0,14 -20,0Z',i%3?'#ffd05a':'#f7b93a',{l:5,dx:-3,dy:-3}))}
// ========== GIMNASIO ==========
function salonG(t,fase){pared('#6fb9b8',1470,'rayas');suelo('#c98d5e',1470);ventana(70,660,250,330,'#9fdcff',()=>{nubes(t,70,680,250);f(el(120,985,120,60),'#5fbf7a',{l:0});f(el(280,990,110,46),'#4aa868',{l:0})},'#f3c14f');
 cuadro(722,690,150,200,()=>{g.fillStyle='#ffe9c9';g.fillRect(722,690,150,200);en(-95,-10,0,1,()=>f('M870,860C840,820 850,760 880,765C890,740 930,740 935,775C965,790 950,850 925,862Z','#e86a5b',{l:5}));tx('2027',797,868,34,K)});
 lampara(1050,1480,1.02,0);sofa(110,1230,860,'#e5654f',t);
 const com=((t*1.05)%1+1)%1,b=su(.0,.35,com)-su(.55,.9,com),no=fase?0:su(2.25,2.4,t)*(1-su(2.85,3,t)),mov=Math.sin(t*19)*no;
 persona(520,1290,{t,pan:'#4a5aa8',mI:[mz(-36,-20,b)-20*0,mz(-92,-268,b)],mD:[92,-72],cI:1,cD:-1,hI:{a:b>.5?2.6:.4},hD:{a:.9},pI:[-96,146],pD:[104,146],ropa:'#f2b531',estampa:r=>{f(el(0,-108+r,42),'#fff',{l:6,dx:-3,dy:-3});li(`M-22,${-108+r}H22M-22,${-122+r}v28M22,${-122+r}v28`,'#e5654f',9)},cab:{cinta:1,m:fase?[Math.sin(t*1.7)>.3?.9:0,-.1]:no?[mov*.9,0]:[t<.9?-.1:.35,t>1&&t<2.1?-.8:.1],r:mov*.10,b:b>.75?'o':'come',a:.5,p:(t%2.3)>2.18?1:.28,c:[t>1&&t<2?.8:0,-.2]}});
 en(618,1222,0,1,()=>{patatas();bol()});mano(700,1222,.5);brazos(110,1230,860,'#e5654f');
 gato(912,1124,.86,t,{m:[-.9,.2],ojo:(t%3.1)>2.95?0:.75});
 // trastos sin usar
 en(250,1640,0,1.06,()=>{sombra(0,76,170,26);li('M-90,-50C-90,-150 90,-150 90,-50',K,26);li('M-90,-50C-90,-150 90,-150 90,-50','#35406b',13);f(rr(-150,-62,300,140,48),'#4666c9');li('M-120,-14H120',os('#4666c9',.5),7);f(rr(-64,6,128,48,10),'#fff',{l:6});tx('GYM',0,31,38,K);tela(-132,-52,92,1,1)});
 sombra(760,1706,180,26);pesa(760,1650,1.12);tela(646,1590,84,1,1);en(690,1596+Math.sin(t*2)*16,0,1,()=>{li(`M0,-9V-${46+Math.sin(t*2)*16}`,'#fff',3);f(el(0,0,12),K,{s:0,l:0});li('M-22,-10L22,10M-22,10L22,-10M-24,0H24',K,4)});
 luz(200,820,620,'#fff0b8',.35)}
function calleG(t){const u=t-3.04;pared('#8f7cc9',1500,'puntos');suelo('#a8744d',1500);
 const x=80,y=610,w=480,h=890,no=su(.7,.85,u)*(1-su(1.55,1.75,u)),mv=Math.sin(u*17)*no;
 g.save();g.clip(rr(x,y,w,h,0));g.fillStyle='#8fd6ff';g.fillRect(x,y,w,h);nubes(t,x,y+10,w);for(const[a,b,c]of[[90,330,'#c8b6e8'],[440,300,'#f2c6a0']])f(rr(x+a-130,y+b,180,700,8),c,{l:6});
 f(rr(x-10,y+720,w+20,240,0),'#7d8296',{dy:0,l:6});li(`M${x+30},${y+800}h90M${x+190},${y+800}h90M${x+350},${y+800}h90`,'#fff',12);
 en(x+w/2+mv*16,y+715,mv*.035,[1+.03*Math.sin(t*3),1.03-.03*Math.sin(t*3)],()=>{f(rr(-170,-430,340,430,14),'#e5564a');f(rr(-192,-470,384,56,12),'#40497a');for(const s of[-1,1]){f(el(s*66,-232,46,54),'#fff',{s:0});const q=mv*18+(no?0:22*Math.sin(u*2.2));g.fillStyle=K;g.fill(el(s*66+q,-226,22));g.fillStyle='#fff';g.fill(el(s*66+q-7,-235,8));li(`M${s*66-36},${-302+s*4}l72,${no?s*-10:0}`,K,13)}
  f(rr(-62,-118,124,118,10),'#9fe0ff',{dy:0});li('M0,-118V0',K,7);li('M-20,-64v22M20,-64v22',K,7);f(rr(-152,-412,304,82,14),'#fff',{l:7,dx:0,dy:-8});tx('GIMNASIO',0,-370,54,K);pesa(0,-512,.72,'#ffd92e')});
 g.restore();li(rr(x,y,w,h,4),K,50);li(rr(x,y,w,h,4),'#f4e6cf',34);li(rr(x+18,y+18,w-36,h-18,2),K,6);
 f(`M${x+w+14},${y-8}L${x+w+96},${y-62}V${y+h+62}L${x+w+14},${y+h}Z`,'#c9733f',{dx:-8});f(el(x+w+80,y+470,15),'#ffd92e',{l:6});
 f('M90,1560H540L590,1650H30Z','#6b9e5b',{dy:-9});tx('HOLA',310,1606,62,'#eaf7d8');
 const tr1=su(1.5,1.9,u);persona(830,1214,{t,e:1,incl:-.07+.05*tr1,mI:[mz(-150,-112,tr1),mz(-168,10,tr1)],mD:[116,6],hI:{a:tr1<.5?1.2:.1},pI:[-54,246],pD:[54,246],ropa:'#f2b531',cab:{cinta:1,m:[-1,-.1],r:-.05+.16*tr1,b:tr1>.5?'triste':'o',a:.3+.2*Math.sin(u*3),p:(u>1.1&&u<1.22)?1:mz(.05,.35,tr1),c:[mz(1,.2,tr1),mz(0,-1,tr1)]},hD:{a:-.1}});
 gato(960,1700,.9,t,{m:[-1,-.4],ojo:1});luz(320,1000,700,'#fff3c4',.3)}
function ESC_gimnasio(t){if(t<3.04||t>=5.62){const s3=t>=5.62,T=s3?t-5.62:t;g.save();s3?cam(540,960,1.10-.10*su(0,2.1,T)):cam(mz(540,520,su(0,3,t)),mz(960,1010,su(0,3,t)),1+.13*su(0,3,t));salonG(s3?t-FIN:t,s3);g.restore();
  if(!s3){const k=reb(.95,1.2,t)*(1-su(2.1,2.3,t));if(t>.95&&k>0)en(474,606,0,k,()=>{f(rr(-330,-56,660,112,34),'#fff',{dx:0,dy:-8});f(rr(-310,-36,72,72,18),'#e5564a',{l:5});pesa(-274,0,.20,'#fff');tx('GIMNASIO',-214,-18,36,K,{a:'left'});tx('Cuota pagada',-214,24,34,'#5b5570',{a:'left',p:800});f(el(276,0,28),'#35b26b',{l:5});li('M264,0l9,10l16,-20','#fff',8)})}else pildora(t,5.9,'Mándaselo a quien paga y no va')}
 else{g.save();const u=t-3.04;cam(mz(540,548,su(0,2.5,u)),mz(970,1000,su(0,2.5,u)),1+.05*su(0,2.5,u));calleG(t);g.restore()}}
// ========== NEVERA ==========
function limon(x,y,e,t,tr){en(x,y,0,e,()=>{f(el(0,0,76),'#ffd92e');g.fillStyle='#fff8d0';g.fill(el(0,0,61));for(let i=0;i<8;i++)en(0,0,i*Q/8,1,()=>{g.fillStyle='#ffe45c';g.fill(P('M-17,-54Q0,-62 17,-54L0,-8Z'))});for(const s of[-1,1]){if((t%1.9)>1.78)li(`M${s*25-12},-2h24`,K,7);else{g.fillStyle=K;g.fill(el(s*25,-4,11,14));g.fillStyle='#fff';g.fill(el(s*25-3,-9,4))}}li(tr?'M-15,30Q0,18 15,30':'M-14,24H14',K,7)})}
function comida(n,x,y,e,t){en(x,y,0,e,()=>{if(n==0){f('M-34,0V-120C-34,-150 -16,-150 -16,-172H16C16,-150 34,-150 34,-120V0Z','#e5483f');f(rr(-18,-204,36,36,7),'#fff');f(rr(-34,-98,68,56,4),'#fff',{l:5,s:0});tx('K',0,-69,44,'#e5483f')}
 else if(n==1){f(el(0,-42,34,43),'#fff4e2');li('M-14,-58q6,-10 14,-12','#fff',6)}
 else if(n==2){f(rr(-92,-84,184,84,18),'#a6dcef');f(rr(-102,-108,204,30,12),'#3f8fd0');g.globalAlpha=.85;f('M-70,-16C-70,-60 -30,-48 -10,-56C20,-66 66,-52 70,-16Z','#7fae4b',{l:5});g.globalAlpha=1;tx('?',0,-38,48,'#fff',{l:9})}
 else if(n==3){f(rr(-36,-112,72,112,16),'#b5d96b');f(rr(-41,-136,82,32,8),'#d8dce8');f(rr(-30,-82,60,48,4),'#fff',{l:5,s:0});li('M-16,-64h32M-16,-52h20',K,5)}})}
function reloj(x,y,r,m){f(el(x,y,r),'#fff',{dx:-6,dy:-6,s:'#d8d2ea'});for(let i=0;i<12;i++){const a=i*Q/12;li(`M${x+Math.cos(a)*r*.78},${y+Math.sin(a)*r*.78}L${x+Math.cos(a)*r*.88},${y+Math.sin(a)*r*.88}`,K,i%3?4:8)}const a=m*Q/60-Math.PI/2,b=(9+m/60)*Q/12-Math.PI/2;li(`M${x},${y}L${x+Math.cos(b)*r*.45},${y+Math.sin(b)*r*.45}`,K,12);li(`M${x},${y}L${x+Math.cos(a)*r*.7},${y+Math.sin(a)*r*.7}`,'#e5483f',8);f(el(x,y,8),K,{l:0,s:0})}
function cocina(t,ab,m,op={}){pared('#f6cf8b',1470,'azulejo');suelo('#d9dbe8',1470,'damero');
 // encimera y armario
 f(rr(650,640,520,190,10),'#4fa39a');li('M910,640V830',K,7);for(const q of[886,934])li(`M${q},770v34`,K,12);
 f(rr(640,1160,560,320,8),'#4fa39a');li('M920,1190V1460',K,7);f(rr(618,1122,600,52,10),'#f4ead8',{dy:-12});
 en(1005,1122,0,1,()=>{f(rr(-62,-112,124,112,20),'#e5654f');f('M-50,-112Q0,-146 50,-112Z','#e5654f');li('M62,-84C108,-84 108,-34 62,-34',K,20);li('M62,-84C108,-84 108,-34 62,-34','#e5654f',8);for(let i=0;i<2;i++){const u=(t*.6+i/2)%1;g.globalAlpha=.6*(1-u);li(`M${-14+i*28},${-150-u*70}q16,-16 0,-32q-16,-16 0,-32`,'#fff',9);g.globalAlpha=1}});
 reloj(584,742,62,m);
 const x=96,y=700,w=400,h=800;sombra(x+w/2+20,y+h+14,270,30);f(rr(x-14,y-14,w+28,h+28,34),'#dfe7f2');
 g.save();g.clip(rr(x+10,y+10,w-20,h-20,20));const q=g.createLinearGradient(0,y,0,y+h);q.addColorStop(0,'#fffef0');q.addColorStop(1,'#cfeaf7');g.fillStyle=q;g.fillRect(x,y,w,h);for(const s of[230,430,600])f(rr(x-10,y+s,w+20,18,4),'#a9cfe2',{l:5,s:0});comida(0,x+110,y+230,.8,t);comida(1,x+230,y+230,.8,t);comida(3,x+320,y+230,.9,t);limon(x+200,y+374,.74,t,1);comida(2,x+200,y+600,1,t);f(rr(x+24,y+640,w-48,130,16),'#d6f0fa',{l:6});li(`M${x+150},${y+672}h100`,K,9);g.restore();li(rr(x+10,y+10,w-20,h-20,20),K,7);
 if(ab>.02)luz(x+w/2+80,y+h/2,760,'#fff8d0',.55*ab);
 const c=Math.cos(ab*1.95),s=Math.sin(ab*1.95),X=x-10+(w+20)*c,dy=70*s;
 const puerta=()=>{const a=[[x-12,y-12],[X,y-12-dy],[X,y+h+12+dy*.9],[x-12,y+h+12]];f('M'+a.map(p=>p.join()).join('L')+'Z',c>0?'#f4f8ff':'#c7d3e4',{dx:-10,dy:-6});if(c>0){const L=(k,v)=>[mz(x-12,X,k),mz(y-12,y-12-dy,k)+(h+24+mz(0,dy*1.9,k))*v];const l=(k0,v0,k1,v1,co,an)=>li(`M${L(k0,v0)}L${L(k1,v1)}`,co,an);l(0,.33,1,.33,K,7);l(.88,.40,.88,.62,K,24);l(.88,.40,.88,.62,'#8f9bb5',11);l(.88,.16,.88,.27,K,24);l(.88,.16,.88,.27,'#8f9bb5',11);if(c>.6){const[i,j]=L(.42,.52);en(i,j,-.06,[c,1],()=>{f(rr(-70,-84,140,168,4),'#ffe98a',{l:5});tx('NO HAY',0,-32,27,K);tx('NADA',0,4,27,K);tx('NUEVO',0,40,27,K);f(el(0,-80,13),'#e5483f',{l:5})})}}};
 puerta();
 const man=[lim(X,x+60,x+w+6),y+h*.47],ex=800,ey=1222;
 persona(ex,ey,{t,pan:'#7a5fc0',ropa:'#f28aa0',zap:'#ff9f5a',suela:'#fff',calcetin:1,incl:-.05-.06*ab,mI:[man[0]-ex+18,man[1]-ey],hI:{a:1.5,puno:1},mD:op.rasca?[70+Math.sin(t*20)*6,-392]:[92,-70],hD:{a:op.rasca?2.7:.9},cD:-1,cI:1,pI:[-50,240],pD:[56,240],estampa:r=>{for(const[a,b]of[[-52,-150],[40,-160],[-10,-90],[60,-60],[-60,-50]])f(el(a,b+r,11),'#fff',{l:0,s:0})},cab:{gafas:1,m:op.m||[-1,ab>.5?.05:0],b:op.b||(ab>.5?'o':'seria'),a:.25,p:(t%1.7)>1.6?1:.15,c:op.c||[ab>.5?.7:0,-.3*(1-ab)],despeinado:1}});
 gato(610,1690,.9,t,{m:[-.5,-.9],ojo:1})}
function dentro(t){const u=t-3.1,ab=1-su(1.22,1.36,u)+su(1.50,1.68,u),dos=u>1.43;g.save();cam(540,1000,1+.05*su(0,1.3,u)+(dos?.10*su(1.6,2.9,u):0));
 pared('#f6cf8b',1900,'azulejo');f(rr(700,560,520,300,10),'#4fa39a');
 const ac=dos?su(1.7,2.2,u):0;persona(540,1420+60*ac,{t,e:1.34+.10*ac,ropa:'#f28aa0',pan:'#7a5fc0',zap:'#ff9f5a',suela:'#fff',calcetin:1,pI:[-50,240],pD:[50,240],mI:[-300,-60],mD:[300,-60],cI:1,cD:-1,cab:{m:[dos?.9*Math.sin(u*6)*(1-su(2.2,2.4,u)):Math.sin(u*4.5)*.9,.75],p:(u>.55&&u<.66)?1:dos&&u>2.25?.45:.02,c:dos&&u>2.25?[0,-.9]:[1,-.3],b:dos&&u>2.25?'triste':'o',a:dos?.25:.45,r:.05*Math.sin(u*3),despeinado:1}});
 luz(540,1500,620,'#dff4ff',.22);
 // marco y baldas en primer plano
 for(const s of[0,1]){const X=s?1080:0,d=s?-1:1;f(`M${X-d*300},100H${X+d*64}L${X+d*96},420V1560L${X+d*64},1900H${X-d*300}Z`,'#e6f1f8',{dx:0,dy:0});for(const q of[1310,1700])f(rr(s?X-118:-20,q,138,26,8),'#b9d3e2',{l:5})}
 const dz=Math.sin(u*3)*2;g.save();f(rr(-80,1318,1240,30,8),'#a9dcf0',{dy:-10});li('M60,1326H500M640,1326H760','#fff',6);comida(0,215,1318,1.12,t);comida(2,820,1318,1.16,t);comida(1,372,1318,1.0,t);limon(560,1232+dz*0,1.14,t,dos&&u>2.2);comida(3,690,1318,1.0,t);
 f(rr(-80,1690,1240,30,8),'#a9dcf0',{dy:-10});f(rr(90,1440,420,250,24),'#cfeefa');f(rr(570,1440,420,250,24),'#cfeefa');for(const q of[300,780])li(`M${q-60},1492h120`,K,12);for(const[a,b]of[[200,1640],[290,1650]])f(el(a,b,46,26),'#8fc45a');li('M700,1640q80,-50 160,0',os('#cfeefa',.3),7);g.restore();
 g.restore();if(ab<1){g.fillStyle=`rgba(10,6,24,${.97*(1-ab)})`;g.fillRect(0,0,W,H);if(ab<.5)for(const s of[-1,1]){g.fillStyle='#fff';g.fill(el(555+s*32,1215,15,20));g.fillStyle=K;g.fill(el(555+s*32,1218,7,10))}}}
const ABN=t=>tr(t,[[0,1],[.12,1],[.3,0],[.86,0],[1.04,1],[1.3,1],[1.44,0],[1.66,0],[1.82,1],[2.02,1],[2.16,0],[2.38,0],[2.54,1],[3.1,1]]);
function ESC_nevera(t){g.save();if(t<3.1){cam(mz(540,500,su(0,3,t)),mz(960,1020,su(0,3,t)),1+.12*su(0,3,t));cocina(t,ABN(t),10+5*(su(1.44,1.66,t)+su(2.16,2.38,t))-5*(1-su(.3,.5,t))+5*0,{});}
 else if(t<6.0)dentro(t);
 else{const u=t-6,ab=tr(u,[[0,1],[.25,1],[.42,0],[1.5,0],[1.7,1],[9,1]]);cam(540,960,1.08-.08*su(0,2,u));cocina(t,ab,mz(20,65,su(.42,1.5,u)),u>.5&&u<1.35?{rasca:1,m:[.3+.6*Math.sin(u*5),-.8],b:'seria',c:[.6,.4]}:{})}g.restore();
 if(t>=6.25)pildora(t,6.45,'Mándaselo a quien hace esto')}
// ========== ALARMA ==========
function despertador(x,y,e,hora,son,t,ap=0){const v=son*Math.sin(t*95);en(x+v*5,y,v*.06,[e*(1+.10*ap),e*(1-.20*ap)],()=>{for(const s of[-1,1]){li(`M${s*48},-14L${s*64},6`,K,20);f(`M${s*52-44},-172A46,46 0 0 1 ${s*52+44},-172Z`,'#ffd92e');}li(`M0,-170V-206`,K,12);en(0,-170,v*.35,1,()=>f(el(0,-42,14),'#8f9bb5',{l:6}));f(rr(-122,-172,244,166,46),'#e5483f');f(rr(-98,-146,196,108,20),'#1d2a33',{s:0});tx(hora,0,-90,74,'#7dffb0');g.globalAlpha=.25;li('M-78,-66L-40,-132','#fff',14);g.globalAlpha=1});
 if(son)for(const s of[-1,1])for(let i=0;i<3;i++){const u=(t*2.6+i/3)%1;g.globalAlpha=1-u;li(`M${x+s*(150+u*60)*e},${y-(150+u*40)*e}q${s*26},${50*e} 0,${100*e}`,'#ffd92e',9);g.globalAlpha=1}}
function dormitorio(t,o){const{sube=0,dia=0,hora='7:00',son=0,mano:mh=null,cab={},ap=0,zz=0,gs=0}=o;
 pared(mix('#3f4590','#7fb0dd',dia),1480,'rayas');suelo(mix('#7b4f6e','#c48b62',dia),1480);
 ventana(90,640,280,360,mix('#2a2f73','#a5e0ff',dia),()=>{const r=az(8);if(dia<1){g.globalAlpha=1-dia;for(let i=0;i<16;i++){g.fillStyle='#fff';g.fill(el(90+r()*280,640+r()*260,2+r()*3*(.6+.4*Math.sin(t*3+i))))}g.globalAlpha=1}const Y=mz(960,770,dia);f(el(240,Y,54),'#ffd35a',{l:6});if(dia>.5)for(let i=0;i<10;i++){const a=i*Q/10+t*.3;li(`M${240+Math.cos(a)*74},${Y+Math.sin(a)*74}L${240+Math.cos(a)*96},${Y+Math.sin(a)*96}`,'#ffd35a',9)}f(el(160,1020,150,70),mix('#3b3f7d','#62bd78',dia),{l:6})},'#e86a7c');
 cuadro(760,660,230,170,()=>{g.fillStyle='#ffe2b0';g.fillRect(760,660,230,170);gato(868,832,.70,0,{m:[0,0]})});
 f(rr(120,900,660,560,60),'#9c5d3a',{dy:-14});f(rr(168,950,564,300,40),'#b87349',{l:6});for(const q of[150,752])f(el(q,900,32),'#c98a55');
 f('M205,1030C190,1010 220,985 260,996Q450,970 640,996C690,985 712,1010 700,1034Q716,1120 696,1190C680,1210 650,1200 620,1196H280C240,1204 206,1206 204,1180Q190,1110 205,1030Z','#eef1ff',{dx:-12});
 const y=mz(1462,1300,sube);persona(450,y,{t,ropa:'#4fb3a5',mI:sube>.4?[-150,-60+Math.sin(t*3)*3]:null,mD:!mh&&sube>.4?[150,-60]:null,cI:1,cD:-1,hI:{a:.2},hD:{a:-.2},estampa:r=>{li(`M0,${-196+r}V0`,os('#4fb3a5',.4),5);for(const q of[-150,-100,-50])f(el(14,q+r,8),'#ffd92e',{l:4,s:0})},cab:{gafas:0,despeinado:1,...cab}});
 if(zz)zzz(560,y-470,t);
 const h=sube*26,B=`M96,${1215-h*.2}C200,${1172+h} 330,${1196+h} 450,${1180+h}C580,${1196+h} 700,${1172+h} 806,${1215-h*.2}C838,1330 842,1470 826,1590Q780,1618 735,1590Q690,1566 645,1592Q600,1618 555,1592Q510,1566 465,1592Q420,1618 375,1592Q330,1566 285,1592Q240,1618 195,1592Q140,1566 80,1592C62,1470 66,1330 96,${1215-h*.2}Z`;f(B,'#f2705f',{dx:-16,dy:-8});den(B,()=>{for(let j=0;j<5;j++)for(let i=0;i<7;i++){const X=110+i*120+(j%2)*60,Y=1310+j*76;f('M0,0',K,{l:0});en(X,Y,0,1,()=>{g.fillStyle='#ffd98a';g.fill(P('M0,-17L5,-5L17,0L5,5L0,17L-5,5L-17,0L-5,-5Z'))})}li(`M330,1290Q300,1400 340,1500M590,1280Q620,1390 580,1480`,os('#f2705f',.45),7)});const em=`M96,${1215-h*.2}C200,${1172+h} 330,${1196+h} 450,${1180+h}C580,${1196+h} 700,${1172+h} 806,${1215-h*.2}L816,${1276-h*.2}C700,${1236+h} 580,${1258+h} 450,${1242+h}C330,${1258+h} 200,${1236+h} 86,${1276-h*.2}Z`;f(em,'#fff',{dy:-9});
 gato(250,1330,.92,t,{ojo:gs?1:0,susto:gs,m:gs?[.9,-.3]:[0,.4],v:1+.06*Math.sin(t*2.2)});
 f(rr(830,1236,230,330,16),'#9c5d3a');f(rr(810,1206,270,44,10),'#c98a55',{dy:-12});li('M850,1390H1040',K,6);for(const q of[1330,1470])f(el(945,q,14),'#ffd92e',{l:6});
 despertador(930,1210,.92,hora,son,t,ap);
 if(mh){const a=sube>.4?[534,y-200]:[530,1256+h],c=mh;miembro(a,[(a[0]+c[0])/2,(a[1]+c[1])/2-50],c,54,'#4fb3a5');mano(c[0],c[1],mh[2]??-.9)}
 if(dia<1)tinte('#6a63c9',.34*(1-dia));if(dia<1&&son)luz(930,1110,380,'#ff9a6a',.35);if(dia)luz(230,820,820,'#ffe9a0',.45*dia)}
function ESC_alarma(t){g.save();let o;
 if(t<2.97){const g1=su(.62,.86,t),g2=su(1.25,1.6,t),bj=su(.86,.94,t);o={son:t<.94?1:0,hora:t<1.9?'7:00':'7:05',ap:t>.9?Math.exp(-(t-.9)*9)*Math.cos((t-.9)*30):0,mano:t>.60&&t<1.62?[mz(mz(600,930,g1),600,g2),mz(mz(1230,930,g1)+bj*70,1240,g2),mz(-1.1,-.3,g1)]:null,cab:{p:t<.3?1:t<1.7?mz(.99,.62,su(.3,.45,t)):1,c:[0,t<1.3?-.9:0],b:t<1.3?'triste':'seria',m:[.9,.1],r:t<1?Math.sin(t*40)*.02:.05},zz:t>1.75,gs:t<1};cam(mz(540,560,su(0,2.9,t)),mz(960,1040,su(0,2.9,t)),1+.14*su(0,2.9,t))}
 else if(t<5.38){const u=t-2.97,s=reb(.18,.48,u);o={dia:1,sube:s,hora:'7:05',son:u<1.55?1:0,gs:1,mano:u>1.3&&u<2.2?[mz(930,760,su(1.75,2.15,u)),mz(900,1000,su(1.3,1.55,u)),0]:null,cab:{p:u<.18?1:u<1.5?0:(u>1.9&&u<2.02)?1:.45,pupila:u<1.4?.62:1,c:[u<1.5?1.1:0,0],b:u<1.5?'o':'seria',a:.9,m:u<.9?[0,0]:[.9,.5],r:u<1.5?Math.sin(u*50)*.015:0}};cam(mz(565,580,su(0,2.4,u)),1010,1.15+.04*su(0,2.4,u))}
 else{const u=t-5.38,s=1-su(.45,.85,u);o={dia:1-su(.6,1.9,u),sube:s,hora:'7:05',cab:{p:u<.4?.5:mz(.5,1,su(.4,.6,u)),m:u<.4?[0,.1]:[0,.3],b:u<.5?'o':'seria',a:.9*(1-su(.3,.5,u)),c:[u<.4?.5:0,-.3]},zz:u>1.0,gs:0};cam(540,960,1.08-.08*su(0,2,u))}
 dormitorio(t,o);g.restore();if(t>.9&&t<1.2)0;if(t>1.9&&t<2.85){const k=reb(1.9,2.1,t)*(1-su(2.65,2.8,t));if(k>0)en(474,606,0,k,()=>{f(rr(-250,-48,500,96,48),'#fff',{dx:0,dy:-8});tx('Posponer 5 min',0,2,54,K)})}if(t>=5.5)pildora(t,5.6,'Mándaselo a quien la pospone')}
// ========== MÓVIL ==========
function pila(x,y,e,k,c='#ff4050'){en(x,y,0,e,()=>{f(rr(-130,-66,260,132,30),'#fff',{s:0,l:12});f(rr(134,-26,24,52,8),K,{s:0,l:0});if(k>0){g.fillStyle=c;g.fill(rr(-112,-48,224*k,96,16))}})}
function enchufe(t){f(rr(958,1196,86,108,18),'#fff',{dy:-8});f(el(1001,1250,27),'#e3e0f0',{l:5});f(rr(966,1216,70,68,14),'#f7f7ff',{l:6});const q='M1000,1284C1010,1400 1050,1470 980,1560C930,1620 880,1600 838,1596';li(q,K,20);li(q,'#fff',9);en(834,1596,.06,1,()=>{f(rr(-56,-17,60,34,9),'#fff',{l:6});f(rr(-80,-11,26,22,4),'#a9b0c6',{l:5})});const k=.5+.5*Math.sin(t*6);luz(800,1596,150,'#ffe28a',.25+.35*k)}
function salonM(t,o){const{on=1,alarga=0,m=[0,.8],b='seria',p=.3,c=[0,0],toca=0,bur=0}=o;pared('#5a4b96',1470,'puntos');suelo('#8a5a66',1470);
 ventana(90,640,270,330,'#1f2460',()=>{const r=az(3);for(let i=0;i<18;i++){g.fillStyle='#fff';g.fill(el(90+r()*270,640+r()*330,1.5+r()*3*(.6+.4*Math.sin(t*3+i))))}f(el(290,730,40),'#ffe9a8',{l:5});for(const[a,h]of[[100,120],[165,170],[235,100],[295,150]]){f(rr(a,970-h,62,220,2),'#3a3478',{l:5});for(let j=0;j<4;j++)if((a+j)%3){g.fillStyle='#ffd35a';g.fillRect(a+14,985-h+j*34,12,16);g.fillRect(a+36,985-h+j*34,12,16)}}},'#3fae9c');
 cuadro(770,680,200,150,()=>{g.fillStyle='#ffc9a3';g.fillRect(770,680,200,150);f(el(870,830,90,60),'#e5654f',{l:5});f(el(925,725,20),'#fff',{l:5})});
 planta(70,1530,1.02,t);enchufe(t);sofa(140,1230,770,'#3f9f8d',t);
 const e=alarga;persona(470+e*26,1290,{t,incl:e*.20,pan:'#35406b',ropa:'#ff8a4c',zap:'#fff',calcetin:1,suela:'#ff8a4c',pI:[-96,146],pD:[104,146],mI:[mz(-10,-44,e),mz(-118,-150,e)],hI:{a:.9,obj:null},mD:[mz(64,318,e)+(toca?Math.sin(t*26)*5:0),mz(toca?-136:-96,40,e)+e*Math.sin(t*30)*5],hD:{a:mz(-.9+(toca?2.9:0),-.9,e)},cD:-1,estampa:r=>{li(`M-120,${-118+r}H120M-120,${-88+r}H120`,'#fff',13)},cab:{m,b,p,c,r:e*.12,a:.5+.3*Math.sin(t*20)*e,sudor:e>.5,t}});
 const px=470+e*26-24,py=1290-178+e*-28;if(on)luz(px,py-40,300,'#9fd4ff',.5);en(px,py,-.07-e*.10,1,()=>{movil(t,{w:112,h:196,on});f(rr(-56,-98,112,196,18),'#39335e',{dx:-5,dy:-5});f(rr(-42,-84,42,52,12),'#26213f',{l:5});for(const q of[-70,-46])f(el(-21,q,8),'#8fc4ff',{l:4,s:0})});mano(px+50,py+66,1.15);
 if(bur>0)en(px,0,0,bur,()=>0);brazos(140,1230,770,'#3f9f8d');
 gato(700,1716,.94,t,{m:e>.3?[.6,-.9]:[.9,-.1],ojo:(t%2.7)>2.56?0:1});
 tinte('#5a55b8',.20);luz(1000,1240,260,'#ffe0a0',.18)}
function ESC_movil(t){if(t<2.54){g.save();const k=su(0,2.5,t);cam(mz(540,560,k),mz(960,1040,k),1+.12*k);const e=su(1.0,1.35,t)*(1-su(2.05,2.35,t));salonM(t,{on:1,alarga:e,m:t<.55?[0,.8]:t<2.1?[1,.7]:[0,.8],b:e>.4?'o':t>2.05?'seria':'triste',p:(t>.5&&t<.6)?1:.2,c:e>.4?[.2,.8]:[.5,-.7]});g.restore();const q=t<.9?1:1-su(.95,1.15,t);if(q>0)en(470,620,0,q,()=>{f(rr(-180,-62,360,124,40),'#fff',{dx:0,dy:-8});pila(-78,0,.60,.06+.05*(Math.sin(t*9)>0?1:0));tx('1 %',88,3,72,'#e5283c')})}
 else if(t<5.18){const u=t-2.54,mu=u>=1.72;g.save();const sh=u>1.72&&u<1.95?Math.sin(u*90)*8:0;cam(540+sh,1010,1.02+.10*su(0,2.5,u));pared('#4c3f86',2200,'puntos');luz(540,1000,900,'#8fc4ff',mu?0:.5);
  f('M-60,2100C-30,1560 60,1300 190,1180L300,1500L420,2100Z','#ff8a4c');f('M1140,2100C1110,1560 1020,1300 890,1180L780,1500L660,2100Z','#ff8a4c');
  f(rr(262,640,556,960,78),'#2b2540',{dx:-9,dy:-9,l:10});const p=rr(292,672,496,896,54);g.fillStyle='#0c0a18';g.fill(p);
  den(p,()=>{if(!mu){const q=g.createLinearGradient(0,670,0,1570);q.addColorStop(0,'#3b2a78');q.addColorStop(1,'#c2456e');g.fillStyle=q;g.fillRect(290,670,500,900);tx('23:58',540,800,104,'#fff');const k=u<1.05?.10:mz(.10,0,su(1.05,1.6,u)),la=Math.sin(u*14)>0;en(540,1040,0,1+.05*Math.sin(u*14),()=>{pila(0,0,1.28,k,la?'#ff4050':'#b3202f')});tx(u<1.5?'1 %':'0 %',540,1186,100,'#fff');f(rr(350,1252,380,76,38),'#fff',{l:0,s:0});tx('Conecta el cargador',540,1291,32,'#3b2a78',{p:800})}
   else{const v=u-1.72;if(v<.14){g.fillStyle='#fff';g.fill(el(540,1110,260*(1-v/.14)+6,6*(1-v/.14)+3))}g.save();g.globalAlpha=.62*su(.12,.4,v);cabeza(540,1120,{e:1.55,t,m:[0,.1],b:'seria',p:(v>.55&&v<.68)?1:.12,c:[.2,-.9]});g.restore();g.fillStyle='rgba(12,10,40,.45)';g.fillRect(280,660,520,920)}
   g.fillStyle='rgba(255,255,255,.09)';g.fill(P('M292,1230L600,672H760L292,1500Z'))});li(p,K,7);f(rr(460,690,160,34,17),'#0c0a18',{l:0,s:0});
  for(const s of[-1,1]){for(let i=0;i<4;i++)f(rr(s<0?196:784,1120+i*82,100,72,36),PIEL,{dx:-5,dy:-6});}
  f('M150,1500C160,1380 230,1330 330,1346C396,1360 392,1420 336,1426C300,1430 290,1470 280,1560Z',PIEL);f('M930,1500C920,1380 850,1330 750,1346C684,1360 688,1420 744,1426C780,1430 790,1470 800,1560Z',PIEL);g.restore()}
 else{const u=t-5.18;g.save();cam(540,960,1.08-.08*su(0,2,u));salonM(t-FIN,{on:0,toca:u>.15&&u<1.0,m:u<1.05?[0,.8]:u<1.55?[1,.7]:[0,.8],b:u<1.05?'o':'triste',p:(u>1.0&&u<1.1)||(u>1.5&&u<1.6)?1:.2,c:[.5,-.7]});g.restore();pildora(t,5.4,'Mándaselo a quien va al 1 %')}}
