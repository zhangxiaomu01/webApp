// White-robed swordswoman, in foot-local coordinates. Timing in 32 Hz samples.
(()=>{
"use strict";
const {sin,cos,PI,min,max,abs,hypot,atan2,pow,sqrt}=Math,rad=PI/180;
const mix=(a,b,k)=>a+(b-a)*k, clamp=x=>min(1,max(0,x)),ss=x=>clamp(x)**2*(3-2*clamp(x));
const sm=(x,a,b)=>ss((x-a)/(b-a)), pulse=(x,a,b,c)=>sm(x,a,b)*(1-sm(x,b,c));
function curve(f,k){
 let i=0; while(i<k.length-2 && k[i+1][0]<f)i++;
 let a=k[i],b=k[i+1],h=b[0]-a[0],u=clamp((f-a[0])/h),w=1-u;
 return a.slice(1).map((v,j)=>{
  ++j;
  const slope=(l,m)=>(m[j]-l[j])/(m[0]-l[0]);
  const average=(p,q)=>p*q<=0?0:2*p*q/(p+q);
  let s=slope(a,b),m=i===0?0:average(slope(k[i-1],a),s),n=i+2>=k.length?0:average(s,slope(b,k[i+2]));
  return mix(v,b[j],ss(u))+u*w*h*(w*m-u*n)
 })
}
const put=(a,x,y)=>[a[0]+x,a[1]+y],between=(a,b,t)=>[mix(a[0],b[0],t),mix(a[1],b[1],t)];
const ray=(a,d,r)=>put(a,cos(r)*d,sin(r)*d);
const ink='#2a1d20',dark='#4d3831',warm='#836045',ivory='#fff9e9',gold='#d69645',red='#b83c2c';
let c;
function shape(d,fill,s=ink,w=1.8){let path=typeof d==='string'?new Path2D(d):d;if(fill){c.fillStyle=fill;c.fill(path)}if(s){c.lineWidth=w;c.strokeStyle=s;c.stroke(path)}return path}
function line(d,color=warm,w=1){shape(d,0,color,w)}
function dot(x,y,rx,ry,fill,s,w){let d=new Path2D();d.ellipse(x,y,rx,ry,0,0,2*PI);shape(d,fill,s,w)}
function on(a,r,fn,x=1,y=1){c.save();c.translate(...a);c.rotate(r);c.scale(x,y);fn();c.restore()}
function grad(x,y,X,Y,...colors){let g=c.createLinearGradient(x,y,X,Y);colors.forEach((v,i)=>g.addColorStop(i/(colors.length-1),v));return g}
function goldG(x=0,y=-4,X=0,Y=4){return grad(x,y,X,Y,'#8e4c1f','#ffda7c','#fff3b1','#c58539','#734525')}
function jade(x,y,r=4){dot(x,y,r,r*1.12,grad(x-r,y-r,x+r,y+r,'#376454','#86d2b6','#347b6b','#18362f'),dark,1.3);dot(x-r*.26,y-r*.48,r*.28,r*.26,'#fffbd2',null)}
function tassel(x,y,t,r){
 on([x,y],r,()=>{line('M0 0L0 12',dark,2);shape('M0 9Q-5 21 -5 26Q0 29 5 26Q4 14 0 9',grad(-5,8,5,8,'#672324','#e45731','#8d291e'),ink,1);
 line('M0 12L-1 24M2 18L2 25','#ffad55',.8);dot(0,9,3,3,goldG(0,6,0,12),ink,1)})
}
// world foot targets. Stance feet are stationary while the other leg passes.
function root(f){
 let h=clamp((f-40)/96)*8;
 let x=h<1?24*h*h:h>7?336-24*(8-h)**2:(h-.5)*48;
 return x+curve(f,[[164,0],[178,-6],[191,23],[197,26],[214,12],[228,1],[244,0]])[0]
}
function foot(f,near){
 let x=near?-11:11,lift=0,roll=0;
 for(let n=near?0:1;n<8;n+=2){
  let t=clamp((f-40-12*n)/12);
  x=mix(x,n===6?325:n===7?347:48*(n+1),ss(t));lift+=sin(t*PI)**2;
  roll+=sin(2*PI*t)*sin(PI*t)*.49
 }
 let step=sm(f,171,186)*(1-sm(f,215,231));
 if(!near){x+=step*43;lift+=pulse(f,171,178,186)*.72+pulse(f,215,223,231)*.65}
 
 return [x-root(f),-lift*13,roll,lift]
}
function pose(f){
 let t=f/32,phase=(f-40)*PI/12;
 const move=sm(f,38,51)*(1-sm(f,125,137)),pace=sin(phase)*move;
 let [yaw]=curve(f,[[0,.10],[23,.10],[43,.94],[121,.94],[138,.72],[149,.35],[163,.55],[177,.42],[191,.99],[202,.89],[217,.55],[228,.24],[247,.33],[260,.1],[264,.1]]);
 let [shift,drop,tilt,nod]=curve(f,[[0,0,0,0,0],[24,0,0,0,0],[38,3,3,3,-3],[50,4,0,4,0],[122,4,0,4,0],[136,0,3,0,-1],[144,-3,6,-4,-4],[153,-8,2,-6,-5],[166,-7,0,-5,-8],[177,-5,6,-9,-4],[184,0,7,0,-1],[190,6,20,15,9],[197,7,22,16,10],[207,2,16,9,5],[218,-4,5,-6,0],[229,-6,2,-4,-4],[240,0,5,0,6],[250,1,2,0,4],[261,0,0,0,0],[264,0,0,0,0]]);
 const breath=sin(t*PI*32/33),bob=cos(phase*2)*move*3;
 let waist=[shift,-100+drop+bob+breath*.8],ang=tilt*rad,
 neck=put(waist,sin(ang)*56,-56*cos(ang)+1.35*breath+pace*.9);
 let head=put(neck,yaw*2,0),L=foot(f,true),R=foot(f,false);
 let wind=move*(.8+.13*sin(phase-.8))+pulse(f,170,190,212)-pulse(f,203,216,238)*.32;
 let near=put(neck,-21+18*yaw,14+4*yaw),far=put(neck,21-23*yaw,14-6*yaw);
 const reach=sm(f,136,150)*(1-sm(f,246,260));
 const draw=sm(f,151,165)*(1-sm(f,231,246));
 const loose=sm(f,164,168)*(1-sm(f,228,232));
 const theta=(60+5*yaw+move*2*sin(phase))*rad, guard=put(neck,-39-4*yaw,-19+4*yaw);
 const throat=ray(guard,47*draw,theta);
 const hilt=ray(guard,-12-51*draw,theta);
 const ready=put(waist,-4+29*yaw+3*pace,-5+move*(4-2*cos(phase*2)));
 const [a,b,deg]=curve(f,[[164,-77,-226,65],[169,-86,-187,114],[173,-77,-149,166],[177,-60,-144,204],[181,-48,-180,241],[184,-10,-202,263],[186,30,-199,285],[188,65,-170,326],[190,86,-127,367],[193,91,-86,395],[198,85,-78,401],[203,80,-89,389],[210,73,-126,332],[214,45,-167,282],[218,-16,-191,228],[222,-70,-167,165],[226,-84,-183,104],[230,-74,-229,64]]);
 let hand=between(ready,between(hilt,[a,b],loose),reach),sword=between(hilt,[a,b],loose);
 let angle=mix(theta,deg*rad,loose);
 const free=put(waist,9-6*yaw-pace*2,-7+2*move);
 let [u,v]=curve(f,[[136,23,-106],[149,28,-108],[163,46,-117],[179,43,-130],[191,-37,-86],[198,-37,-80],[215,40,-121],[226,39,-101],[242,23,-104],[255,21,-105]]);
 let off=between(free,[u,v],reach);
 let face=curve(f,[[0,.09],[19,.08],[37,1],[130,.98],[150,.66],[165,.94],[181,.89],[194,1],[210,.92],[223,.5],[238,.31],[249,.46],[261,.09],[264,.09]])[0];
 return {f,t,move,pace,phase,wind,yaw,face,waist,neck,head,near,far,L,R,ang,nod:(nod+move*sin(phase*2-1)*1.4+breath*.8)*rad,hand,off,throat,theta,sword,angle,draw,loose,reach,breath}
}
function sheath(p){
 on(p.throat,p.theta,()=>{
  shape('M-1 -6L83 -4Q95 -3 97 0Q95 3 83 4L-1 6 Z',grad(0,-6,0,6,'#201a1e','#865130','#593325','#211f20'));
  line('M2 -2L90 -1','#cf995a',1);
  for(let x of [0,7,63,86]) shape('M'+x+' -5.5h4v11h-4Z',goldG(0,-6,0,6),ink,1.3)
 })
}
function blade(p){
 let len=min(86,98*p.draw); // only the steel above the scabbard mouth
 on(p.sword,p.angle,()=>{
  if(len>0){
   let k=min(13,len)*sm(p.draw,.88,1),a=12+len;
   shape(`M12 -4 L${a-k} -3.3 L${a} 0 L${a-k} 3.3 L12 4Z`,grad(0,-4,0,4,'#acc6d4','#fffde8','#bad5d8','#426276','#f6fbff'),ink,1.45);
   line(`M14 0L${a} 0`,'#e4f8ff',1.3);
   line(`M13 -2L${a-k} -2.2`,'white',1.2)
  }
  shape('M-21 -3.4L12 -3L12 3L-21 3.4Z',grad(0,-4,0,4,'#663422','#d68647','#54221c'),ink,1.6);
  for(let x=-18;x<10;x+=4)line('M'+x+' -3l3 6','#381f1e',1.3);
  shape('M-23 -4Q-27 0 -23 4L-18 4L-18 -4Z',goldG(),ink,1.45);
  shape('M15 -3Q22 -9 16 -14Q12 -15 13 -10Q8 -8 9 -3L9 3Q8 8 13 10Q12 15 16 14Q22 9 15 3Z',goldG(0,-13,1,13),ink,1.6);
  line('M15 -11Q13 -7 13 0Q13 7 15 11','#ffe99e',1.4);jade(13,0,3);
  if(p.draw>.85){let x=16+75*sm(p.f,193,209);c.globalAlpha*=pulse(p.f,193,199,209);on([x,0],-p.angle,()=>{shape('M-14 0Q0 0 0 -16Q0 0 14 0Q0 0 0 16Q0 0 -14 0','#fff9ca',null)})}
 })
}
function locks(p){
 const {wind,head,phase,move,face,t,nod}=p;
 let x=-wind*36+sin(t*PI*32/33)*2-6*move*cos(phase),s=face;
 on(head,nod*.45,()=>{
  let a=-25-8*s,b=27-30*s;
  const path=shape(`M-31 -49 Q-49 -26 ${a-13} -6 C${a-16} 14 ${a+x-21} 33 ${a+x-14} 49 Q${a+x-10} 41 ${a+x-5} 40 Q${a+x-9} 51 ${a+x} 61 Q${a+x+1} 51 ${a+x+13} 47 Q${b+x+3} 56 ${b+x+14} 34 Q${b+x+14} 43 ${b+x+18} 45 Q${b+x+19} 29 ${b+11} 1 Q43 -29 34 -50Z`,grad(-33,-30,-22,58,'#191417','#241b21','#422e2c','#2a1e22','#1c1619'));
  c.save();c.clip(path);
  for(let i=0;i<12;i++){
   let j=mix(a-10,b+8,i/11);
   line(`M${j} -27 C${j+5} 13 ${j+x-16} 28 ${j+x} 53`,i%3?'#21191b':'#644235',i%3?1:2)
  } c.restore();
  line(`M-35 -18 C-39 4 ${a+x-25} 24 ${a+x-22} 42`,'#2b1d1c',1.7);
  line(`M-31 -17 C-34 10 ${a+x-9} 34 ${a+x-4} 62`,'#3b2923',1)
 })
}
function boot(p,foot,near){
 const [x,y,r]=foot;
 on([x,y-3],r,()=>{
  let k=10+5*p.yaw;
  shape(`M-10 -20Q-12 -13 -10 -2Q-6 2 ${k} -1Q${k+4} -8 ${k-4} -11L8 -22Z`,grad(-11,-10,k,0,'#271e20','#624437','#9e7051','#332323'));
  shape(`M-10 -5Q2 -2 ${k+1} -6L${k} 1Q6 4 -10 1Z`,near?'#503733':'#32292a',ink,1.6);
  line(`M-8 -4Q3 -2 ${k} -6`,'#f8d697',1.6);line('M1 -13L7 -9','#e2ad63',1.6)
 })
}
function lower(p){
 const {waist:[x,y],L,R,yaw,phase,move,wind,ang}=p;
 for(let ft of [R,L]){
  const near=ft===L, ox=near?-9:10, k=ft[0], j=ft[1];
  shape(`M${x+ox-11} ${y+12} Q${k-16} ${-41+j} ${k-9} ${j-9} L${k+9} ${j-9} Q${k+16+ft[3]*16} ${-44+j} ${x+ox+12} ${y+16}Z`,near?'#ab9077':'#675349',dark);
  boot(p,ft,near)
 }
 let trail=move*6*cos(phase-.45),l=min(L[0],R[0])-16-12*(1-yaw)-wind*12,r=max(L[0],R[0])+16+12*(1-yaw);
 let yl=-17+min(L[1],R[1])*.45-wind*8-trail*.45, yr=-17+min(L[1],R[1])*.48-4*p.pace, mid=(l+r)/2+3*p.pace;
 let b=-10-abs(p.pace)*7-max(0,wind)*3;
 const hem=(i=0)=>`M${l} ${yl-i} Q${l+10} ${yl+6-i} ${mid-12} ${b-i} Q${mid-1} ${b-3-i} ${mid+7} ${b-i} Q${r-10} ${yr+8-i} ${r} ${yr-i}`;
 let robe=shape(`${hem()} Q${r-2} ${y*.64} ${x+22} ${y} L${x-22} ${y} C${x-26} ${y+35} ${l+6} ${yl-27} ${l} ${yl}Z`,grad(l,0,r,0,'#89735e','#c8b7a3','#f8eedc','#fffaed','#eee1ca','#a48d77'));
 c.save();c.clip(robe);
 for(let i=0;i<7;i++){
  let a=i/7,j=mix(l,r,a),k=mix(x-20,x+19,a),v=max(0,wind)*4;
  shape(`M${k} ${y} Q${mix(k,j,.6)+v} ${y*.6} ${j-2} 0 L${j+10} 2 Q${mix(k,j,.5)+6+v} ${y*.5} ${k} ${y}`,grad(k,y,j,0,'#61432d88','#ceaf890b','#68463288'),null);
  line(`M${k+1} ${y+10} Q${mix(k,j,.7)+4+v} ${y*.5} ${j+3} -4`,'#fff9e673',1.6)
 }
 line(hem(9),'#976a3c',3.6);line(hem(9),'#efc77a',2);line(hem(5),'#986e48',1);
 shape(`M${x+9} ${y} Q${mid+16} ${y*.56} ${mid+10} ${b}l-15 4 Q${mid+8} ${y*.56} ${x+9} ${y}`,'#fff9e8ab',null);
 line(`M${x+10} ${y} Q${mid+15} ${y*.55} ${mid+9} ${b}`,'#73513e',1.4);
 for(let u of [.18,.82]){
 const k=mix(l,r,u),v=mix(yl,yr,u)+(b-(yl+yr)/2)*sin(u*PI)-18;
 on([k,v],u>.5?.25:-.25,()=>{
  for(let n=0;n<5;n++)on([0,0],n*PI*.4,()=>dot(0,-3,1.15,2.7,'#e5c180','#ae8650',.6));
  dot(0,0,1.25,1.25,'#fff1be',warm,.6);
  line('M-4 5 Q-6 0 -9 1Q-9 4 -4 5 M4 5 Q6 0 9 1Q9 4 4 5','#b48d58',.85);
 })
}
 for(let i=1;i<8;i++){
 let j=i/8,v=mix(l,r,j),h=mix(yl,yr,j)+(b-(yl+yr)/2)*sin(j*PI)-10;
 on([v,h],.7,()=>{shape('M-2 -2h4v4h-4Z','#f7de9b','#a6753b',.8)})}
 c.restore();shape(robe,null,ink,2.1)
}
function chest(p){
 let {neck:N,waist:W,yaw:s}=p;
 on(W,p.ang,()=>{
 const top=-56,h=13*s; c.save();c.scale(1-.27*s,1);
 shape('M-24 1Q-23 -17 -32 -40Q-33 -56 -11 -59L13 -59Q30 -56 32 -38L23 1Z',grad(-28,-13,28,-22,'#907560','#ece0c9','#fffdf3','#e3d3b9','#b2947c'));
 shape(`M${h-11} -59l11 24 12 -24Z`,'#db9570',dark,1.4);
 shape(`M${h-14} -59 Q${h} -31 23 -16L14 -11Q${h-12} -31 ${h-20} -54Z`,ivory,dark,1.6);
 shape(`M${h+12} -58 Q${h+6} -36 -22 -15L-17 -6Q${h+15} -26 ${h+19} -54Z`,grad(-15,-10,h+16,-56,'#ba9a75',ivory,'#f2e6cb'),dark,1.6);
 line(`M${h+15} -57Q${h+8} -33 -19 -11`,'#c69656',1.5);
 for(let j=0;j<3;j++)line(`M-17 ${-4-j*3}Q3 ${-7-j*3} 21 ${-21-j*4}`,'#96745180',1.4);
 shape('M-24 -7 Q0 -2 24 -8L24 4Q0 10 -24 4Z',grad(0,-9,0,8,'#61231e','#c0452c','#741f1b'),dark,1.6);
 line('M-23 1Q0 6 21 2','#e59049',1.2);c.restore();
 })
}
function sash(p){
 let {yaw,waist,wind,t,phase}=p;
 let s=sin(t*32*PI/33),flap=sin(phase-.6)*p.move;
 let a=put(waist,14*yaw,2);
 on(a,0,()=>{
 const lag=sin(t*PI*32/33-.7),flick=sin(phase-.8)*p.move;
 const travel=sm(wind,.1,.86);
 const ex=39-140*wind+4*s+5*flap,ey=58-45*travel+12*flick-10*wind;
 const cx=10-55*wind,cy=35+10*travel+lag*2,kx=ex+7+9*travel,ky=ey-24+4*travel;
 const drape=shape(`M5 1 C${cx+7} ${cy} ${kx} ${ky} ${ex} ${ey} l${-4+3*travel} ${-6-1*travel} l${-6+4*travel} 5 C${kx-12+19*travel} ${ky+3-13*travel} ${cx-9} ${cy+4-15*travel} -6 2Z`,grad(0,0,7,ey,'#6d201b','#e5562d','#a8211a','#ed573a'),ink,1.6);
 c.save();c.clip(drape);line(`M2 3C${cx+2} ${cy} ${kx-4} ${ky-1} ${ex-2} ${ey-3}`,'#ffab63',1.8);c.restore();
 on([0,3],wind*.57+s*.09,()=>{line('M0 0V19',ink,3);dot(0,10,3,4,goldG(0,6,0,14),dark,1);jade(0,21,5.4);line('M-2 27l-1 10M0 27v11M2 27l1 9','#457b69',1.5)});
 shape('M-12 0Q-6 -5 0 -6Q6 -5 12 0Q6 5 0 6Q-6 6 -12 0Z',goldG(0,-6,0,6),ink,1.6);dot(0,0,5,5,'#b2782e',dark,1.3);dot(0,0,3.1,3.1,'#ffe09a',null)
 })
}
function sleeve(p,near){
 const S=near?p.near:p.far,H=near?p.hand:p.off;
 const mirror=near?1:-1;
 const [turn]=near?curve(p.f,[[0,-20],[40,-9],[136,-12],[144,-59],[151,-132],[164,-144],[170,-131],[175,-138],[181,-100],[186,-58],[191,15],[197,29],[206,8],[215,-68],[222,-127],[232,-144],[242,-133],[246,-107],[251,-42],[261,-20],[264,-20]]):curve(p.f,[[0,-21],[50,-50],[130,-50],[153,-93],[165,-110],[180,-44],[196,22],[213,-50],[223,-114],[241,-96],[264,-21]]);
 // Build the entire sleeve around the cuff and elbow. The fabric hangs in world space.
 const a=(turn+(near?0:-(1-p.reach)*p.yaw*51))*rad, X=[cos(a)*mirror,sin(a)],Y=[-sin(a)*mirror,cos(a)];
 const local=(u,v)=>put(H,X[0]*u+Y[0]*v,X[1]*u+Y[1]*v);
 const E=local(-32,0),W=local(-10,0);
 const J=between(E,S,.48);
 const arch=put(E,mirror*(-6),2);
 let arm=new Path2D();arm.moveTo(...S);arm.quadraticCurveTo(...J,...E);arm.quadraticCurveTo(...local(-21,1),...W);
 // Outer contour and light wrap have a shared sweep, no elbow socket.
 line(arm,ink,27);
 line(arm,grad(S[0]-10,S[1],E[0]+14,E[1]+8,'#ad937c','#fff8e7','#f6efe0','#b7a18b'),23.7);
 const fold=atan2(E[1]-S[1],E[0]-S[0]),length=hypot(E[1]-S[1],E[0]-S[0]);
 on(S,fold,()=>{
  let end=length*.93;
  for(let j=0;j<3;j++){
   let y=-5+4.5*j;
   shape(`M-4 ${y} Q${end*.52} ${y-1} ${end} ${y+3} Q${end*.4} ${y-4} -4 ${y}`,j===1?'#ffffff8c':'#a6825742',null)
  }
  line('M-7 1Q-6 7 3 9','#ebd7b6',1.2)
 });
 const drape=put(local(-34,12),-mirror*5-5*p.wind,11+4*cos(a));
 let A=local(-40,-2),B=local(-23,-14.5),C=local(-9,-11.6),D=local(-7,9.5);
 const D2=local(-9,13.5);
 const cusp=put(drape,mirror*8,3);
 const cloth=`M${A} Q${local(-35,-14)} ${B} Q${local(-13,-14)} ${C} C${local(-4,-5)} ${local(-4,5)} ${D} Q${D2} ${cusp} Q${put(drape,-2*mirror,5)} ${drape} Q${put(A,-6*mirror,8)} ${A}`;
 const body=shape(cloth,grad(...B,...drape,'#fffdf3','#f6ecda','#d1bda7','#af9782'),null);
 c.save();c.clip(body);
 shape(`M${local(-39,-4)} Q${local(-18,-7)} ${local(-10,0)} Q${local(-19,-12)} ${local(-39,-4)}`,'#97795a62',null);
 shape(`M${drape} Q${local(-32,5)} ${local(-13,0)} Q${local(-27,4)} ${put(drape,8*mirror,1)}`,'#fffae8a3',null);
 line(`M${local(-31,-8)} Q${local(-16,-12)} ${local(-12,-7)}`,'#fffcef',2.7);
 c.restore();
 line(`M${local(-31,-11)} Q${local(-16,-16)} ${C} C${local(-4,-5)} ${local(-4,5)} ${D} Q${D2} ${cusp} Q${put(drape,-2*mirror,5)} ${drape} Q${put(A,-6*mirror,8)} ${A}`,dark,1.6);
 const m=local(-10,7), n=put(cusp,0,-4);
 line(`M${local(-13,-12)} Q${local(-7,-4)} ${m} Q${local(-11,11)} ${n}`,'#b9843f',1.9);
 line(`M${local(-15,-12)} Q${local(-10,-4)} ${local(-12,6)} Q${local(-14,11)} ${put(n,0,-1.7)}`,'#f6d990',1.1);
 for(let j of [.19,.47,.74]){let [x,y]=between(m,n,j);dot(x,y,1.5,1.5,'#ffe9af','#916538',.7)}
}
function hand(p,near){
 const grip=near?p.hand:p.off,k=near?p.reach:0;
 on(grip,k*(p.angle-PI/2),()=>{
  let skin=grad(-7,-6,4,6,'#ffe0b1','#f7c795','#c58356');
  shape('M-9 -4Q-6 -9 -2 -7L5 -6Q9 -4 7 3Q6 7 0 6L-7 4Z',skin,ink,1.5);
  for(let x of [-2,1.4,4.6])line(`M${x} 1l-.6 4`,'#83442e',.95);
  shape('M-7 -3Q-2 -9 4 -4 Q6 -1 2 -1L-2 -1L-4 1','#ffd3a2','#804632',1.1)
 },near?1:-1,1)
}
function trail(p){
 let f=p.f;
 if(f<=185||f>203)return;
 c.save();c.globalAlpha=.79*pulse(f,185,191,203);
 for(let [d,w,col,alpha] of [[95,66,'#83d7c5',.28],[104,36,'#d7ffeb',.52],[107,19,'#fffbe1',.95],[116,3,'#ffebb4',.95],[79,4,'#fffce2',.85]]){
 let path=new Path2D();let j=0;
 for(let side of [1,-1])for(let i=0;i<=32;i++){
 let k=side>0?i/32:1-i/32,u=mix(max(f-7.5,184),min(f,194),k);
 let s=pose(u),q=ray(s.sword,d-(side<0?w*sin(k*PI*.79):0),s.angle);
 q[0]+=root(u)-root(p.f);if(j++===0)path.moveTo(...q);else path.lineTo(...q)}
 c.save();c.globalAlpha*=alpha;shape(path,col,null);c.restore()
 }c.restore()
}
function render(ctx,f){
 c=ctx;const p=pose(f);c.save();c.lineJoin=c.lineCap='round';
 trail(p);sheath(p);if(f<150||f>246)blade(p);
 locks(p);lower(p);sleeve(p,false);hand(p,false);
 chest(p);sash(p);let edge=p.waist[0]-18+49*sm(p.yaw,.18,.57)+65*sm(p.reach,.02,.55);c.save();c.beginPath();c.rect(edge,-180,108,135);c.clip();sleeve(p,false);hand(p,false);c.restore();
 let blink=max(...[14,87,141,209,251].map(n=>pulse(f,n-2,n,n+2)));
 on(p.head,p.nod,()=>window.paintHead(c,p.face,blink,p.reach,p.wind,p.t));
 sleeve(p,true);if(f>=150&&f<=246){blade(p);let visible=sm(f,149,152)*(1-sm(f,162,167))+sm(f,228,232)*(1-sm(f,244,247));if(visible>0)on(p.throat,p.theta,()=>{c.globalAlpha*=visible;shape("M-2 -5.6L20 -4L26 0L19 4L-2 5.6Z",grad(0,-5,0,5,"#402821","#915530","#23191a"),ink,1.25);shape("M-2 -6H2V6H-2ZM6 -5H8V5H6Z",goldG(0,-6,0,6),dark,1.15);jade(12,0,2.6)})}hand(p,true);c.restore()
}
window.White={render,pose,root};
})();
