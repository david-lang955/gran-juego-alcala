// Monumentos y personajes, compartidos con uvas-sevilla
const L='#1c1033', A=[], h=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16));
const mez=(a,b,t)=>{a=h(a);b=h(b);return'#'+a.map((v,i)=>Math.round(v+(b[i]-v)*t).toString(16).padStart(2,'0')).join('')};
let F=false;                                   // F = fiesta
const g=c=>F?c:mez(mez(c,'#6b6f86',.25),'#18204e',.42);   // gente y objetos
const m=c=>F?c:mez(c,'#141d4c',.70);                       // monumentos
const lz=(on,off)=>F?on:off;
const R=(x,y,w,hh,c,r=0,s=6)=>`<rect x="${x}" y="${y}" width="${w}" height="${hh}" rx="${r}" fill="${c}" ${s?`stroke="${LN()}" stroke-width="${s}"`:''}/>`;
const LN=()=>F?'#3b1548':'#0b1033';
const C=(x,y,r,c,s=6,k=L)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" ${s?`stroke="${k}" stroke-width="${s}"`:''}/>`;
const E=(x,y,a,b,c,s=6,t='')=>`<ellipse cx="${x}" cy="${y}" rx="${a}" ry="${b}" fill="${c}" ${s?`stroke="${L}" stroke-width="${s}"`:''} ${t}/>`;
const D=(d,c='none',s=6,k=L)=>`<path d="${d}" fill="${c}" ${s?`stroke="${k}" stroke-width="${s}" stroke-linejoin="round" stroke-linecap="round"`:''}/>`;
const arco=(x,y,w,hh,c,s=4)=>D(`M${x} ${y+hh}V${y+w/2}A${w/2} ${w/2} 0 0 1 ${x+w} ${y+w/2}V${y+hh}Z`,c,s,LN());
function azar(s){return()=>{s=(s*16807)%2147483647;return s/2147483647}}

function giralda(){const x=930,w=146,c=m('#e9a45a'),c2=m('#c97a3e'),cl=m('#ffd79a'),v=lz('#fff2a8','#8f8a5c'),os=m('#6b3350');let o='';
 o+=R(x-w/2,905,w,560,c)+`<rect x="${x+w/2-34}" y="908" width="31" height="550" fill="${c2}" opacity=".55"/>`;
 for(const sx of[-1,1])for(let j=0;j<4;j++){const px=x+sx*46-18,py=925+j*118;o+=R(px,py,36,96,c2,16,4);           // paños de sebka
   for(let k=0;k<5;k++)o+=D(`M${px+4} ${py+16+k*16}l14 -11 14 11 M${px+4} ${py+16+k*16}l14 11 14 -11`,'none',2.5,cl)}
 for(let j=0;j<4;j++){const py=940+j*118;o+=arco(x-17,py,34,58,cl)+arco(x-12,py+8,11,48,v,3)+arco(x+1,py+8,11,48,v,3)+R(x-20,py+58,40,9,c2,2,3)}
 o+=R(x-w/2-10,888,w+20,20,cl,3)+R(x-w/2+2,800,w-4,90,c);                                                          // cuerpo de campanas
 for(let i=0;i<5;i++){const ax=x-62+i*25.5;o+=arco(ax,820-(i==2?8:0),21,64+(i==2?8:0),os,3)+D(`M${ax+4} ${866}q6.5 -30 13 0z`,v,2,LN())}
 o+=R(x-w/2-8,786,w+16,17,cl,3);for(const j of[-68,-40,40,68])o+=D(`M${x+j} 786v-22`,'none',5,c2)+C(x+j,760,7,cl,3,LN());
 o+=R(x-42,722,84,66,c)+arco(x-28,736,16,46,os,3)+arco(x-8,732,16,50,v,3)+arco(x+12,736,16,46,os,3)+R(x-48,712,96,12,cl,2,4);
 o+=R(x-28,674,56,40,c)+arco(x-8,682,16,32,os,3)+R(x-33,666,66,10,cl,2,4)+D(`M${x-24} 666a24 26 0 0 1 48 0z`,c2,5,LN())+C(x,634,8,cl,4,LN());
 o+=D(`M${x} 626l-9 -8 5 -24 4 -6 5 6 5 24z`,m('#7fb79a'),4,LN())+C(x,583,6,m('#7fb79a'),3,LN())+D(`M${x+6} 604h20v-26 M${x+26} 580l16 6 -16 9`,'none',4,LN());return o}
