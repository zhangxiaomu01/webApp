uniform sampler2D reflection;
uniform vec2 resolution;
uniform float wind,rain,cover,night,warmth;
uniform vec3 horizon,solarDirection;
varying vec3 pos;
varying vec2 exposure;
const vec2 along=vec2(.975,.222);
const vec2 across=vec2(-.222,.975);
vec4 field(vec2 uv){return texture2D(normals,uv)-.50196;}

// Two overlapping advection intervals. Reset a sample only at zero weight,
// and use the undistorted footprint so the reset doesn't flash a coarser mip.
vec4 flow(vec2 uv,vec2 velocity,float phase){
  vec2 d0=dFdx(uv),d1=dFdy(uv);
  vec2 t=fract(vec2(phase,phase+.5))-.5;
  vec4 a=textureGrad(normals,uv+velocity*t.x,d0,d1);
  vec4 b=textureGrad(normals,uv+velocity*t.y,d0,d1);
  float f=smoothstep(0.,.5,abs(t.x));
  // Close samples are correlated. Amplifying them with each crossfade
  // would make the whole surface pulse even under a constant breeze.
  float independent=smoothstep(.006,.067,length(velocity));
  return (mix(a,b,f)-.50196)*inversesqrt(1.-2.*independent*f*(1.-f));
}
vec3 hash3(vec2 p){
  vec3 q=fract(p.xyx*vec3(.1031,.103,.0973));
  q+=dot(q,q.yxz+33.33);
  return fract((q.xxy+q.yzz)*q.zyx);
}
float drops(vec2 p,float t){
  vec3 r=hash3(floor(p));
  float age=fract(t+r.z);
  vec3 drop=hash3(floor(p)+floor(t+r.z)*.173);
  vec2 center=.5+.32*(drop.xy-.5);
  float d=length(fract(p)-center)-.32*sqrt(age);
  return (1.-smoothstep(.008,.052,abs(d)))*smoothstep(0.,.08,age)*(1.-age)*step(.67,drop.z);
}
void main(){
  vec3 eye=cameraPosition-pos;
  float dist=length(eye);
  vec3 v=eye/dist;
  vec2 p=pos.xz+vec2(travel,0.);
  vec2 w=vec2(dot(p,along),dot(p,across));
  float reach=1.-smoothstep(55.,190.,dist);
  float breeze=smoothstep(0.,1.3,wind);
  float energy=(.58*breeze+.77*swell+.24*rain)*exposure.x;
  // The advected flow map turns and accelerates the small ripples locally.
  vec2 front=w+vec2(1.56*clock,0.);
  vec4 drift=field(front/vec2(102.,49.));
  vec4 curl=field((front+vec2(.17*clock,2.9*drift.a))/vec2(56.,23.)+.26);
  float gust=smoothstep(-.17,.26,drift.a+.47*curl.a+.15*drift.b);
  vec2 velocity=vec2(.14*drift.a+.049*curl.r,.18*drift.b+.065*curl.a);
  float phase=clock*.187+.55*drift.a;
  vec4 broad=field((w+vec2(1.04*time+.21*clock,0.))/vec2(48.,35.));
  vec2 adv=w+vec2(.43*time+.29*clock,0.);
  vec4 mid=flow(adv/vec2(15.7,12.)+.032*broad.ba,velocity,phase);
  vec2 crossing=mat2(.94,-.342,.342,.94)*w;
  vec4 fine=flow((crossing+vec2(.254*time+.145*clock,.024*time))/6.9+.017*mid.ba,
                 velocity*1.45,phase+.218);
  float ripples=energy*(.28+.91*gust);
  float fineWeight=1.-smoothstep(.08,.54,length(fwidth(w)));
  vec2 slope=broad.rg*(.029+energy*.20)+mid.rg*(.014+.43*ripples)
        +fine.rg*fineWeight*(.225*ripples+.13*rain);
  vec2 world=along*slope.x+across*slope.y*.68;
  // Travelling wavefronts distort the existing mirror, even after a stop.
  vec4 trail=sampleWake(pos.xz,p,exposure.x);
  world+=vec2(trail.r,sign(pos.z)*trail.g)*.94+fine.rg*trail.a*.28;
  vec2 tile=vec2(dot(world,vec2(viewMatrix[0].x,viewMatrix[2].x)),dot(world,v.xz));
  float ring=0.;
  if(rain>.002&&dist<46.){
    ring=rain*(1.-smoothstep(8.,40.,dist))*(drops(p*1.97,time*1.57)+.56*drops(p*3.17+1.7,time*2.07));
  }
  vec2 uv=gl_FragCoord.xy/resolution;
  uv.y=1.-uv.y;
  float reflectRange=min(1.,34./dist);
  vec2 bend=vec2(tile.x*.052,tile.y*.165+pos.y*.035+ring*.012);
  vec2 border=smoothstep(vec2(0.),vec2(.04,.075),min(uv,1.-uv));
  vec2 sampleUV=uv+bend*border*reflectRange*mix(.48,1.,exposure.y);
  vec2 radius=vec2(.0017,.005)*(.21*ripples+.8*swell*ripples+1.35*rain)*reflectRange;
  vec3 refl=texture2D(reflection,sampleUV).rgb*.54;
  refl+=.23*(texture2D(reflection,sampleUV+radius).rgb+texture2D(reflection,sampleUV-radius).rgb);
  vec3 deep=mix(vec3(.012,.386,.514),vec3(.116,.163,.308),warmth);
  deep=mix(deep,vec3(.006,.021,.067),night);
  deep=mix(deep,vec3(.015,.091,.15)*(1.-.79*night),cover);
  float sheen=clamp(.974-.80*v.y,.30,.97);
  float rough=clamp(.125*ripples+.19*rain+.085*swell,0.,.55)*reach;
  vec3 color=mix(deep,refl,sheen*(1.-rough));
  color*=1.+(.24*mid.r+.13*fine.r)*ripples-.057*ripples;
  // Broken, tapered highlights over the wind-facing ridges.
  float mark=.81*mid.r+.63*fine.b+.28*broad.a;
  float dash=smoothstep(.265,.43,mark)*smoothstep(-.07,.13,mid.a+fine.r*.38);
  float light=.33+.67*pow(max(0.,dot(-v.xz/max(.01,length(v.xz)),normalize(solarDirection.xz))),9.);
  float sparkle=dash*(.66*ripples+.35*trail.a)*light*fineWeight;
  vec3 white=mix(vec3(.90,.994,1.),vec3(1.,.68,.34),warmth);
  float ridge=smoothstep(.025,.154,trail.b+.11*trail.a);
  float broken=smoothstep(-.035,.32,mid.b+.84*fine.r+.65*broad.a);
  float glint=ridge*(.086+.52*broken)+.18*trail.a*broken;
  color*=1.+.91*trail.b-.59*abs(trail.g);
  color+=white*glint*(1.-.64*cover)*(1.-.84*night)*reach;
  color+=white*(sparkle*(1.-.91*cover)+ring*.19)*(1.-.9*night);
  color=mix(color,horizon,cover*.79*smoothstep(36.,168.,dist));
  gl_FragColor=vec4(mix(color,horizon,smoothstep(230.,700.,dist)),1.);
  #include <colorspace_fragment>
}
