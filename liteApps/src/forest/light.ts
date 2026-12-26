import { brushMap } from './brush'
import { surfaceMap } from './surface'
import { feltMap } from './felt'
import * as T from 'three'
import { rng, place, water } from './path'
import { gaps, lightProjection, openings } from './canopy'

function grain() {
  const n = 256,
    values = new Uint8Array(n * n),
    random = rng(940)
  for (let i = 0; i < values.length; i++) values[i] = random() * 255
  const tex = new T.DataTexture(values, n, n, T.RedFormat)
  tex.wrapS = tex.wrapT = T.RepeatWrapping
  tex.magFilter = T.LinearFilter
  tex.minFilter = T.LinearMipmapLinearFilter
  tex.generateMipmaps = true
  tex.needsUpdate = true
  return tex
}
// Seeded, tileable cultures. Red stores cavities, green the lower lip and blue the powdery rim.
function colonies() {
  const n = 1024,
    values = new Uint8Array(n * n * 4),
    random = rng(421)
  for (let i = 0; i < 178; i++) {
    const x = random() * n,
      z = random() * n,
      rad = 4 + random() ** 3 * 56
    for (let j = 0; j < 4; j++) {
      const u = x + (random() - 0.5) * rad * 4,
        v = z + (random() - 0.5) * rad * 5
      const w = rad * (j ? random() * 0.53 : 1),
        h = w * (0.9 + random() * 0.67)
      for (let a = Math.floor(-w * 1.5); a <= w * 1.5; a++)
        for (let b = Math.floor(-h * 1.5); b <= h * 1.5; b++) {
          const index = 4 * (((Math.floor(v + b) + n) % n) * n + ((Math.floor(u + a) + n) % n))
          const d = Math.hypot(a / w, b / h)
          const strength = (f: number) => Math.min(255, Math.max(0, f * 255))
          values[index] = Math.max(values[index], strength((0.96 - d) * 6))
          values[index + 1] = Math.max(
            values[index + 1],
            strength((1 - Math.abs(d - 0.99) * 6) * Math.max(0, -b / h)),
          )
          values[index + 2] = Math.max(values[index + 2], strength((1.4 - d) * 1.8))
        }
    }
  }
  const tex = new T.DataTexture(values, n, n)
  tex.anisotropy = 4
  tex.wrapS = tex.wrapT = T.RepeatWrapping
  tex.magFilter = T.LinearFilter
  tex.minFilter = T.LinearMipmapLinearFilter
  tex.generateMipmaps = true
  tex.needsUpdate = true
  return tex
}
// Shared by the opening corolla and the spores at their time of release.
const bend = `
vec3 stemWind(vec3 p,float f,float t){
 return f*vec3(sin(t*1.06+p.z*.8+p.x*.37)+.35*sin(p.y*1.6+t*1.8),0.,.57*cos(t*.91+p.x*.52));
}
`
export const bloomMotion = `
float cycle(float t,float phase){return mod(t+phase,5.8+.44*sin(phase*3.));}
vec3 sway(vec3 q,float t,float phase){
 float age=cycle(t,phase);
 float breath=smoothstep(3.18,4.22,age)-smoothstep(4.22,4.65,age);
 float recoil=smoothstep(4.27,4.58,age)-smoothstep(4.58,5.34,age);
 return vec3(.072*sin(t*1.39+q.z*.88)+.027*sin(t*2.43+q.x),
   .042*breath-.056*recoil,.047*cos(t*1.61+q.x));
}
`
export function lightKit() {
  const uniforms = {
    clock: { value: 0 },
    contacts: { value: Array.from({ length: 7 }, () => new T.Vector3()) },
    openings: { value: gaps() },
    blockers: { value: null as T.Texture | null },
    grain: { value: grain() },
    cultures: { value: colonies() },
    brush: { value: brushMap() },
    felt: { value: feltMap() },
    surface: { value: surfaceMap() },
    dusk: { value: 0 },
    pool: { value: new T.Vector3() },
    size: { value: 1 },
  }
  const common = `
 uniform float clock,dusk;
 uniform sampler2D grain,openings,blockers;
 ${lightProjection}
 float visibleSun(vec3 p, float lod){
   vec2 st=lightUV(p);
   vec2 depth=textureLod(blockers,st,lod).rg;
   float top=depth.r*10./max(depth.g,.001)-1.;
   float cover=depth.g*smoothstep(.07,.43,top-p.y);
   vec2 drift=vec2(sin(clock*.37+p.z*.32),cos(clock*.26+p.x*.39))*.0015;
   float mask=textureLod(openings,st+drift,lod*.41).r;
   return mask*(1.-.975*cover);
 }
 varying vec3 P;
 float nz(vec2 p){return texture2D(grain,(p+.5)/256.).r;}
 float patchLight(vec2 p){
  return smoothstep(.33,.76,.58*nz(p*.77)+.29*nz(p*3.2)+.13*nz(p*12.));
 }
 vec3 air(vec3 col,vec3 p){
   vec3 ray=p-cameraPosition;
   float dist=length(ray);
   vec3 dir=ray/max(dist,.01);
   // Integrate light in the air up to the first visible surface. Soft mip
   // filtering and staggered sample positions break up bands along the shaft.
   float stop=min(dist,14.);
   float jitter=texture2D(grain,gl_FragCoord.xy/256.).r;
   const int samples=22;
   float stepSize=stop/float(samples);
   float softness=2.25+smoothstep(.16,.64,stepSize);
   float shafts=0.;
   for(int i=0;i<samples;i++){
     float t=stepSize*(float(i)+.37+.24*jitter);
     vec3 q=cameraPosition+dir*t;
     shafts+=visibleSun(q,softness)*(1.-smoothstep(6.,9.,q.y))*(1.-.036*t);
   }
   shafts*=stepSize;
   float high=smoothstep(.1,.84,dir.y);
   // Blue recesses, turquoise gaps and warm slanting bands of sunlight.
   float haze=1.-exp(-.0058*dist*dist);
   float gap=nz(p.xz*.12);
   vec3 veil=mix(vec3(.205,.505,.601),vec3(.051,.127,.247),high);
   veil*=.79+.4*gap;
   veil=mix(veil,vec3(.055,.14,.295)*(.96+.26*gap-.52*high),dusk);
   float beam=1.-exp(-shafts*.55);
   vec3 light=mix(vec3(.31,.325,.226),vec3(.067,.12,.23),dusk)
      *(.83*beam+.11*smoothstep(.22,.41,beam)+.06*smoothstep(.46,.61,beam));
   return mix(col,veil,haze)+light;
 }
 `
  function paint(
    kind: 'ridge' | 'bloom' | 'bank' | 'solid' | 'cap' | 'water' | 'carapace' | 'jewel' | 'roost',
  ) {
    return new T.ShaderMaterial({
      uniforms,
      side: T.DoubleSide,
      defines: { [kind.toUpperCase()]: 1 },
      vertexShader: `
   uniform float clock;
   ${bend}
   #ifdef BLOOM
   attribute vec4 mouth;
   attribute vec2 vein;
   varying vec2 bract;
   ${bloomMotion}
   #endif
   varying vec3 P,N,L;
   varying vec4 ink;
   #ifdef CAP
     attribute vec4 color;
   #else
     attribute vec4 pigment;
     attribute float flex;
   #endif
   void main(){
    L=position;
    #ifdef CAP
     P=(instanceMatrix*vec4(position,1.)).xyz;
     N=mat3(instanceMatrix)*normal;
     ink=vec4(pow(max(color.rgb,vec3(0.)),vec3(.4545))*instanceColor,0.);
     ink.a=smoothstep(.62,.81,L.y)*(1.-smoothstep(.83,.897,L.y))*.91;
    #else
     P=position;N=normal;ink=pigment;
     #if defined(CARAPACE) || defined(JEWEL)
       P=(modelMatrix*vec4(position,1.)).xyz;
       N=mat3(modelMatrix)*normal;
     #endif
     #ifdef BLOOM
       bract=vein;
       float age=cycle(clock,mouth.w);
       float inhale=smoothstep(3.18,4.22,age)-smoothstep(4.22,4.54,age);
       float exhale=smoothstep(4.27,4.52,age)-smoothstep(4.52,5.49,age);
       P.xz+=(position.xz-mouth.xz)*(-.23*inhale+.13*exhale)*flex;
       P.y+=bract.x*bract.x*(.068*inhale-.063*exhale);
       P+=sway(mouth.xyz,clock,mouth.w)*flex;
       ink.a+=flex*(.13*inhale+.29*exhale);
     #else
     P+=stemWind(P,flex,clock);
     #endif
    #endif
    gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);
   }`,
      fragmentShader:
        common +
        `
   varying vec3 N,L;
   varying vec4 ink;
   uniform vec3 pool;
   #ifdef ROOST
    uniform vec3 contacts[7];
   #endif
   uniform sampler2D cultures, felt, surface, brush;
   #ifdef BLOOM
    varying vec2 bract;
   #endif
   void main(){
    vec3 v=normalize(cameraPosition-P);
    vec3 n=normalize(N);
    if(dot(n,v)<0.)n=-n;
    // Rest coordinates keep the material attached to swaying stems.
    #if defined(SOLID) || defined(BLOOM)
     vec3 Q=L;
    #else
     vec3 Q=P;
    #endif
    vec2 uv=Q.xz+Q.y*vec2(.583,-.793);
    float facing=abs(dot(n,v));
    float grainFine=nz(uv*95.);
    float mottled=nz(uv*5.)*.42+nz(uv*22.)*.34+grainFine*.24;
    vec2 canopy=lightUV(P)*48.;
    float direct=visibleSun(P,1.57);
    float sun=.21*patchLight(canopy*.59)+direct*(.79+.59*patchLight(canopy*1.66));
    vec3 wt=n*n; wt*=wt; wt/=max(.01,wt.x+wt.y+wt.z);
    float nearby=1.-smoothstep(2.7,9.8,length(P-cameraPosition));
    float patina=1.;
    float edgeLight=0.;
    #if defined(SOLID) || defined(CAP) || defined(RIDGE) || defined(BANK)
     // Tri-planar relief in metres. Use undisturbed normals for the projection
     // weights so the fine grain cannot feed back into its own mip selection.
     vec3 st=Q+.083*vec3(nz(Q.zy*1.78),nz(Q.xz*1.46),nz(Q.xy*2.06));
     #if defined(SOLID) || defined(CAP)
      st*=vec3(.61,.398,.61);
      float strength=nearby*(.87-.43*ink.a);
     #else
      st*=.52;
      float strength=nearby*.74;
     #endif
     vec4 xy=texture2D(surface,st.xy);
     vec4 xz=texture2D(surface,st.xz);
     vec4 zy=texture2D(surface,st.zy);
     vec4 skin=xy*wt.z+xz*wt.y+zy*wt.x;
     vec3 grad=vec3(xy.gb,0.)*wt.z+vec3(xz.g,0.,xz.b)*wt.y+vec3(0.,zy.b,zy.g)*wt.x;
     grad-=.502*(1.-wt);
     n=normalize(n+strength*.115*(grad-n*dot(n,grad)));
     patina+=strength*(skin.r-.492)*.155;
     edgeLight=strength*skin.a;
    #endif
    float fire=ink.a;
    vec3 base=ink.rgb;
    float rim=pow(max(0.,1.-abs(dot(n,v))),3.);
    float key=max(0.,dot(n,normalize(vec3(-.46,1.,.29))));
    float slope=max(n.y,0.);
    vec3 c;
    #if defined(CARAPACE) || defined(JEWEL)
     // Two-tone armour plates with a dark edge, blue highlight and warm reflected ground.
     float facet=smoothstep(.39,.46,key+.12*n.y+.055*mottled);
     c=base*(.41+.38*facet+.14*slope+.085*sun)*vec3(.84,.97,1.);
     c*=.86+.21*mottled;
     c+=.02*rim*vec3(.72,.85,.96);
     c+=vec3(.08,.126,.14)*smoothstep(.92,.969,dot(n,normalize(v+vec3(-.6,1.,.18))))*facet;
     c*=1.-.84*smoothstep(.53,.93,rim);
     c*=mix(vec3(1.),vec3(.58,.7,.84),dusk);
     c=mix(c,base,fire*.38);
     #ifdef JEWEL
       c+=base*(.16+.24*direct)*(.9-.5*dusk);
       c+=vec3(.16,.23,.25)*rim*(1.-.52*dusk);
     #else
       c=mix(c,vec3(.086,.147,.167),.38);
     #endif
    #else
     #ifdef CAP
       base=mix(vec3(.275,.162,.278),vec3(.98,.574,.27),smoothstep(.36,.72,L.y));
       base*=.67+.44*dot(ink.rgb,vec3(.26,.57,.17));
       base=mix(base,vec3(1.,.855,.59),.75*ink.a);
       fire*=.17;
     #endif
     // Broad marks lie across the ground and follow the grain up the trunks.
     vec3 bend=Q+.105*vec3(nz(Q.zy*1.6),nz(Q.xz*1.7),nz(Q.xy*1.3));
     vec3 daub=texture2D(brush,bend.yz*vec2(.39,.58)).rgb*wt.x
              +texture2D(brush,bend.xz*.49).rgb*wt.y
              +texture2D(brush,bend.yx*vec2(.39,.58)).rgb*wt.z;
     vec2 warp=vec2(nz(uv*3.1),nz(uv*5.4+.4))-.5;
     vec2 jitter=.052*warp+.005*(mottled-.5);
     vec3 pore=texture2D(cultures,(Q.xy+jitter)*.244).rgb*wt.z
              +texture2D(cultures,(Q.zy+jitter)*.244).rgb*wt.x
              +texture2D(cultures,(Q.xz+jitter)*.315).rgb*wt.y;
     float strokes=daub.r+.23*daub.g;
     float cloud=nz(uv*1.25)*.62+mottled*.17+strokes*.21;
     float crust=smoothstep(.556,.61,cloud+.17*slope-.1+.1*pore.b);
     float pits=smoothstep(.33,.68,pore.r)*smoothstep(.38,.51,cloud)*(1.-.82*slope);
     vec3 powder=mix(vec3(.135,.461,.478),vec3(.592,.76,.567),slope);
     #ifndef BLOOM
      float growth=crust*(1.-smoothstep(.0,.24,fire))*(1.-smoothstep(.02,.205,base.r-base.b));
      base=mix(base,base*.45+powder*.51,growth);
     #endif
     #ifdef BANK
      float fuzz=smoothstep(.33,.73,.58*nz(uv*2.7)+.23*strokes+.19*grainFine);
      base=mix(base,base*vec3(.64,.82,.85)+.082*powder,fuzz)*(.85+.14*fuzz);
      // Threadlike mycelium remains visible in the gaps between the cushion meshes.
      vec2 weave=P.xz+warp*.064+vec2(.19*nz(uv*2.6),.15*nz(uv*1.75));
      float seam=abs(nz(weave*4.)+.19*nz(weave*13.)-.586);
      float filaments=1.-smoothstep(.01,.015+max(.027,fwidth(seam)),seam);
      base+=vec3(.164,.198,.184)*filaments*fuzz*(1.-smoothstep(3.,8.,length(cameraPosition-P)));
     #endif
     #if defined(BANK) || defined(RIDGE) || defined(ROOST)
       // World projection keeps the pile continuous over tile edges and steep bark.
       vec3 coord=P+.053*vec3(nz(P.xz*2.1),nz(P.xy*2.6),nz(P.zy*2.3));
       vec4 detail=texture2D(felt,coord.xz*.53)*wt.y
                  +texture2D(felt,coord.zy*.53)*wt.x
                  +texture2D(felt,coord.xy*.53)*wt.z;

       float colony=smoothstep(.27,.68,nz(P.xz*1.6)+.2*(cloud-.5));
       float relief=(detail.a-.502)*.32+.19*detail.g+.2*detail.b;
       base*=1.+nearby*(relief-.04);
       base+=nearby*(vec3(.31,.335,.205)*detail.r*(.19+.82*colony)+vec3(.25,.185,.095)*detail.b);
     #endif
     // Separate the shadow, half-tone and sunlit shapes. Only their borders
     // pick up the rough brush marks, keeping the larger silhouettes legible.
     float tooth=.087*(strokes-.53)+.035*(mottled-.5);
     float value=.71*key+.19*n.y+.12*patchLight(canopy*.59)+tooth;
     float mid=smoothstep(.166,.287,value);
     float top=smoothstep(.71,.825,value);
     float poolLight=direct*(.68+.32*key)+tooth;
     float poolEdge=smoothstep(.23,.31,poolLight);
     float lit=.69*poolEdge+.31*smoothstep(.53,.59,poolLight);
     vec3 shadow=base*vec3(.194,.299,.424)+vec3(.029,.041,.095);
     vec3 halfTone=base*vec3(.434,.687,.781)+vec3(.009,.03,.055);
     vec3 sky=base*vec3(.696,.833,.755)+vec3(.025,.032,.052);
     c=mix(mix(shadow,halfTone,mid),sky,top);
     c*=.89+.17*value+.16*strokes+.06*(mottled-.5);
     // Let the lower forest stay in shade between the warm pools.
     #if defined(RIDGE) || defined(BANK)
       c*=vec3(.74,.79,.85)+.14*patchLight(canopy*1.12);
     #endif
     vec3 sunny=c*vec3(1.06,.91,.73)+vec3(.403,.285,.164);
     c=mix(c,sunny,lit);
     c*=patina*(1.-.5*smoothstep(3.2,9.,P.y));
     #ifndef BLOOM
      c=mix(c,c*vec3(.53,.61,.75),pits*(1.-.85*fire));
      c+=vec3(.12,.21,.18)*pore.g*(.43+mid*.51);
      c+=vec3(.096,.124,.07)*nearby*(daub.b*(.38+top+.56*lit)+.2*edgeLight);
     #endif
     // Narrow indigo edges on the shade side, sun-coloured broken rim on top.
     float brushEdge=clamp(.11+.72*fwidth(facing),.13,.37);
     float line=1.-smoothstep(.45*brushEdge,brushEdge,facing);
     float gleam=(1.-smoothstep(.14,.34,facing))*(.27+.73*strokes)*mid;
     c+=mix(vec3(.16,.26,.21),vec3(.39,.32,.15),lit)*gleam;
     c=mix(c,vec3(.043,.077,.166),line*(.78-.55*top)*nearby);
     c*=mix(vec3(1.),vec3(.44,.53,.79),dusk);
     c=mix(c,ink.rgb*(1.04+.038*sin(clock*1.5+P.x*.85+P.z*.56))+.08*rim,clamp(fire*1.13,0.,1.));
    #endif
    #ifdef BLOOM
     float t=bract.x,s=bract.y;
     float margin=pow(abs(s),7.);
     float gill=pow(.5+.5*cos(s*22.+1.2*sin(t*6.+s*2.)),4.);
     float flecks=smoothstep(.77,.93,nz(bract*vec2(27.,12.)))*smoothstep(.3,.81,t);
     c=mix(c,base*vec3(1.04,.89,.85),.48*smoothstep(.0,.35,t));
     c*=1.+smoothstep(.0,.26,t)*(.12*gill-.08+.15*margin-.28*flecks);
     c+=vec3(.28,.16,.08)*smoothstep(.02,.42,t)*(margin+.71*flecks+.48*pow(1.-abs(s),13.));
    #endif
    #ifdef WATER
     vec2 w=P.xz;
     // Short, broken streaks lie across the pool. Their bends and glints
     // travel at different speeds, independently of the local drop rings.
     float sway=nz(w*1.75+clock*vec2(.14,.21));
     vec2 stream=vec2(dot(w,vec2(.46,-.89))+.23*sway,dot(w,vec2(.89,.46))+.145*sway);
     float u=nz(stream*vec2(2.7,12.)+vec2(.17,-.72)*clock);
     float wave=nz(stream*vec2(1.65,4.7)+vec2(-.11,.36)*clock)-.5;
     float rings=0.;
     for(int i=0;i<4;i++){
       float age=fract(clock*.32+float(i)*.27);
       float d=length(w-pool.xz-vec2(cos(float(i)*2.)*2.4,sin(float(i)*2.)*3.2));
       rings+=(1.-smoothstep(.004,.032+fwidth(d),abs(d-age*1.25)))*(1.-age)*smoothstep(.24,.54,u);
     }
     float reflection=smoothstep(.4,.5,u+.42*wave);
     c=mix(vec3(.046,.215,.32),vec3(.096,.455,.54),.34*reflection+.64*pow(1.-v.y,2.));
     c+=vec3(.14,.29,.245)*smoothstep(.19,.34,sun+.33*wave+.145*(u-.5));
     c+=vec3(.57,.72,.55)*(.73*rings+.72*smoothstep(.824,.876,u+.17*wave));
     c*=mix(vec3(1.),vec3(.32,.45,.74),dusk);
    #endif
    #ifdef ROOST
     // Small local contact shadows follow the moving beetles on the log.
     for(int i=0;i<7;i++) {
       vec3 delta=P-contacts[i];
       c*=.43+.57*smoothstep(.001,.033,dot(delta,delta));
     }
    #endif
    // Compress the brightest patches as a group to preserve the colour of the felt.
    float peak=max(c.r,max(c.g,c.b));
    float over=max(0.,peak-.79);
    c*=(peak-over+over/(1.+over*4.7))/max(.0001,peak);
    vec3 outColor=air(c,P);
    outColor+=.019*(texture2D(grain,gl_FragCoord.xy/256.).r-.5);
    gl_FragColor=vec4(outColor,1.);
   }`,
    })
  }
  const background = new T.ShaderMaterial({
    uniforms,
    side: T.BackSide,
    depthWrite: false,
    vertexShader: `varying vec3 P;
  void main(){
    P=position+cameraPosition;
    gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);
  }`,
    fragmentShader:
      common +
      `
  void main(){
    vec3 d=normalize(P-cameraPosition);
    float az=atan(d.z,d.x)*16.;
    float veil=smoothstep(.27,.75,nz(vec2(az*2.+d.y,1.))+nz(vec2(az*8.,d.y*5.))*.19);
    vec3 c=air(vec3(.14,.44,.47),P);
    c*=.92+.11*veil;
    gl_FragColor=vec4(c,1.);
  }`,
  })
  return { uniforms, paint, background }
}
export type LightKit = ReturnType<typeof lightKit>