function torreOro(){const x=138,c=m('#f0bd62'),c2=m('#cf8f45'),cl=m('#ffe0a0'),v=lz('#fff2a8','#8f8a5c');let o='';
 const alm=(x0,x1,y,n,k)=>{let r='';const p=(x1-x0)/n;for(let i=0;i<n;i++)r+=D(`M${x0+i*p+2} ${y}v-${k}l${(p-4)/2} -${k*.6} ${(p-4)/2} ${k*.6}v${k}z`,cl,4,LN());return r};
 o+=alm(x-104,x+104,1032,8,15)+R(x-104,1030,208,430,c)+`<path d="M${x+20} 1033h48v420h-48z" fill="${c2}" opacity=".35"/><path d="M${x+68} 1033h33v420h-33z" fill="${c2}" opacity=".8"/>`;
 o+=D(`M${x-62} 1033v420M${x+20} 1033v420M${x+68} 1033v420M${x-101} 1078h202`,'none',4,c2);
 for(const j of[-83,-21,44])o+=arco(x+j-8,1102,18,44,v)+arco(x+j-8,1200,18,44,v);
 o+=alm(x-50,x+50,922,5,11)+R(x-50,920,100,96,c)+`<path d="M${x+18} 923h29v90h-29z" fill="${c2}" opacity=".7"/>`+arco(x-32,942,20,46,v)+arco(x-6,942,20,46,v)+arco(x+21,942,16,46,m('#6b3350'));
 o+=R(x-25,868,50,40,c)+arco(x-8,876,16,30,v,3)+D(`M${x-28} 868a28 30 0 0 1 56 0z`,lz('#ffcf3a','#a58f45'),5,LN())+D(`M${x} 838v-26`,'none',5,LN())+C(x,810,6,cl,3,LN());return o}
function plaza(){const c=m('#e58a55'),c2=m('#b85c40'),cl=m('#ffd9a8'),v=lz('#fff2a8','#8f8a5c'),az=m('#3f8fd0');let o='';
 o+=R(270,1012,560,300,c)+R(262,1000,576,16,cl,3);for(let i=0;i<20;i++)o+=R(276+i*28,984,10,16,cl,3,3);for(let i=0;i<16;i++)o+=arco(284+i*34,1026,24,60,v,3);
 for(const x of[300,786]){o+=R(x-29,872,58,440,c)+`<path d="M${x+8} 875h18v400h-18z" fill="${c2}" opacity=".6"/>`+R(x-34,862,68,13,cl,2,4)+arco(x-17,884,14,46,v,3)+arco(x+3,884,14,46,v,3)+R(x-29,942,58,15,az,0,4);
  o+=R(x-20,812,40,50,c)+arco(x-8,822,16,34,v,3)+R(x-25,803,50,10,cl,2,4)+D(`M${x-17} 803q0 -20 17 -42q17 22 17 42z`,az,5,LN())+D(`M${x} 761v-20`,'none',4,LN())+C(x,739,5,cl,3,LN())}return o}
