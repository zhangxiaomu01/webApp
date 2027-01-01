// White Swordsman. Local neck origin, y points down. All contours are drawn in pose.
(() => {
  "use strict";
  const clamp = x => Math.max(0, Math.min(1,x));
  const ink = "#211814", black = "#170f0e", sepia = "#563b32";
  window.paintHead = function(ctx, yaw=0, blink=0, focus=0, wind=0, t=0) {
    const c=ctx, y=clamp(yaw), turn=y*(1.36-.36*y), f=clamp(focus), shut=clamp(blink);
    const drift=-wind*(4.6+Math.sin(6*t))+.6*Math.sin(2.6*t);
    c.save();
    c.lineJoin=c.lineCap="round";
    const mix=(a,b,k=turn)=>a+(b-a)*k;
    function ramp(g, colors) {
      colors.forEach((color,i)=>g.addColorStop(i/(colors.length-1),color));
      return g;
    }
    const grad=(x,a,b,...colors)=>ramp(c.createLinearGradient(x,a,x,b),colors);
    const halo=(x,a,r,...colors)=>ramp(c.createRadialGradient(x,a,0,x,a,r),colors);
    function paint(path, color, width=0, edge=ink) {
      if(color){ c.fillStyle=color; c.fill(path); }
      if(width){ c.strokeStyle=edge; c.lineWidth=width; c.stroke(path); }
      return path;
    }
    function oval(x,a,w,h,color,width=0,edge=ink,angle=0) {
      let p=new Path2D();
      p.ellipse(x,a,w,h,angle,0,Math.PI*2);
      return paint(p,color,width,edge);
    }
    // Contours have matching cubic handles in both projections.
    function curve(fr,pr,color,width=0,edge=ink) {
      const v=pr ? fr.map((n,i)=>mix(n,pr[i])) : fr;
      const p=new Path2D();
      p.moveTo(v[0],v[1]);
      for(let i=2;i<v.length;i+=6)p.bezierCurveTo(...v.slice(i,i+6));
      if(color)p.closePath();
      return paint(p,color,width,edge);
    }
    const line=(a,b,w,col)=>curve(a,b,null,w,col);
    const hair=halo(-8,-55,43,"#58453b","#42332c","#302420","#211a17");
    // Chignon, double coil and jade hairpin.
    c.save();
    c.translate(-15*turn,0);
    c.rotate(-.035*turn);
    const bun = oval(0,-86,18.8,14.3,halo(-3,-93,19,"#685549","#46362f","#241b18"),2);
    c.clip(bun);
    curve([-11,-100,-4,-98,-2,-91,-6,-82,-2,-86,1,-96,-11,-100],null,"#271b1766");
    curve([3,-100,8,-96,13,-85,1,-76,15,-80,14,-102,3,-100],null,"#25191273");
    curve([16,-94,20,-87,12,-81,5,-81,10,-80,18,-84,20,-86],null,"#91664c65");
    line([-12,-95,-5,-101,6,-100,6,-83],null,.85,"#e2b99254");
    line([-10,-98,-19,-95,-16,-83,-9,-80],null,.87,"#e2b99245");
    line([-5,-98,3,-94,-4,-82,-10,-80],null,.78,"#261c19a3");
    line([1,-99,7,-99,12,-89,8,-84],null,.56,"#261c19bc");
    line([8,-98,15,-96,14,-89,14,-88],null,.62,"#d4b4925d");
    oval(-10,-92,1.8,.65,"#f9e6cc72",0,ink,-.4);
    oval(-7,-93,.84,.66,"#f9e6cc4b");
    oval(0,-94,1.7,.89,"#ffead54f");
    oval(3,-93,.65,.6,"#ffead563");
    c.restore();
    // Continuous dark underpainting behind the temples and ears.
    curve([-34,-15,-48,-43,-32,-75,0,-75,30,-75,46,-45,34,-18,28,-6,-25,-4,-34,-15],
          [-34,-9,-50,-43,-26,-76,3,-75,27,-74,45,-54,32,-25,13,-15,-18,2,-34,-9],hair,1.9);
    function ear(x,side){
      c.save();c.translate(x,-21);c.scale(side,1);
      curve([-3,0,-5,-12,6,-11,5,-3,4,5,-3,11,-3,0],null,"#e9af88",1.5);
      line([2,-5,0,-5,-1,-2,.2,1],null,1.1,"#ae6145");
      oval(1,3,1,.65,"#ffe2c0");
      c.restore();
    }
    ear(mix(32.4,23),1);
    ear(mix(-32.4,-.5),-1);
    // A softly rounded cheek and a nose that becomes silhouette in profile.
    const face=curve([-29,-32,-28,-68,26,-66,29,-33,29,-29,28,-23,28,-19,27,-17,27,-16,27,-14,26,-6,10,0,0,0,-12,0,-26,-8,-27,-14,-28,-21,-29,-26,-29,-32],
      [4,-33,5,-69,37,-62,34,-34,34,-30,33,-23,37.8,-19,38,-17,34,-17,34,-15,33,-5,30,0,19,0,12,0,2,-5,2,-12,2,-20,3,-28,4,-33],
      halo(5+19*turn,-18,34,"#ffead2","#ffdbbb","#e1a583"),1.7);
    c.save();c.clip(face);
    for(const sx of [-1,1]){
      const cx=mix(17*sx,sx<0?17:44);
      oval(cx,-14,10,5,halo(cx,-14,9,"#ff785a48","#ff786000"));
    }
    curve([-30,-52,0,-68,44,-52,32,-17,22,-19,20,-31,15,-35,17,-30,9,-30,8,-31,-8,-30,-12,-31,-11,-39,-14,-34,-25,-27,-28,-14],
          [-3,-43,9,-66,47,-57,39,-19,35,-23,35,-29,32,-32,31,-31,30,-29,29,-27,27,-26,26,-26,28,-37,26,-30,17,-32,9,-14],"#8e422b3b");
    // Ink lids, brown-black irises and reflected light. Blink occludes the iris.
    function eye(s){
      const far=s===1;
      const a=far ? clamp((.74-y)/.32):1;
      if(!a)return;
      c.save();
      if (far) {
        const veil=new Path2D();
        veil.rect(-30,-40,58+4*turn,29);
        c.clip(veil);
      }
      c.translate(far?13+19*turn+8.5*(1-a)*(1-a):mix(-13,24)-2.3*Math.sin(Math.PI*y),-22.3);
      c.scale(s*(far ? .53+.47*a : 1-.28*turn),1);
      c.globalAlpha*=clamp(a*2.65);
      const h=shut*8+f*(1-shut)*1.55;
      c.save();c.globalAlpha*=clamp((1-shut)*2.2);
      const lid=curve([-5,-3+h,-3,-6.5+h,3,-7+h,6,-3+h*.82,5,2.5,3,5.7,0,5.5,-3.8,5.5,-5,2,-5,-3+h],null,"#fff5e4");
      c.save();c.clip(lid);
      const pupil=far ? -.25 : .25-1.1*turn;
      oval(pupil,-.4,4.1,6,grad(0,-3,5,"#130e13","#28191b","#795037"),.9,black);
      oval(pupil,-1.2,2.5,4,"#130d11");
      oval(pupil-s*1.45,-2.6,1.16,1.28,"#fffdf0");
      oval(pupil+s*1.45,2.9,.61,.65,"#ebbd83");
      c.restore();
      c.restore();
      c.save();c.globalAlpha*=1-shut;
      curve([-5.8,-2.7+h,-3,-6.3+h,3,-8+h,7.2,-5+h*.82,6,-4+h*.82,6,-1+h*.78,5.5,.6+h*.5,4,-5+h*.9,-1,-5.1+h,-5.8,-2.7+h],null,black,.6,black);
      line([-2,5,-.5,5.6,1.5,5.6,2,5.1],null,.65,"#bb7559");
      c.restore();
      if(shut>0) {
        c.save();c.globalAlpha*=shut;
        const lidY=-4+7.3*shut;
        line([-4.6,lidY,-2,lidY+1.6,3,lidY+1.6,6,lidY-.9],null,1.6,black);
        c.restore();
      }
      curve([-5,-8.8+f*2,-3,-10.5+f,3,-11.6-f*2,8,-9.5-f*2,2,-10.5-f,-4,-7.1+f*2,-5,-8.8+f*2],null,ink,.4);
      c.restore();
    }
    eye(-1);eye(1);
    c.save(); c.globalAlpha*=1-y;
    oval(33*turn,-13.7,.72,.68,"#a26147");
    c.restore();
    const lip=29*turn;
    line([lip-3.2,-7.2,lip-1,-6+f*-1.3,lip+2,-6-f,lip+3.1,-7.6+f],null,1.18,"#733c35");
    line([lip-.7,-5.4,lip-.5,-5.2,lip+.5,-5.2,lip+1,-5.4],null,.7,"#fff6db");
    c.restore();

    // Swept fringe and two overlapping side locks.
    const fringe=curve([-36,-30,-46,-56,-23,-76,-3,-75,19,-77,39,-59,38,-38,38,-34,36,-31,33,-29,32,-39,25,-42,22,-46,24,-41,23,-37,22,-34,18,-35,15,-39,12,-41,13,-37,13,-34,15,-32,5,-33,0,-39,-3,-44,-2,-38,0,-36,3,-32,-8,-34,-12,-41,-12,-46,-15,-39,-21,-33,-29,-29,-31,-29,-33,-28,-36,-30],
      [-38,-28,-47,-58,-18,-78,5,-75,28,-75,47,-56,44,-41,43,-34,39,-30,36,-30,40,-36,38,-41,35,-45,36,-41,36,-36,35,-33,34,-35,33,-38,32,-40,32,-37,31,-33,29,-31,27,-36,28,-39,27,-44,26,-40,24,-37,21,-35,16,-32,12,-31,9,-28,1,-25,-6,-22,-17,-22,-27,-22,-34,-24,-38,-28],hair,1.6);
    c.save();c.clip(fringe);
    // Broad curved locks carry their own shadow; short glints break up the crown.
    curve([-9,-73,-20,-62,-27,-44,-13,-29,-23,-50,-15,-61,-9,-73],
          [6,-74,-8,-65,1,-42,-20,-28,-3,-34,-1,-55,6,-74],"#22140f45");
    curve([-5,-72,-16,-57,-7,-39,2,-36,-8,-50,-6,-64,-5,-72],
          [9,-72,5,-55,11,-42,6,-32,18,-44,7,-63,9,-72],"#24161154");
    curve([3,-76,16,-64,21,-45,15,-33,21,-39,24,-64,3,-76],
          [12,-76,30,-63,29,-47,29,-31,35,-52,32,-64,12,-76],"#25140f50");
    curve([12,-75,20,-66,36,-53,36,-29,38,-55,28,-65,12,-75],
          [15,-75,24,-70,44,-60,39,-29,47,-51,35,-66,15,-75],"#d6987527");
    line([-14,-72,-23,-64,-33,-54,-33,-41],[-6,-72,-10,-60,-16,-44,-32,-39],.8,"#c8936e50");
    line([-16,-70,-30,-58,-32,-45,-35,-40],[-10,-70,-9,-61,-25,-44,-36,-44],.52,"#130d0b72");
    line([-6,-73,-24,-54,-10,-38,-6,-32],[7,-73,18,-55,6,-42,-3,-30],.85,"#150e0a70");
    line([-4,-73,-11,-57,-4,-41,6,-37],[9,-72,25,-57,20,-47,8,-29],.74,"#d6a37536");
    line([1,-73,8,-68,4,-55,9,-46],[11,-71,21,-62,26,-53,24,-41],.65,"#140b0964");
    line([3,-72,11,-64,20,-57,16,-42],[17,-71,28,-61,31,-51,29,-43],.67,"#e6bd9543");
    line([14,-70,23,-65,24,-49,28,-47],[18,-71,32,-65,37,-56,38,-47],.7,"#160d0c5a");
    for(let i=0;i<22;i++){
      const xx=i*3-32+Math.sin(i*2.4), yy=-51-2.7*Math.cos(xx*.09)+Math.sin(i*5)*1.45;
      oval(xx,yy,1.1+.6*Math.sin(i*2),.73+.33*Math.cos(i*8),i%3?"#fcd9ba37":"#e6c8af13",0,ink,xx*.013);
    }
    for(let i=0;i<9;i++) {
      const x=-22+5.6*i+Math.cos(i*4.4)*1.1, h=-52+Math.abs(x)*.12+Math.sin(i*5.45)*1.5;
      curve([x-1.7,h,x-1.5,h-1.2,x,h-4,x+1,h-5+2*Math.sin(i*3.44),x+1,h-3,x+1.4,h-3,x+2.5,h-1,x+1,h-2,x-.5,h-.2,x-1.7,h], null, i%2?"#f6d3b81f":"#f6d3b811");
    }
    c.restore();
    line([-16,-54,-14,-45,-14,-38,-8,-35],[29,-55,25,-41,25,-38,22,-36],.61,"#28181c98");
    line([-6,-57,-5,-50,-1,-41,9,-35],[31,-57,31,-50,33,-41,34,-38],.81,"#c9ac933a");
    line([8,-55,7,-48,10,-42,14,-38],[37,-53,37,-48,39,-40,38,-37],.8,"#150d1344");
    // Strands lifted off the temple by the breeze.
    curve([-24,-49,-26,-40,-27,-15,-24+drift,-6,-31,-11,-32,-27,-33,-33,-33,-39,-30,-46,-24,-49],
      [18,-53,13,-35,7,-15,12+drift,6,6,-1,1,-20,4,-32,7,-43,10,-49,18,-53],hair,1.1);
    line([-28,-42,-30,-31,-31,-12,-22+drift,-3],[13,-44,7,-28,7,-11,16+drift,8],.75,ink);
    line([-26,-39,-27,-30,-28,-26,-27,-18],[11,-40,7,-30,6,-25,8,-14],.83,"#a37a6270");
    c.save();c.globalAlpha*=clamp((.63-y)*5);
    curve([20,-49,26,-35,31,-22,24+drift*.55,-6,32,-15,35,-35,31,-42,28,-47,22,-49,20,-49],
       [32,-49,35,-34,38,-22,36+drift,-14,39,-16,41,-38,38,-43,36,-47,34,-49,32,-49],hair,1.3);
    c.restore();
    line([-30,-42,-31,-33,-37,-30,-41+drift*.4,-34],[-1,-40,-8,-32,-17,-27,-25+drift*.4,-34],1.1,ink);
    line([-27,-41,-32,-32,-38,-30,-43+drift*.4,-31],[-3,-40,-10,-32,-22,-27,-29+drift*.4,-32],.57,sepia);
    // Old gold and pale celadon pin.
    c.save();c.translate(-11*turn,-75+turn);c.rotate(-.27*turn);
    const bar=28-9*turn;
    const metal=grad(0,-3,2,"#fff4b9","#c68c39","#674223");
    curve([-bar,-1,-14,-2,14,-2,bar,-1,bar+1,0,bar+1,1,bar,1,7,2,-7,2,-bar,1],null,metal,1.2);
    for(const s of [-1,1]){
      oval(s*bar,0,2.1,2.1,metal,.9);
      oval(s*bar-.6,-.7,.8,.68,"#ffeea4");
      oval(s*(bar-4),0,1.3,1.7,metal,.8);
    }
    c.translate(7*turn,0);
    for(const s of [-1,1]){
      c.save();c.scale(s,1);
      curve([3,0,6,-7,11,-5,10,-8,16,-9,16,-4,18,-6,20,-1,12,5,3,0], null,metal,.86,sepia);
      line([10,-5,14,-9,15,-4,12,-4],null,.77,"#fff0bb");
      oval(17,.1,1.5,1.55,metal,.6);
      c.restore();
      oval(10*s,-1,6.8,3.3,metal,1,ink,-s*.4);
      oval(9*s,-1.4,5.3,2.35,grad(0,-5,2,"#fffbe1","#a2c7ae","#3f665f"),.7,sepia,-s*.45);
      oval(10*s,-2.4,1.6,.7,"#fff8d9");
    }
    const jade=halo(-1,-2,7,"#faf6dc","#9ecabc","#3e6b5f");
    for(let n=0;n<5;n++){
      const a=n*2*Math.PI/5;
      oval(4*Math.sin(a),-4*Math.cos(a),2.5,2.8,metal,.7);
    }
    oval(0,-7.3,2.4,2.6,metal,.75);
    oval(0,-7.4,1.25,1.44,"#9ed8c0",.47);
    oval(0,0,5.2,5.2,jade,1,sepia);
    line([-4,0,-4,-4,1,-5,3,-3],null,.82,"#fffae9");
    oval(0,0,2.7,2.7,metal,.68,sepia);
    oval(0,.2,1.65,1.7,"#2b6861");
    oval(-.6,-1,.92,1.2,"#fffae3");
    c.restore();
    c.restore();
  };
})();

