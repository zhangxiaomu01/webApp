import * as T from 'three'
import paintedLayers from '../cloud-study/painted.glsl?raw'

// Tileable, isotropic density noise. No colour, lighting or cloud silhouettes are baked in.
export function cloudNoise() {
  const size = 128
  const field = new Float32Array(size ** 3)
  let seed = 19537
  function random() {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0
    return seed / 4294967296 - 0.5
  }
  for (let cells = 6, gain = 0.58; cells <= 96; cells *= 2, gain *= 0.52) {
    const lattice = Float32Array.from({ length: cells ** 3 }, random)
    const axis = Array.from({ length: size }, (_, i) => {
      const v = (i * cells) / size,
        a = Math.floor(v),
        t = v - a
      return { a, b: (a + 1) % cells, f: t * t * (3 - 2 * t) }
    })
    let index = 0
    for (const z of axis) {
      for (const y of axis) {
        const a = (z.a * cells + y.a) * cells,
          b = (z.a * cells + y.b) * cells
        const c = (z.b * cells + y.a) * cells,
          d = (z.b * cells + y.b) * cells
        for (let i = 0; i < size; i++) {
          const x = axis[i]
          const ab =
            (lattice[a + x.a] * (1 - x.f) + lattice[a + x.b] * x.f) * (1 - y.f) +
            (lattice[b + x.a] * (1 - x.f) + lattice[b + x.b] * x.f) * y.f
          const cd =
            (lattice[c + x.a] * (1 - x.f) + lattice[c + x.b] * x.f) * (1 - y.f) +
            (lattice[d + x.a] * (1 - x.f) + lattice[d + x.b] * x.f) * y.f
          field[index++] += gain * (ab * (1 - z.f) + cd * z.f)
        }
      }
    }
  }
  const data = Uint8Array.from(field, (v) => Math.max(0, Math.min(255, (0.5 + v) * 255)))
  const tex = new T.Data3DTexture(data, size, size, size)
  tex.format = T.RedFormat
  tex.wrapS = tex.wrapT = tex.wrapR = T.RepeatWrapping
  tex.minFilter = tex.magFilter = T.LinearFilter
  tex.needsUpdate = true
  return tex
}

const common = `
  uniform float cloudiness,cover,gale,rain,clock,time,warmth,night,dawn;
  uniform highp sampler3D billows;
  float cell(vec3 p){return textureLod(billows,p,0.).r-.70;}
  uniform vec3 solarDirection;`