function puente(){const c=m('#4f9d8c'),cl=m('#a8dccb');let o=R(-10,1218,1100,20,c)+R(-10,1206,1100,12,cl,0,4);
 for(let i=0;i<3;i++){const x=250+i*320;o+=D(`M${x-150} 1420Q${x} 1180 ${x+150} 1420`,'none',22,LN())+D(`M${x-150} 1420Q${x} 1180 ${x+150} 1420`,'none',12,c);
  for(const[a,y,r]of[[-88,1272,30],[88,1272,30],[-138,1282,40],[138,1282,40]])o+=C(x+a,y,r,'none',14,LN())+C(x+a,y,r,'none',7,cl)}
 for(let i=0;i<8;i++){const x=70+i*135;o+=D(`M${x} 1206v-34`,'none',5,LN())+C(x,1166,9,lz('#fff2a8','#b8ad6a'),4,LN())}return o}

function ojos(x,y,d,s,tipo){let o='';for(const k of[-1,1]){const X=x+k*d;
 if(F)o+=tipo=='estrella'?'':D(`M${X-s} ${y+s*.35}q${s} -${s*1.35} ${s*2} 0`,'none',8);
 else o+=E(X,y,s,s*.86,'#e9e3f2',5)+C(X+s*.18,y+s*.22,s*.42,L,0)+D(`M${X-s-2} ${y-s*.05}a${s} ${s*.9} 0 0 1 ${2*s+4} 0z`,'PIEL',5)}return o}
function cara(x,y,r,piel,o){const p=g(piel);return C(x,y,r,p,8)+o.replaceAll('PIEL',mez(p,'#2a1b4a',.18))}
const cachetes=(x,y,d,r)=>F?E(x-d,y,r,r*.65,'#ff8f8a',0,'opacity=".75"')+E(x+d,y,r,r*.65,'#ff8f8a',0,'opacity=".75"'):'';
const risa=(x,y,w)=>D(`M${x-w} ${y}q${w} ${-w*.18} ${2*w} 0q-${w*.1} ${w*1.15} -${w} ${w*1.15}t-${w} -${w*1.15}z`,'#7a1733',7)+D(`M${x-w*.86} ${y+3}q${w*.86} ${-w*.14} ${w*1.72} 0l-${w*.12} ${w*.26}h-${w*1.48}z`,'#fff',0)+E(x,y+w*.86,w*.42,w*.2,'#ff6b7d',0);
const cuerpo=(x,y,w,c)=>D(`M${x-w} 1960V${y+90}Q${x-w} ${y} ${x-w*.35} ${y}H${x+w*.35}Q${x+w} ${y} ${x+w} ${y+90}V1960Z`,g(c),8);
const uva=(x,y,r,c,k='#eaffb0')=>C(x,y,r,c,5)+E(x-r*.3,y-r*.35,r*.28,r*.18,k,0);