// One point pass for fungal haloes and windblown spores.
export function pollen(scene: T.Scene, kit: LightKit, lights: number[]) {
  const data = new T.BufferGeometry()
  const p = [],
    color = [],
    attrs = []
  const rand = rng(6123)
  for (let i = 0; i < lights.length; i += 9) {
    p.push(...lights.slice(i, i + 3))
    color.push(...lights.slice(i + 3, i + 6))
    attrs.push(lights[i + 6], lights[i + 7], rand() * 60, lights[i + 8])
  }
  for (let i = 0; i < 690; i++) {
    const a = rand() * 6.283,
      r = 5 + rand() * 17
    p.push(Math.sin(a) * r, rand() * 9, Math.cos(a) * r)
    color.push(...(i % 4 ? [0.63, 1, 0.89] : [1, 0.85, 0.77]))
    attrs.push(0.047 + rand() ** 3 * 0.18, -1, rand() * 60, 0)
  }
  // Local eddies of spores in the shafts, a few warmer motes near the seed pods.
  for (const [d, side, r] of openings) {
    const q = place(d, side)
    for (let j = 0; j < 28; j++) {
      const y = rand() ** 1.6 * 3.65 + 0.24
      p.push(
        q.x + (rand() - 0.5) * r * 2.33 - y * 0.46,
        Math.max(q.y, water) + y,
        q.z + (rand() - 0.5) * r * 2.33 + y * 0.29,
      )
      color.push(...((d > 62 && d < 76) || rand() < 0.2 ? [1, 0.77, 0.48] : [0.62, 1, 0.93]))
      attrs.push(0.084 + rand() ** 2 * 0.27, -2, rand() * 60, 0)
    }
  }
  data.setAttribute('position', new T.Float32BufferAttribute(p, 3))
  data.setAttribute('tint', new T.Float32BufferAttribute(color, 3))
  data.setAttribute('info', new T.Float32BufferAttribute(attrs, 4))
  const mat = new T.ShaderMaterial({
    uniforms: kit.uniforms,
    transparent: true,
    depthWrite: false,
    blending: T.AdditiveBlending,
    vertexShader: `
 ${bend}
 attribute vec3 tint;
 attribute vec4 info;
 uniform float size,clock,dusk;
 varying vec4 C;
 varying float mote;
 void main(){
   vec3 p=position+stemWind(position,info.w,clock);
   mote=step(info.y,0.);
   float cluster=step(info.y,-1.5);
   float t=info.z+clock*(.32-.13*cluster);
   if(mote>.5){
    p+=vec3(.65*sin(t),.47*sin(t*1.6)+.43*cos(t),.79*cos(t*1.1));
   }
   vec4 eye=modelViewMatrix*vec4(p,1.);
   float d=-eye.z;
   float strength=mix(info.y,.46+.48*cluster,mote)*(.71+.29*sin(t*5.+p.y));
   C=vec4(tint,strength*(1.+.32*dusk)*smoothstep(.34,1.55,d)*(1.-smoothstep(7.,17.,d)));
   gl_Position=projectionMatrix*eye;
   gl_PointSize=clamp(size*info.x/max(d,.01),1.,size*.42);
 }`,
    fragmentShader: `varying vec4 C;varying float mote;
 void main(){
  float d=length(gl_PointCoord-.5)*2.;
  float a=pow(max(0.,1.-d),2.75);
  if(mote>.5){
    vec2 p=abs(gl_PointCoord-.5)*2.;
    float star=1.-smoothstep(.27,.39,sqrt(p.x*.54)+sqrt(p.y*.39));
    a=.31*a+1.12*(1.-smoothstep(.08,.144,d))+.64*star;
  }
  gl_FragColor=vec4(C.rgb,C.a*a);
 }`,
  })
  scene.add(new T.Points(data, mat))
}
