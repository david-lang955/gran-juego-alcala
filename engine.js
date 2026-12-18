// Motor del juego: reglas del juego clásico de comercio de propiedades, sin DOM.
// El estado es JSON puro para poder guardarlo y compartirlo entre ordenadores.
(function(root){
const G={br:['#8a5a2e','marrón'],lb:['#9fd4ef','celeste'],pk:['#cf3a8c','rosa'],or:['#ee8a1c','naranja'],rd:['#d3262f','rojo'],ye:['#f2cf2b','amarillo'],gr:['#1e9850','verde'],db:['#1c4aa0','azul']};
const R={100:[6,30,90,270,400,550],120:[8,40,100,300,450,600],140:[10,50,150,450,625,750],160:[12,60,180,500,700,900],180:[14,70,200,550,750,950],200:[16,80,220,600,800,1000],220:[18,90,250,700,875,1050],240:[20,100,300,750,925,1100],260:[22,110,330,800,975,1150],280:[24,120,360,850,1025,1200],300:[26,130,390,900,1100,1275],320:[28,150,450,1000,1200,1400],350:[35,175,500,1100,1300,1500],400:[50,200,600,1400,1700,2000]};
const HC={br:50,lb:50,pk:100,or:100,rd:150,ye:150,gr:200,db:200};
const P_=(n,g,p,d,r)=>({k:'p',n,g,p,d,r:r||R[p]});
const T=[
{k:'go',n:'Salida',d:'Cada vez que pases por aquí, cobra 200 €.'},
P_('El Perejil','br',60,'Barrio alcalareño junto al casco antiguo.',[2,10,30,90,160,250]),
{k:'cc',n:'Caja de Comunidad'},
P_('Duquesa de Talavera','br',60,'Calle del centro histórico, en la ruta de las iglesias.',[4,20,60,180,320,450]),
{k:'tax',n:'Impuesto municipal',v:200,ic:'coin',d:'Paga 200 € al Ayuntamiento.'},
{k:'rr',n:'Vía Verde de los Alcores',p:200,ic:'bike',d:'El antiguo trazado del tren, hoy camino verde hacia Los Alcores.'},
P_('Ermita de San Roque','lb',100,'Pequeña ermita en el centro de Alcalá.'),
{k:'ch',n:'Suerte'},
P_('Calle San Francisco','lb',100,'Calle comercial del centro, junto al convento de San Francisco.'),
P_('Plaza Cervantes','lb',120,'Plaza del centro, con sus veladores y cafés.'),
{k:'jail',n:'Cárcel',d:'Si solo pasas por aquí, estás de visita y no pasa nada.'},
P_('Parque Blas Infante','pk',140,'Parque urbano a orillas del Guadaíra.'),
{k:'ut',n:'Molinos del Guadaíra',p:150,ic:'mill',d:'Los molinos harineros que movía el río. Hacen de compañía de energía.'},
P_('Parque Centro','pk',140,'Gran parque junto al río en el centro de la ciudad.'),
P_('Puente del Dragón','pk',160,'El famoso puente con forma de dragón sobre el río.'),
{k:'rr',n:'Autobús a Sevilla',p:200,ic:'bus',d:'La línea que lleva a los alcalareños a la capital.'},
P_('Iglesia de San Sebastián','or',180,'Templo del centro histórico.'),
{k:'cc',n:'Caja de Comunidad'},
P_('Convento de Santa Clara','or',180,'Convento de clausura en el casco antiguo.'),
P_('Iglesia de Santiago','or',200,'La gran parroquia de Alcalá, con su torre en lo alto.'),
{k:'park',n:'Parking gratis',d:'Aparca un rato. Aquí no pasa nada.'},
P_('Mesa de Gandul','rd',220,'Yacimiento arqueológico en la pedanía de Gandul.'),
{k:'ch',n:'Suerte'},
P_('Castillo de Marchenilla','rd',220,'Castillo y cortijo en el término de Alcalá.'),
P_('Fuente de Santa Lucía','rd',240,'Antigua fuente vinculada a las aguas que iban a Sevilla.'),
{k:'rr',n:'Tranvía de Alcalá',p:200,ic:'tram',d:'El tranvía metropolitano que une Alcalá con Sevilla.'},
P_('Teatro Gutiérrez de Alba','ye',260,'El teatro municipal de Alcalá.'),
P_('Calle La Mina','ye',260,'Calle Nuestra Señora del Águila, la arteria comercial del centro.'),
{k:'ut',n:'Agua de la Mina',p:150,ic:'drop',d:'La mina de agua y los caños que abastecían Sevilla. Hacen de compañía de aguas.'},
P_('Plaza del Duque','ye',280,'El corazón de Alcalá, junto al Ayuntamiento.'),
{k:'gojail',n:'Ve a la cárcel',d:'Ve directamente a la cárcel, sin pasar por la Salida ni cobrar 200 €.'},
P_('Harinera del Guadaíra','gr',300,'La antigua fábrica de harinas, hoy centro cultural junto al río.'),
P_('Puente de Carlos III','gr',300,'El puente histórico sobre el Guadaíra.'),
{k:'cc',n:'Caja de Comunidad'},
P_('Pinar de Oromana','gr',320,'El gran pinar y parque natural sobre la ribera del río.'),
{k:'rr',n:'Autovía A-92',p:200,ic:'road',d:'La salida rápida hacia Sevilla y el resto de Andalucía.'},
{k:'ch',n:'Suerte'},
P_('Santa María del Águila','db',350,'La iglesia de la patrona, en lo alto junto al castillo.'),
{k:'tax',n:'Caseta en la Feria',v:100,ic:'lamp',d:'Te toca pagar la caseta: 100 €.'},
P_('Castillo de Alcalá','db',400,'La fortaleza almohade que corona la ciudad. La casilla más cara del tablero.')
];
// Tarjetas: texto y efecto. El efecto es el mismo que en el juego clásico.
const S=[
['Avanza hasta la Salida. Cobra 200 €.',['go']],
['Te esperan en la Fuente de Santa Lucía: avanza hasta allí. Si pasas por la Salida, cobra 200 €.',['to',24]],
['Paseo por el Parque Blas Infante: avanza hasta allí. Si pasas por la Salida, cobra 200 €.',['to',11]],
['Avanza hasta la compañía más cercana. Si tiene dueño, tira los dados y paga 10 veces lo que salga.',['ut']],
['Avanza hasta el transporte más cercano. Si tiene dueño, paga el doble del alquiler.',['rr']],
['Avanza hasta el transporte más cercano. Si tiene dueño, paga el doble del alquiler.',['rr']],
['Tu puesto de molletes da beneficios: cobra 50 €.',['get',50]],
['Sales de la cárcel gratis. Guarda esta tarjeta hasta que la uses.',['jc']],
['Se te olvidaron las llaves: retrocede tres casillas.',['back',3]],
['Ve directamente a la cárcel, sin pasar por la Salida ni cobrar 200 €.',['jail']],
['Arreglas tus fachadas para la Feria: paga 25 € por casa y 100 € por hotel.',['rep',25,100]],
['Multa por aparcar en doble fila en la Plaza del Duque: paga 15 €.',['pay',15]],
['Sal en bici por la Vía Verde de los Alcores. Si pasas por la Salida, cobra 200 €.',['to',5]],
['Subes a ver las vistas: avanza hasta el Castillo de Alcalá.',['to',39]],
['Te nombran pregonero de la Feria: paga 50 € a cada jugador.',['payall',50]],
['Terminas la obra de tu casa y te devuelven la fianza: cobra 150 €.',['get',150]]
];
const C=[
['Avanza hasta la Salida. Cobra 200 €.',['go']],
['Error del banco a tu favor: cobra 200 €.',['get',200]],
['Visita al médico: paga 50 €.',['pay',50]],
['Vendes pan de Alcalá en Sevilla: cobra 50 €.',['get',50]],
['Sales de la cárcel gratis. Guarda esta tarjeta hasta que la uses.',['jc']],
['Ve directamente a la cárcel, sin pasar por la Salida ni cobrar 200 €.',['jail']],
['Tu hucha de Navidad da fruto: cobra 100 €.',['get',100]],
['Hacienda te devuelve dinero: cobra 20 €.',['get',20]],
['Es tu cumpleaños: cada jugador te da 10 €.',['fromall',10]],
['Vence tu seguro de vida: cobra 100 €.',['get',100]],
['Factura del hospital: paga 100 €.',['pay',100]],
['Matrícula del colegio: paga 50 €.',['pay',50]],
['Ayudas a montar la caseta de la Feria: cobra 25 €.',['get',25]],
['Obras en tu calle: paga 40 € por casa y 115 € por hotel.',['rep',40,115]],
['Segundo premio en el concurso de pan de la Feria: cobra 10 €.',['get',10]],
['Heredas 100 € de una tía de San Miguel.',['get',100]]
];
const DECK={ch:S,cc:C};
const DN={ch:'Suerte',cc:'Caja de Comunidad'};
const JC={ch:7,cc:4};
const TOK=[{n:'Torre',c:'#d3262f'},{n:'Molino',c:'#1c4aa0'},{n:'Pino',c:'#1e9850'},{n:'Mollete',c:'#b8600f'},{n:'Farolillo',c:'#7b3fa0'},{n:'Bici',c:'#14262b'}];
const RR=[5,15,25,35],UT=[12,28];

const eur=v=>v.toLocaleString('es-ES')+' €';
const r6=()=>1+Math.floor(Math.random()*6);
const shuf=n=>{const a=[...Array(n).keys()];for(let i=n-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
const grp=g=>T.map((t,i)=>t.g===g?i:-1).filter(i=>i>=0);
const nm=(s,p)=>s.P[p].name;
const L=(s,m)=>{s.log.push(m);if(s.log.length>80)s.log.shift()};
const ownAll=(s,p,g)=>grp(g).every(i=>s.own[i]&&s.own[i].o===p);
const unCost=i=>Math.ceil(T[i].p/2*1.1);
const fee=i=>Math.ceil(T[i].p/2*0.1);

const newGame=pl=>({v:1,phase:'play',
 P:pl.map(x=>({name:x.name,tok:x.tok,pos:0,cash:1500,j:false,jt:0,jc:[],out:false,owe:null})),
 own:{},turn:0,dice:[0,0],doubles:0,rolled:false,pend:null,
 deck:{ch:shuf(16),cc:shuf(16)},bank:{h:32,H:12},card:null,win:-1,seq:0,
 log:['Empieza la partida. Cada jugador tiene 1.500 €. Turno de '+pl[0].name+'.']});

const rentOf=(s,i,mod)=>{mod=mod||{};const t=T[i],o=s.own[i];
 if(t.k==='p')return o.h?t.r[o.h]:t.r[0]*(ownAll(s,o.o,t.g)?2:1);
 if(t.k==='rr'){const n=RR.filter(j=>s.own[j]&&s.own[j].o===o.o).length;return 25*2**(n-1)*(mod.rr2?2:1)}
 const n=UT.filter(j=>s.own[j]&&s.own[j].o===o.o).length;
 let sum=s.dice[0]+s.dice[1];
 if(mod.ut10){const d=[r6(),r6()];s.dice=d;sum=d[0]+d[1];L(s,'Tira los dados para la compañía: '+sum+'.')}
 return sum*(mod.ut10||n===2?10:4)};

const pay=(s,f,to,a)=>{s.P[f].cash-=a;if(to!=null&&to>=0)s.P[to].cash+=a;if(s.P[f].cash<0)s.P[f].owe=(to==null?-1:to)};

const goJail=(s,p)=>{const P=s.P[p];P.pos=10;P.j=true;P.jt=0;s.doubles=0;s.rolled=true;L(s,P.name+' va a la cárcel.')};

const land=(s,p,mod)=>{const P=s.P[p],i=P.pos,t=T[i];
 if(t.p){const o=s.own[i];
  if(!o){s.pend={t:'buy',i};return}
  if(o.o===p)return;
  if(o.m){L(s,t.n+' está hipotecada: no se paga alquiler.');return}
  const a=rentOf(s,i,mod);pay(s,p,o.o,a);L(s,P.name+' paga '+eur(a)+' de alquiler a '+nm(s,o.o)+' por '+t.n+'.');return}
 if(t.k==='tax'){pay(s,p,-1,t.v);L(s,P.name+' paga '+eur(t.v)+': '+t.n+'.');return}
 if(t.k==='gojail'){goJail(s,p);return}
 if(t.k==='ch'||t.k==='cc')draw(s,p,t.k)};

const moveTo=(s,p,i,mod)=>{const P=s.P[p];if(i<P.pos){P.cash+=200;L(s,P.name+' pasa por la Salida y cobra 200 €.')}P.pos=i;L(s,P.name+' llega a '+T[i].n+'.');land(s,p,mod)};
const moveBy=(s,p,n)=>{const P=s.P[p],np=P.pos+n;if(np>=40){P.cash+=200;L(s,P.name+' pasa por la Salida y cobra 200 €.')}P.pos=np%40;L(s,P.name+' cae en '+T[P.pos].n+'.');land(s,p)};

const draw=(s,p,k)=>{const P=s.P[p],j=s.deck[k].shift(),[txt,f]=DECK[k][j];
 if(f[0]!=='jc')s.deck[k].push(j);
 s.card={k,j};L(s,P.name+' roba '+DN[k]+': «'+txt+'»');
 const [x,a,b]=f;
 if(x==='go')moveTo(s,p,0);
 else if(x==='to')moveTo(s,p,a);
 else if(x==='ut'||x==='rr'){const l=x==='ut'?UT:RR;const n=l.find(q=>q>P.pos);moveTo(s,p,n==null?l[0]:n,x==='ut'?{ut10:1}:{rr2:1})}
 else if(x==='get')P.cash+=a;
 else if(x==='pay')pay(s,p,-1,a);
 else if(x==='jc')P.jc.push(k);
 else if(x==='back'){P.pos=(P.pos-a+40)%40;L(s,P.name+' vuelve a '+T[P.pos].n+'.');land(s,p)}
 else if(x==='jail')goJail(s,p);
 else if(x==='rep'){let h=0,H=0;for(const i in s.own){const o=s.own[i];if(o.o===p){if(o.h===5)H++;else h+=o.h}}const c=h*a+H*b;if(c){pay(s,p,-1,c);L(s,P.name+' paga '+eur(c)+' por '+h+' casas y '+H+' hoteles.')}}
 else if(x==='payall')s.P.forEach((q,o)=>{if(o!==p&&!q.out)pay(s,p,o,a)});
 else if(x==='fromall')s.P.forEach((q,o)=>{if(o!==p&&!q.out)pay(s,o,p,a)})};

const debtor=s=>s.P.findIndex(P=>!P.out&&P.cash<0);
const actor=s=>{if(s.phase!=='play')return -1;const d=debtor(s);if(d>=0)return d;const q=s.pend;
 if(q&&q.t==='auc')return q.act[q.cur];if(q&&q.t==='trade')return q.to;return s.turn};
const canManage=(s,p)=>s.phase==='play'&&actor(s)===p&&(debtor(s)===p||!s.pend||s.pend.t==='buy');

const vBuild=(s,p,i)=>{const t=T[i],o=s.own[i];if(!o||o.o!==p||t.k!=='p')return 'No es tuya';if(!canManage(s,p))return 'Ahora no puedes';
 if(!ownAll(s,p,t.g))return 'Necesitas todo el grupo';const gs=grp(t.g);if(gs.some(j=>s.own[j].m))return 'Hay una hipotecada en el grupo';
 if(o.h>=5)return 'Ya tiene hotel';if(o.h>Math.min(...gs.map(j=>s.own[j].h)))return 'Construye por igual en todo el grupo';
 if(o.h<4&&s.bank.h<1)return 'No quedan casas en el banco';if(o.h===4&&s.bank.H<1)return 'No quedan hoteles en el banco';
 if(s.P[p].cash<HC[t.g])return 'No tienes dinero suficiente';return ''};
const vSell=(s,p,i)=>{const t=T[i],o=s.own[i];if(!o||o.o!==p||!o.h)return 'No tiene casas';if(!canManage(s,p))return 'Ahora no puedes';
 if(o.h<Math.max(...grp(t.g).map(j=>s.own[j].h)))return 'Vende por igual en todo el grupo';if(o.h===5&&s.bank.h<4)return 'El banco no tiene 4 casas para cambiar el hotel';return ''};
const vMort=(s,p,i)=>{const t=T[i],o=s.own[i];if(!o||o.o!==p||o.m)return 'No se puede hipotecar';if(!canManage(s,p))return 'Ahora no puedes';
 if(t.k==='p'&&grp(t.g).some(j=>s.own[j]&&s.own[j].h))return 'Vende antes las casas del grupo';return ''};
const vUnm=(s,p,i)=>{const o=s.own[i];if(!o||o.o!==p||!o.m)return 'No está hipotecada';if(!canManage(s,p))return 'Ahora no puedes';
 if(s.P[p].cash<unCost(i))return 'No tienes dinero suficiente';return ''};

const tradable=(s,p,i)=>{const o=s.own[i],t=T[i];return !!o&&o.o===p&&!(t.k==='p'&&grp(t.g).some(j=>s.own[j]&&s.own[j].h))};
const vDeal=(s,q)=>{const A=s.P[q.from],B=s.P[q.to];
 if(!B||B.out||q.to===q.from)return 'Elige con quién';
 if(!q.give.every(i=>tradable(s,q.from,i))||!q.get.every(i=>tradable(s,q.to,i)))return 'Alguna propiedad no se puede cambiar (tiene casas en su grupo)';
 for(const v of [q.gc,q.tc,q.gj,q.tj])if(!Number.isInteger(v)||v<0)return 'Cantidades no válidas';
 if(q.gc>A.cash)return A.name+' no tiene tanto dinero';if(q.tc>B.cash)return B.name+' no tiene tanto dinero';
 if(q.gj>A.jc.length||q.tj>B.jc.length)return 'No hay tantas tarjetas de salir de la cárcel';
 if(!q.give.length&&!q.get.length&&!q.gc&&!q.tc&&!q.gj&&!q.tj)return 'La oferta está vacía';return ''};

const next=s=>{let n=s.turn;do{n=(n+1)%s.P.length}while(s.P[n].out);s.turn=n;s.rolled=false;s.doubles=0;s.card=null;L(s,'Turno de '+s.P[n].name+'.')};

const roll=(s,p)=>{const P=s.P[p],d=[r6(),r6()],sum=d[0]+d[1],dbl=d[0]===d[1];s.dice=d;s.card=null;
 L(s,P.name+' saca '+d[0]+' y '+d[1]+'.');
 if(P.j){if(dbl){P.j=false;P.jt=0;s.rolled=true;L(s,'¡Dobles! Sale de la cárcel.');moveBy(s,p,sum)}
  else{P.jt++;if(P.jt>=3){P.j=false;P.jt=0;s.rolled=true;pay(s,p,-1,50);L(s,'Tercer intento sin dobles: paga 50 € y sale.');moveBy(s,p,sum)}
  else{s.rolled=true;L(s,'Sin dobles: sigue en la cárcel.')}}return}
 if(dbl){s.doubles++;if(s.doubles===3){L(s,'Tres dobles seguidos.');goJail(s,p);return}}
 s.rolled=!dbl;moveBy(s,p,sum)};

const aucCheck=s=>{const q=s.pend;
 if(q.act.length===1&&q.lead===q.act[0]){s.P[q.lead].cash-=q.bid;s.own[q.i]={o:q.lead,h:0,m:false};L(s,nm(s,q.lead)+' gana la subasta de '+T[q.i].n+' por '+eur(q.bid)+'.');s.pend=null}
 else if(!q.act.length){L(s,'Nadie compra '+T[q.i].n+'.');s.pend=null}};

const bankrupt=(s,p)=>{const P=s.P[p],to=P.owe;
 for(const i in s.own){const o=s.own[i];if(o.o!==p||!o.h)continue;const c=HC[T[i].g];if(o.h===5){P.cash+=c*5/2;s.bank.H++}else{P.cash+=c*o.h/2;s.bank.h+=o.h}o.h=0}
 if(to!=null&&to>=0&&!s.P[to].out){const Q=s.P[to];Q.cash+=P.cash;for(const i in s.own)if(s.own[i].o===p)s.own[i].o=to;Q.jc.push(...P.jc);L(s,P.name+' entra en bancarrota. Todo lo suyo pasa a '+Q.name+'.')}
 else{for(const i in s.own)if(s.own[i].o===p)delete s.own[i];for(const k of P.jc)s.deck[k].push(JC[k]);L(s,P.name+' entra en bancarrota. Sus propiedades vuelven al banco.')}
 P.jc=[];P.cash=0;P.out=true;P.j=false;P.owe=null;
 if(s.turn===p){s.pend=null;if(s.P.filter(x=>!x.out).length>1)next(s)}};

const settle=s=>{for(const P of s.P)if(P.cash>=0)P.owe=null;
 const live=s.P.map((P,i)=>P.out?-1:i).filter(i=>i>=0);
 if(s.phase==='play'&&live.length===1){s.phase='over';s.win=live[0];s.pend=null;L(s,'¡'+s.P[live[0]].name+' gana la partida!')}};

// Aplica una acción del jugador p. Devuelve '' si va bien o el motivo si no se puede.
const act=(s,p,a)=>{
 if(s.phase!=='play')return 'La partida no está en juego';
 const P=s.P[p],q=s.pend,me=actor(s),mg={build:1,sell:1,mort:1,unm:1}[a.t];
 if(!mg&&p!==me)return 'No te toca';
 let e='';
 switch(a.t){
 case 'roll':if(q||debtor(s)>=0||s.rolled)return 'Ahora no puedes tirar';roll(s,p);break;
 case 'payjail':if(!P.j||s.rolled||q)return 'Ahora no';if(P.cash<50)return 'No tienes 50 €';P.cash-=50;P.j=false;P.jt=0;L(s,P.name+' paga 50 € y sale de la cárcel.');break;
 case 'usecard':{if(!P.j||s.rolled||q||!P.jc.length)return 'Ahora no';const k=P.jc.shift();s.deck[k].push(JC[k]);P.j=false;P.jt=0;L(s,P.name+' usa su tarjeta y sale de la cárcel.');break}
 case 'buy':if(!q||q.t!=='buy')return 'Ahora no';if(P.cash<T[q.i].p)return 'No tienes dinero suficiente';P.cash-=T[q.i].p;s.own[q.i]={o:p,h:0,m:false};L(s,P.name+' compra '+T[q.i].n+' por '+eur(T[q.i].p)+'.');s.pend=null;break;
 case 'auction':{if(!q||q.t!=='buy')return 'Ahora no';const order=[];for(let k=0;k<s.P.length;k++){const x=(s.turn+k)%s.P.length;if(!s.P[x].out)order.push(x)}
  s.pend={t:'auc',i:q.i,bid:0,lead:-1,act:order,cur:0};L(s,'Se subasta '+T[q.i].n+'.');break}
 case 'bid':{if(!q||q.t!=='auc')return 'Ahora no';const n=+a.n;if(!(n>0))return 'Puja no válida';const nb=q.bid+n;if(P.cash<nb)return 'No tienes tanto dinero';
  q.bid=nb;q.lead=p;q.cur=(q.cur+1)%q.act.length;L(s,P.name+' puja '+eur(nb)+'.');aucCheck(s);break}
 case 'pass':if(!q||q.t!=='auc')return 'Ahora no';q.act.splice(q.cur,1);if(q.cur>=q.act.length)q.cur=0;L(s,P.name+' se retira de la subasta.');aucCheck(s);break;
 case 'end':if(q||debtor(s)>=0||!s.rolled)return 'Aún no puedes terminar el turno';next(s);break;
 case 'build':{e=vBuild(s,p,a.i);if(e)return e;const o=s.own[a.i],c=HC[T[a.i].g];P.cash-=c;if(o.h===4){s.bank.H--;s.bank.h+=4}else s.bank.h--;o.h++;L(s,P.name+(o.h===5?' pone un hotel en ':' construye una casa en ')+T[a.i].n+'.');break}
 case 'sell':{e=vSell(s,p,a.i);if(e)return e;const o=s.own[a.i],c=HC[T[a.i].g];P.cash+=c/2;if(o.h===5){s.bank.H++;s.bank.h-=4}else s.bank.h++;o.h--;L(s,P.name+' vende un edificio de '+T[a.i].n+' por '+eur(c/2)+'.');break}
 case 'mort':e=vMort(s,p,a.i);if(e)return e;s.own[a.i].m=true;P.cash+=T[a.i].p/2;L(s,P.name+' hipoteca '+T[a.i].n+' y recibe '+eur(T[a.i].p/2)+'.');break;
 case 'unm':e=vUnm(s,p,a.i);if(e)return e;s.own[a.i].m=false;P.cash-=unCost(a.i);L(s,P.name+' levanta la hipoteca de '+T[a.i].n+' por '+eur(unCost(a.i))+'.');break;
 case 'bankrupt':if(debtor(s)!==p)return 'Solo quien tiene deudas puede declararse en bancarrota';bankrupt(s,p);break;
 case 'offer':{if(q||debtor(s)>=0||p!==s.turn)return 'Ahora no puedes proponer tratos';
  const d={t:'trade',from:p,to:+a.to,give:(a.give||[]).map(Number),get:(a.get||[]).map(Number),gc:+a.gc||0,tc:+a.tc||0,gj:+a.gj||0,tj:+a.tj||0};
  e=vDeal(s,d);if(e)return e;s.pend=d;L(s,P.name+' propone un trato a '+nm(s,d.to)+'.');break}
 case 'accept':{if(!q||q.t!=='trade')return 'Ahora no';e=vDeal(s,q);if(e){s.pend=null;return e}
  const A=s.P[q.from],B=s.P[q.to];
  A.cash+=q.tc-q.gc;B.cash+=q.gc-q.tc;
  B.jc.push(...A.jc.splice(0,q.gj));A.jc.push(...B.jc.splice(0,q.tj));
  for(const i of q.give){s.own[i].o=q.to;if(s.own[i].m)pay(s,q.to,-1,fee(i))}
  for(const i of q.get){s.own[i].o=q.from;if(s.own[i].m)pay(s,q.from,-1,fee(i))}
  L(s,B.name+' acepta el trato de '+A.name+'.');s.pend=null;break}
 case 'reject':if(!q||q.t!=='trade')return 'Ahora no';L(s,nm(s,q.to)+' rechaza el trato.');s.pend=null;break;
 default:return 'Acción desconocida'}
 settle(s);s.seq++;return ''};

root.ENG={G,R,HC,T,S,C,DECK,DN,JC,TOK,RR,UT,eur,grp,ownAll,rentOf,unCost,fee,newGame,act,actor,debtor,canManage,vBuild,vSell,vMort,vUnm,tradable,vDeal};
})(typeof window!=='undefined'?window:globalThis);