function gente(){let o='';
 // abuelo con gorra
 {const x=62,y=1500;o+=cuerpo(x,1610,135,'#1fa07c');if(F)o+=D('M150 1700Q236 1520 160 1345','none',58)+D('M150 1700Q236 1520 160 1345','none',44,'#1fa07c')+'<g transform="translate(-22 -106)">'+D('M150 1322h58l-12 82h-34z','#fff6d8',6)+D('M156 1348h46l-9 53h-28z','#ffc93a',0)+D('M179 1404v36','none',8)+C(172,1310,5,'#fff',0)+C(190,1298,6,'#fff',0)+C(178,1446,30,'#f3bf98',7)+D('M166 1440q12 -8 24 0','none',5)+'</g>';
  o+=cara(x,y,122,'#f3bf98',D(`M${x-122} ${y-4}q-10 40 14 70`,'none',26,g('#d9d9e4'))+D(`M${x+118} ${y-4}q8 34 -10 62`,'none',22,g('#d9d9e4'))+ojos(x+14,y+2,44,23)+(F?risa(x+14,y+58,40):D(`M${x-12} ${y+76}q26 -18 52 0`,'none',7))+D(`M${x-18} ${y+46}q32 -26 64 0q-32 14 -64 0z`,g('#d9d9e4'),5)+E(x+14,y+32,17,13,g('#eba583'),5));
  o+=D(`M${x-128} ${y-40}Q${x-120} ${y-150} ${x+10} ${y-146}Q${x+120} ${y-140} ${x+132} ${y-46}Q${x+10} ${y-84} ${x-128} ${y-40}Z`,g('#7d5a44'),8)+D(`M${x+14} ${y-72}Q${x+110} ${y-74} ${x+162} ${y-34}Q${x+90} ${y-30} ${x+20} ${y-46}Z`,g('#5e4030'),7)}
 // amigo de rizos
 {const x=1024,y=1490;o+=cuerpo(x,1605,140,'#ff7a3c');if(F)o+=D('M940 1700Q850 1520 900 1345','none',56)+D('M940 1700Q850 1520 900 1345','none',42,'#ff7a3c')+C(903,1334,34,'#a8683f',7)+D('M888 1318v20M903 1314v22M918 1318v20','none',5);
  for(const[a,b,r]of[[-104,-60,42],[-66,-108,46],[-8,-130,50],[54,-112,46],[100,-64,44],[-120,-8,34],[120,-10,34]])o+=C(x+a,y+b,r,g('#33202b'),7);
  o+=cara(x,y,116,'#a8683f',ojos(x-14,y-4,42,23)+cachetes(x-14,y+36,72,20)+(F?risa(x-14,y+44,42):D(`M${x-40} ${y+62}h50`,'none',7))+(F?'':D(`M${x-84} ${y-40}l44 8M${x+50} ${y-40}l-42 8`,'none',9)));
  for(const[a,b,r]of[[-62,-84,26],[-20,-98,28],[26,-96,28],[66,-78,26]])o+=C(x+a,y+b,r,g('#33202b'),0)}
 // flamenca con clavel y peineta
 {const x=286,y=1545;const pel=g('#2b1a26');o+=C(x+4,y-140,50,pel,8)+D(`M${x-58} ${y-128}Q${x-66} ${y-222} ${x+4} ${y-232}Q${x+74} ${y-222} ${x+66} ${y-128}Z`,g('#ffcf5a'),7);for(const a of[-36,-12,14,40])o+=C(x+a,y-186+Math.abs(a-2)*.3,8,g('#c9821f'),0);
  o+=cuerpo(x,1655,142,'#e2263f');const r=azar(9);for(let i=0;i<5;i++)for(let j=0;j<3;j++)o+=C(x-104+i*52+(j%2?24:0),1720+j*62,11,g('#ffffff'),0);
  o+=D(`M${x-104} 1684q26 34 52 0q26 34 52 0q26 34 52 0q26 34 52 0`,'none',30)+D(`M${x-104} 1684q26 34 52 0q26 34 52 0q26 34 52 0q26 34 52 0`,'none',18,g('#ffffff'));
  o+=D(`M${x-126} ${y+20}Q${x-150} ${y-140} ${x} ${y-142}Q${x+150} ${y-140} ${x+126} ${y+20}Z`,pel,8)+cara(x,y,120,'#f6c6a0',ojos(x,y,48,26)+cachetes(x,y+42,80,22)+(F?risa(x,y+44,48):D(`M${x-24} ${y+66}q26 6 46 -8`,'none',7)));
  o+=D(`M${x-122} ${y-10}Q${x-126} ${y-128} ${x+6} ${y-130}Q${x-20} ${y-66} ${x-122} ${y-10}ZM${x+122} ${y-10}Q${x+126} ${y-128} ${x+2} ${y-130}Q${x+30} ${y-66} ${x+122} ${y-10}Z`,pel,7);
  for(let i=0;i<6;i++){const a=i*Math.PI/3;o+=C(x-96+22*Math.cos(a),y-92+22*Math.sin(a),20,g('#ff3355'),5)}o+=C(x-96,y-92,16,g('#c4143a'),4);
  for(const k of[-1,1])o+=C(x+k*118,y+50,16,'none',7,g('#ffcf5a'))}
 // abuela
 {const x=800,y=1545;const pel=g('#cfc9e6');o+=C(x,y-150,48,pel,8)+cuerpo(x,1655,140,'#8a4cc4')+D(`M${x-60} 1662l60 70 60 -70`,'none',10,g('#ffd76a'));
  o+=D(`M${x-126} ${y+30}Q${x-150} ${y-136} ${x} ${y-138}Q${x+150} ${y-136} ${x+126} ${y+30}Z`,pel,8);
  let q=ojos(x,y,48,24,'estrella')+cachetes(x,y+48,82,18);
  if(F){for(const k of[-1,1]){let s='';for(let i=0;i<10;i++){const a=-Math.PI/2+i*Math.PI/5,rr=i%2?21:46;s+=(i?'L':'M')+(x+k*50+rr*Math.cos(a))+' '+(y+rr*Math.sin(a))}q+=D(s+'Z','#ff4f8b',7)+D(`M${x+k*50-12} ${y+8}l18 -20`,'none',6,'#fff')}
   q+=C(x+4,y+66,15,'#7a1733',6)+D(`M${x+14} ${y+58}l128 24 -5 28 -126 -28z`,'#ffcf3a',6)+D(`M${x+48} ${y+66}l-4 24M${x+82} ${y+72}l-4 25M${x+114} ${y+78}l-4 25`,'none',9,'#ff4f8b')+C(x+146,y+96,20,'#5ad1e6',6)}
  else q+=C(x-48,y,38,'none',8)+C(x+48,y,38,'none',8)+D(`M${x-11} ${y}h22`,'none',7)+D(`M${x-26} ${y+72}q26 -18 52 0`,'none',7);
  o+=cara(x,y,118,'#f1c3a6',q)+D(`M${x-116} ${y-22}Q${x-104} ${y-126} ${x} ${y-126}Q${x+104} ${y-126} ${x+116} ${y-22}Q${x+50} ${y-78} ${x} ${y-78}T${x-116} ${y-22}Z`,pel,7)}
 // protagonista
 {const x=540,y=1530,r=164;o+=cuerpo(x,1670,172,'#2f58b8');
  o+=D(`M${x-66} ${y-138}L${x-24} ${y-322}Q${x-14} ${y-330} ${x-6} ${y-320}L${x+92} ${y-160}Z`,g('#e8413f'),8)+D(`M${x-50} ${y-204}L${x+56} ${y-214}L${x+80} ${y-178}L${x-60} ${y-160}Z`,g('#ffd23f'),6)+C(x-16,y-326,24,g('#ffffff'),7);
  o+=C(x-r+2,y+18,30,g('#f2bd93'),7)+C(x+r-2,y+18,30,g('#f2bd93'),7);
  let q='';if(F)q+=E(x-104,y+62,72,62,'#f7cda6',0)+E(x+104,y+62,72,62,'#f7cda6',0)+D(`M${x-158} ${y+34}q-34 66 40 98M${x+158} ${y+34}q34 66 -40 98`,'none',7);
  q+=ojos(x,y,66,34)+cachetes(x,y+52,112,26)+D(F?`M${x-104} ${y-60}q38 -30 74 -6M${x+104} ${y-60}q-38 -30 -74 -6`:`M${x-106} ${y-50}h74M${x+106} ${y-50}h-74`,'none',11);
  if(F){q+=E(x,y+92,68,48,'#7a1733',8);for(const[a,b]of[[-32,78],[4,70],[36,82],[-18,106],[20,108]])q+=uva(x+a,y+b,23,'#a9d438')}else q+=D(`M${x-34} ${y+88}h68`,'none',9)+D(`M${x-6} ${y+30}q12 12 -4 20`,'none',6);
  o+=cara(x,y,r,'#f2bd93',q)+D(`M${x-166} ${y-6}Q${x-172} ${y-170} ${x+10} ${y-172}Q${x+172} ${y-166} ${x+166} ${y-6}Q${x+140} ${y-84} ${x+74} ${y-98}Q${x+30} ${y-66} ${x-20} ${y-104}Q${x-120} ${y-88} ${x-166} ${y-6}Z`,g('#5a3527'),8);
  o+=D(`M${x-160} 1770Q${x-190} 1850 ${x-84} 1838`,'none',62)+D(`M${x-160} 1770Q${x-190} 1850 ${x-84} 1838`,'none',48,g('#2f58b8'))+D(`M${x+160} 1770Q${x+190} 1850 ${x+84} 1838`,'none',62)+D(`M${x+160} 1770Q${x+190} 1850 ${x+84} 1838`,'none',48,g('#2f58b8'));
  for(const[a,b]of[[-58,1772],[-20,1762],[20,1762],[58,1772],[-38,1744],[0,1734],[38,1744]])o+=uva(x+a,b,25,g('#a9d438'),g('#eaffb0'));
  o+=D(`M${x-104} 1782H${x+104}Q${x+92} 1878 ${x} 1880T${x-104} 1782Z`,g('#ffffff'),8)+D(`M${x-92} 1816Q${x} 1834 ${x+92} 1816`,'none',9,g('#3f8fd0'));
  for(const k of[-1,1])o+=C(x+k*94,1838,33,g('#f2bd93'),7)+D(`M${x+k*84} 1826q${-k*16} 4 ${-k*18} 14M${x+k*86} 1846q${-k*14} 2 ${-k*16} 10`,'none',5)}
 return o}