export const atmosphere =
  common +
  '\n#ifndef LAKE_SKY\n' +
  paintedLayers +
  '\n#endif\n' +
  `
  varying vec3 pos;
  varying vec4 clip;
  uniform vec3 horizon;
  uniform sampler2D cloudMap;
  uniform vec2 sunUV;
  uniform bool mirrored;

  vec3 skyColor(vec3 d, float h, float radius) {
    vec3 day=mix(vec3(.78,.96,1.),vec3(.035,.56,.87),1.-exp(-6.6*h));
    day=mix(day,vec3(.05,.255,.62),smoothstep(.12,.83,h));
    vec3 sunset=mix(vec3(1.,.68,.405),vec3(.265,.32,.62),smoothstep(.0,.53,h));
    sunset=mix(sunset,sunset*vec3(.94,1.04,1.22),dawn);
    vec3 dark=mix(vec3(.19,.29,.48),vec3(.025,.055,.16),smoothstep(0.,.6,h));
    vec3 air=mix(mix(day,sunset,warmth),dark,night);
    vec2 star=vec2(atan(d.x,-d.z),asin(h))*180.;
    air+=night*step(.992,hash(floor(star)))*(1.-smoothstep(.02,.21,length(fract(star)-.5)))*smoothstep(.08,.3,h);
    vec3 light=mix(vec3(1.,.98,.82),vec3(.83,.95,1.),night);
    air+=mix(vec3(.22,.18,.1),vec3(.57,.35,.16),warmth)*exp(-radius*6.)*(1.-.75*night);
    return mix(air,max(air,light),1.-smoothstep(.023,.026,radius));
  }

  uniform highp sampler3D volume;
  float detail(vec2 p,float y){return texture(volume,vec3(p.x,y,p.y)).r-.5;}
  // Cooler bounce light fills the core. Direct light warms the outer lobes,
  // and is most visible through a thin rim seen against the sun.
  vec3 cloudColor(vec3 shadow,vec3 sunlit,float light,float rim,float glow){
    float up=smoothstep(.02,1.15,light);
    float tones=.54*up+.26*smoothstep(.30,.43,light)+.20*smoothstep(.61,.82,light);
    vec3 halfTone=mix(shadow,sunlit,.48)+mix(vec3(.018,.043,.065),vec3(.092,.012,.015),warmth)
                                      *(1.-cover)*(1.-night);
    vec3 tint=mix(mix(shadow,halfTone,min(1.,tones*2.)),sunlit,max(0.,2.*tones-1.));
    vec3 edge=mix(vec3(1.,1.,.98),vec3(1.,.90,.61),warmth);
    return mix(tint,edge,rim*(.32+.65*glow)*(1.-cover)*(1.-night));
  }

  // Trace toward the solar disc through this frame's two extinction maps.
  // Only broken cover produces visible streaks. Fade the effect near the
  // viewport boundary, where part of the occlusion data would be missing.
  float shafts(vec2 uv,float h,float distanceToSun){
    float border=min(min(sunUV.x,1.-sunUV.x),min(sunUV.y,1.-sunUV.y));
    float fade=smoothstep(0.,.09,border)*smoothstep(.025,.11,distanceToSun)
        *(1.-smoothstep(.22,.62,distanceToSun))*smoothstep(.025,.1,h)
        *(1.-smoothstep(.13,.39,h))*smoothstep(.04,.23,cloudiness)
        *(1.-smoothstep(.56,.83,cloudiness))*(1.-night);
    if(fade<.001)return 0.;
    float blocked=0.;
    for(int i=0;i<18;i++){
      float t=(float(i)+.5)/18.;
      vec2 depth=textureLod(cloudMap,mix(uv,sunUV,.08+.88*t),0.).rb;
      blocked+=smoothstep(.12,.65,max(depth.x,depth.y));
    }
    blocked/=18.;
    return fade*smoothstep(.0,.17,blocked)*(1.-smoothstep(.17,.63,blocked));
  }

  // Only optical depth and incident light are integrated at reduced resolution.
  // Shape the edges and the bands of sunlight in the final sky pixels.
  vec3 shadeClouds(vec3 base,vec3 d,float h,vec2 uv){
    #ifdef LAKE_SKY
    // Only the ray-marched field supplies fair-weather silhouettes at the lake.
    float fair=1.-smoothstep(.26,.62,cloudiness);
    #else
    float painted=1.-smoothstep(.535,.82,cloudiness);
    if(painted>0.)base=paintSky(base,d,h,painted);
    #endif
    vec2 wind=clock*vec2(.98,.22);
    vec2 ray=d.xz/sqrt(h*h+.005);
    float glow=pow(max(0.,dot(d,solarDirection)),7.);
    float haze=1.-smoothstep(.025,.26,h);
    vec3 bright=mix(vec3(1.,.993,.937),vec3(1.,.76,.455),warmth);
    vec3 shade=mix(vec3(.405,.626,.849),vec3(.416,.365,.58),warmth);
    bright=mix(bright,vec3(.39,.52,.66),cover);
    shade=mix(shade,vec3(.10,.155,.245),cover);
    bright=mix(bright,vec3(.32,.39,.54)-vec3(.13,.15,.19)*cover,night);
    shade=mix(shade,vec3(.06,.10,.19)-vec3(.03,.04,.055)*cover,night);

    #ifndef LAKE_SKY
    // Long strokes of cirrus behind the cumulus.
    vec2 ci=ray+wind*.032;
    float arc=detail(ci*.074,.74+clock*.001);
    float veil=detail(ci*vec2(.072,.34)+.14*arc,.36+clock*.0015);
    float silk=smoothstep(.092-.24*cloudiness,.26-.2*cloudiness,.28*arc+.72*veil);
    base=mix(base,bright,silk*(.34+.43*cloudiness)*smoothstep(0.,.19,cloudiness));

    #endif
    // Sample the fine structure on a curved shell. Projecting it onto a
    // horizontal plane would stretch the edges into streaks near the horizon.
    vec3 p=d*(.29+.185/(.28+h))+clock*vec3(.00784,.0017,.00176);
    float lobes=texture(volume,p*4.1+.41).r-.5;
    float flecks=texture(volume,p*12.3+.058*lobes+.62).r-.5;
    float fringe=texture(volume,p*31.1+.073*flecks+.17).r-.5;
    float folds=cell(p*3.2+lobes*.10);
    float erosion=(.60*lobes+.43*folds+.46*flecks+.20*fringe)*(1.-.41*haze);
    vec4 body=texture2D(cloudMap,uv);
    // The blue and alpha channels hold the more distant volume.
    // Pale, cool shadows recede into the humid air above the horizon.
    float bankDensity=body.b+erosion*.60*min(1.,body.b*7.);
    float bankMask=mix(smoothstep(.12,.32,bankDensity),smoothstep(.025,.68,bankDensity),.29)
                   *smoothstep(.01,.20,cloudiness);
    float facing=body.a+erosion*.39;
    float trim=(1.-smoothstep(.22,.64,bankDensity))*smoothstep(.03,.17,h)
              *smoothstep(.04,.57,facing+.12*glow);
    vec3 distant=cloudColor(mix(shade,bright,.16),bright,facing,trim,glow);
    distant=mix(distant,mix(min(base,vec3(1.)),bright,.36),.065+.48*haze);
    float distanceToSun=length(d-solarDirection);
    float halo=exp(-distanceToSun*9.)*(1.-night)*(1.-cover);
    distant+=vec3(1.,.62,.24)*halo*(.045+trim*.21);
    base=mix(base,distant,bankMask*(1.-.80*cover));
    float density=body.r+erosion*.66*min(1.,body.r*8.);
    float edge=smoothstep(.23,.395,density);
    float alpha=mix(edge,smoothstep(.06,.64,density),.16+.29*cover);
    alpha*=smoothstep(0.,.19,cloudiness)*mix(smoothstep(.046,.18,h),1.,cover);
    #ifdef LAKE_SKY
      // Sunlight penetrates shallow banks. Preserve the cores and soften the fringe.
      alpha*=mix(1.,.24+.40*smoothstep(.15,.82,density),fair);
    #endif
    float light=body.g+.57*erosion;
    float rim=(1.-smoothstep(.33,.53,density))*smoothstep(.09,.59,light+.22*glow);
    vec3 tint=cloudColor(shade,bright,light,rim,glow);
    tint+=vec3(.067,.062,.041)*glow*(1.-night)*(1.-cover)*(1.-clamp(light,0.,1.));
    tint+=vec3(1.,.72,.36)*halo*(.05+.19*rim);
    tint=mix(tint,mix(bright,shade,.21+.34*cover),haze*.38);
    base=mix(base,tint,alpha);
    vec3 beam=mix(vec3(1.,.93,.75),vec3(1.,.69,.36),warmth);
    base+=beam*shafts(uv,h,distanceToSun)*(.084+.042*warmth)*(1.-.77*alpha);

    // Shallow broken bands race past the towers even in fair weather.
    // Shear in the wind direction gives the leading edges a tapered shape.
    vec2 nearUV=d.xz/(h+.135)+wind*.118;
    vec2 streakUV=vec2(dot(nearUV,vec2(.98,.22)),dot(nearUV,vec2(-.22,.98)));
    float bend=detail(streakUV*.14,.16+clock*.003);
    float tuft=detail(streakUV*vec2(.136,.39)+bend*.13,.54+clock*.004);
    float fluff=detail(streakUV*vec2(.43,.86),.67+clock*.005);
    float ribbon=.45*bend+.76*tuft+.21*fluff+.094*flecks;
    float sheet=smoothstep(.129-.055*cloudiness,.17-.055*cloudiness,ribbon);
    sheet*=smoothstep(.034,.135,h)*(1.-smoothstep(.42,.69,h));
    sheet*=smoothstep(.06,.26,cloudiness)*(1.-smoothstep(.55,.94,cloudiness));
    vec3 streamer=mix(shade,bright,.47+.51*smoothstep(.095,.185,ribbon+fluff*.16));
    #ifdef LAKE_SKY
      base=mix(base,streamer,sheet*(1.-fair)*(.48+.17*gale));
    #else
      base=mix(base,streamer,sheet*(1.-.63*painted)*(.73+.15*gale));
    #endif

    // Fast, low rain clouds have their own leading edges.
    if(cloudiness>.28){
      vec2 sc=ray+wind*.154;
      float shred=detail(sc*vec2(.117,.19),.72+clock*.006);
      shred+=.36*detail(sc*.54,.21+clock*.009)+.13*detail(sc*1.8,.63+clock*.012);
      float front=smoothstep(.26-.37*cloudiness,.39-.34*cloudiness,shred);
      vec3 low=mix(shade,bright,.09+.68*smoothstep(-.12,.31,shred));
      base=mix(base,low,front*smoothstep(.28,.92,cloudiness)*(.74+.22*gale)*smoothstep(.02,.13,h));
    }
    #ifdef LAKE_SKY
      // Let the veil of distant rain soften the line between peaks and cloud base.
      base=mix(base,vec3(.49,.59,.68),rain*.65*(1.-smoothstep(.04,.31,h)));
    #endif
    return mix(base,vec3(.68,.78,.84)*(1.-.7*night),rain*.23*(1.-smoothstep(.0,.23,h)));
  }

  void main(){
    vec3 d=normalize(pos-cameraPosition);
    float h=clamp(d.y,0.,1.);
    vec3 base=skyColor(d,h,length(d-solarDirection));
    #ifdef LAKE_SKY
      // Diffuse skylight beneath a continuous rain front, including gaps between puffs.
      base=mix(base,mix(vec3(.64,.75,.825),vec3(.24,.33,.445),smoothstep(.0,.57,h)),cover*.96);
    #endif
    if(cloudiness>0. && h>0.){
      vec2 uv=.5+.5*clip.xy/clip.w;
      if(mirrored)uv.y=1.-uv.y;
      base=shadeClouds(base,d,h,uv);
    }
    gl_FragColor=vec4(mix(horizon,sRGBTransferEOTF(vec4(base,1.)).rgb,smoothstep(0.,.075,h)),1.);
    #include <colorspace_fragment>
  }`