function bombillas(n){let o=D('M-10 1862Q270 1920 540 1890T1090 1862','none',6);const cs=['#ffcf3a','#ff5a7a','#5ad1e6','#8be05a','#ff9a3c'];
 for(let i=0;i<17;i++){const t=i/16,x=t*1080,y=t<.5?1862+48*Math.sin(t*2*Math.PI*.62):1888-24*(t-.5)*2;o+=(F?C(x,y+26,26,cs[i%5],0).replace('/>',' opacity=".35"/>'):'')+E(x,y+24,11,15,F||(i+Math.floor(n/13))%4==0?mez(cs[i%5],'#18204e',F?0:.35):g('#5a6080'),4)}return o}
function racimo(){const c=F?'#ffc928':'#7f9b78',b=F?'#fff3b0':'#cfe0c6',ho=F?'#3fae52':'#3f6350';let o=D('M0 -112V-60','none',14)+D('M0 -112V-60','none',7,F?'#7a4a22':'#6a4a55');
 for(const[y,xs]of[[88,[-27,27]],[40,[-54,0,54]],[-8,[-81,-27,27,81]],[-54,[-54,0,54]]])for(const x of xs)o+=C(x,y,34,c,7)+E(x-10,y-13,10,6,b,0,`transform="rotate(-30 ${x-10} ${y-13})"`);
 return o+D('M-4 -72Q-54 -128 -106 -84Q-62 -44 -4 -72Z',ho,7)+D('M4 -72Q54 -128 106 -84Q62 -44 4 -72Z',ho,7)}
function fuego(x,y,r,c){let o='';for(let i=0;i<18;i++){const a=i*Math.PI/9,q=i%2?.8:1;o+=D(`M${x+r*.36*Math.cos(a)} ${y+r*.36*Math.sin(a)}L${x+r*q*Math.cos(a)} ${y+r*q*Math.sin(a)}`,'none',8,c)+C(x+r*(q+.13)*Math.cos(a),y+r*(q+.13)*Math.sin(a),5,c,0)}return o}
const txt=(s,y,t,w,c,sw,peso=900)=>`<text x="540" y="${y}" text-anchor="middle" font-size="${t}" font-weight="${peso}" fill="${c}" stroke="#0a0a14" stroke-width="${sw}" stroke-linejoin="round" paint-order="stroke" ${w?`textLength="${w}" lengthAdjust="spacingAndGlyphs"`:''}>${s}</text>`;