export const cloudPass =
  common +
  `
  uniform highp sampler3D volume;
  uniform highp sampler3D towers;
  uniform bool highDetail;
  varying vec3 direction;
  float density(vec3 p){return textureLod(volume,p,0.).r;}
  // Approximate direct transmission plus a wider, softer scattered component.
  float transmission(float depth){
    return .69*exp(-depth)+.31*exp(-.24*depth);
  }
  // A second depth integration for the distant cumulus towers. Sample around
  // the full horizon, with slow crosswind drift and rising turbulent lobes.
  vec2 bank(vec3 d,float h){
    if(h>.49 || cloudiness>.94)return vec2(0.);
    // The cloud base follows the prevailing wind. Moist air rises inside
    // each patch, with more shear near the top than at the base.
    float a=atan(d.x,-d.z)+clock*.0027;
    float convection=time*.0028+clock*.0024;
    vec3 q=vec3(sin(a),h,-cos(a));
    float lift=density(vec3(q.x,0.,q.z)*1.03+vec3(.32,convection,.09))-.5;
    float top=smoothstep(.07,.34,h);
    float rise=density(q*.86-vec3(0.,convection,0.))-.5;
    float shear=top*(.023+.055*gale+.073*lift);
    q.xz+=vec2(cos(a),sin(a))*shear;
    vec3 flow=q*1.87+vec3(.13,-convection*2.9,.4);
    float curl=density(flow+.26*rise)-.5;
    float roll=cell(flow*.87+curl*.079);
    float fray=density(flow*3.8+roll*.18-vec3(0.,convection*1.2,0.))-.5;
    float shape=.044*rise+.024*curl-.023*roll+.010*fray;
    float elevation=(h+.007+shape-.11*lift*top)/(.96+cloudiness*.28);
    vec2 uv=vec2((a+shear+.036*curl+.056*rise+.014*fray)/6.2831853,elevation*1.69765);
    float breakup=.137+.61*curl+.33*fray-.45*lift-.14*cloudiness;
    vec3 sun=solarDirection;
    float side=dot(sun.xz,vec2(-d.z,d.x));
    vec3 probe=vec3(.0046*side,.017+.014*sun.y,.026*dot(sun.xz,d.xz));
    float through=1.,lum=0.;
    int count=highDetail ? 44 : 30;
    for(int i=0;i<count;i++){
      float z=(float(i)+.5)/float(count);
      vec3 p=vec3(uv+vec2(.007+.014*rise,.078*curl)*(z-.45),z);
      float mass=textureLod(towers,p,0.).r;
      if(mass>.006){
        vec3 turbulence=flow*1.6+vec3(.063*z,convection,z*.68);
        float puff=cell(turbulence+.088*rise);
        float eddy=density(turbulence*1.71+.13*roll)-.5;
        float condensed=mass+.41*puff+.46*eddy-breakup;
        float depth=smoothstep(.065,.61,condensed)*smoothstep(0.,.19,mass)*32./float(count);
        if(depth<.0001)continue;
        float weight=through*(1.-exp(-depth));
        float nearSun=textureLod(towers,p+probe,0.).r;
        float optical=.71*nearSun+textureLod(towers,p+probe*2.4,0.).r
                       +.92*textureLod(towers,p+probe*4.8,0.).r+.64*textureLod(towers,p+probe*8.,0.).r;
        float direct=transmission(optical*1.62);
        float facing=mass-nearSun;
        float lit=.028+.77*direct+.46*facing+.31*h+.16*puff+.16*eddy;
        lum+=weight*clamp(lit,0.,1.);
        through-=weight;
        if(through<.008)break;
      }
    }
    return vec2((1.-through)*(1.-smoothstep(.68,.94,cloudiness)),lum/max(.01,1.-through));
  }
  float profile(float z){
    return .145*z*z+.15*(1.-smoothstep(0.,.14,z))+.19*smoothstep(.78,1.,z);
  }
  float towardSun(vec3 p,float z,vec3 delta,float threshold){
    float altitude=z+delta.y/(.68*.115);
    if(altitude>=1.)return 0.;
    return smoothstep(-.062,.10,density(p+delta)-threshold-profile(altitude));
  }
  void main(){
    vec3 d=normalize(direction);
    float h=abs(d.y);
    vec2 ray=d.xz/sqrt(h*h+.005);
    vec3 drift=clock*vec3(.00784,.0017,.00176);
    // Break the flat projected bases of the nearer cumulus and let their
    // fringes overtake the body. Use the same offsets for lighting samples.
    vec3 stream=vec3(ray.x,0.,ray.y)*.104+drift;
    float fold=density(stream*1.34+vec3(.17,-time*.004,.21))-.5;
    float swell=density(stream*.79+vec3(.41,time*.006,.36))-.5;
    drift+=vec3(.068*fold,.038*swell,.046*swell);
    // Leave holes in broken cloud before the dense rain front arrives.
    float threshold=.795-.43*cloudiness-.043*smoothstep(.26,.78,cloudiness)
       +.078*smoothstep(.26,.58,cloudiness)*(1.-smoothstep(.6,.85,cloudiness));
    vec3 probe=normalize(solarDirection+vec3(0.,.32,0.))*.016;
    float light=0.,height=0.,through=1.;
    // Accumulate transmittance and sun-facing gradients before applying the
    // edge threshold. Avoid screen-space dithering on moving silhouettes.
    int count=highDetail ? 64 : 44;
    for(int i=0;i<count;i++){
      float z=(float(i)+.5)/float(count);
      vec2 xz=ray*(.86+.9*z);
      vec3 p=vec3(xz.x,z*.68,xz.y)*.115+drift;
      p.xz+=vec2(.024+.034*gale+.051*fold,.028*swell)*z*z;
      float shape=density(p);
      float mass=shape-threshold-profile(z);
      if(mass>-.10){
        float puff=cell(p*2.76+vec3(0.,-clock*.004-time*.003,.47));
        mass+=puff*.111;
        float opacity=1.-exp(-smoothstep(-.076,.092,mass)*20./float(count));
        float weight=through*opacity;
        float optical=.77*towardSun(p,z,probe,threshold)
                     +1.1*towardSun(p,z,probe*2.45,threshold)
                     +.84*towardSun(p,z,probe*4.8,threshold);
        float diffuse=transmission(1.18*optical);
        float gradient=shape-density(p+probe*1.9);
        float lit=clamp(.035+.76*diffuse+.94*gradient+.24*z+.2*puff,0.,1.);
        light+=weight*lit;
        height+=weight*z;
        through*=1.-opacity;
        if(through<.008)break;
      }
    }
    float alpha=1.-through;
    float midLight=(light+.26*height)/max(alpha,.01)-.073;
    // Match the extinction used for sun shafts to the visible cloud layers.
    float rainFront=smoothstep(.535,.82,cloudiness);
    vec2 farCloud=vec2(0.);
    if(rainFront>0.)farCloud=bank(d,h);
    farCloud.x*=rainFront;
    #ifdef LAKE_SKY
      alpha*=mix(.56+.44*smoothstep(.12,.4,h),1.,rainFront);
    #else
      alpha*=mix(.23+.77*smoothstep(.15,.49,h),1.,rainFront);
    #endif
    gl_FragColor=vec4(alpha,midLight,farCloud);
  }`
