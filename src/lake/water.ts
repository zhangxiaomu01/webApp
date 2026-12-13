import * as T from 'three'
import { ground, meshData, shared, shore, type Paint } from './palette'

// The sand, incoming wash and retreating fringe use the same elevation.
// Keep the swash long along the beach and narrow across its slope.
const surf = `
 float level(vec2 p){
    float a=.88*p.y+.47*p.x;
    float t=breezeTime;
    float pulse=.5+.5*sin(p.x*.41+p.y*.33+t*.78);
    float chop=.048*sin(1.73*p.x+.65*p.y+2.85*t+.94*sin(a*1.2));
    return swell*pulse*chop+(.36+.64*min(1.,wind))*(.039*sin(1.58*t+.63*a+.41*sin(a*1.47))
          +.018*sin(2.6*t-.47*a)+.009*sin(3.6*t+.92*p.x+.75*p.y));
 }
`
export function banks(ink: Paint) {
  const positions: number[] = [],
    edge: number[] = [],
    indices: number[] = []
  // Sample both sides of the actual waterline at close intervals.
  const offsets = [
    -180,
    -98,
    -71,
    -52,
    -38,
    -27,
    -20,
    -16,
    -13,
    -11,
    -9,
    -8,
    -7,
    -6,
    -5,
    -4,
    -3,
    -2,
    -1.5,
    ...Array.from({ length: 51 }, (_, i) => -1.25 + 0.05 * i),
    2,
    3,
    5,
    8,
    13,
    20,
    28,
    37,
    41,
    ...Array.from({ length: 91 }, (_, i) => 43 + i * 0.44),
    90,
    110,
    145,
    220,
  ]
  const rows = [
    -175,
    -112,
    -76,
    -58,
    -45,
    ...Array.from({ length: 1131 }, (_, i) => i * 0.1 - 42),
    75,
    84,
    102,
    160,
  ]
  const n = offsets.length
  rows.forEach((d, j) => {
    offsets.forEach((offset, i) => {
      const x = shore(Math.max(-40, Math.min(d, 69))) + offset
      positions.push(x, ground(x, d), -d)
      edge.push(Math.min(2, ground(x, d)))
      const k = j * n + i
      if (j && i) indices.push(k - n - 1, k - n, k, k - n - 1, k, k - 1)
    })
  })
  const geometry = meshData({ position: [positions, 3], beach: [edge, 1] }, indices)
  const land = new T.Mesh(
    geometry,
    new T.ShaderMaterial({
      uniforms: ink,
      side: T.DoubleSide,
      vertexShader: `varying vec3 p;
  void main(){ p=position; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
      fragmentShader:
        shared +
        surf +
        `
  varying vec3 p;
  void main(){
   vec2 q=p.xz;
   float light=wash(q*1.15),dry=wash(q*7.);
   float grass=smoothstep(.086,.161,p.y+.09*(dry-.5)+.05*(light-.5));
   float wet=smoothstep(-.04,.125,p.y-.55*level(q)+.022*(dry-.5));
   vec3 sand=mix(vec3(.43,.396,.32),vec3(.754,.672,.454),wet);
   vec3 lawn=mix(vec3(.144,.637,.427),vec3(.648,.867,.517),smoothstep(.21,.79,light+.21*(dry-.5)));
   vec3 col=mix(sand,lawn,grass)*(.89+.22*dry);
   float path=abs(p.x-lane(-p.z))+.34*(dry-.5)+.21*(light-.5);
   float walk=(1.-smoothstep(.47,.84,path))*smoothstep(-.25,.4,-p.z)*(1.-smoothstep(21.,22.7,-p.z));
   col=mix(col,mix(vec3(.727,.561,.344),vec3(.972,.835,.558),light*.5+.5*dry),walk);
   float shadow=shadeAt(p);
   col=mix(col,col*vec3(.41,.56,.695)+vec3(.021,.027,.101),shadow);
   col=mix(col,vec3(.748,.848,.882),smoothstep(26.,143.,distance(cameraPosition,p))*.95);
   gl_FragColor=vec4(daylight(col*(1.-.115*rain),p)+paper(),1.);
  }`,
    }),
  )
  const mirror = new T.WebGLRenderTarget(1, 1, { depthBuffer: true })
  const lakeUniforms = {
    ...ink,
    mirror: { value: mirror.texture },
    resolution: { value: new T.Vector2() },
  }
  const lake = new T.Mesh(
    geometry,
    new T.ShaderMaterial({
      uniforms: lakeUniforms,
      side: T.DoubleSide,
      vertexShader:
        `uniform float breezeTime,wind,swell;` +
        surf +
        `
    attribute float beach;varying vec3 p;varying float depth;
    void main(){
      p=position;
      p.y=level(p.xz)*clamp(1.-max(0.,-beach)*1.25,0.,1.);
      depth=p.y-beach;
      gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
    }`,
      fragmentShader:
        shared +
        `
   // Expanding, broken rings in world space, filtered at grazing angles.
   float splash(vec2 uv,float t){
     vec2 id=floor(uv);
     float phase=noiseAt(id);
     float age=fract(t+phase);
     vec2 cell=id+floor(t+phase)*vec2(17.,41.);
     vec2 center=.29+.42*vec2(noiseAt(cell+7.),noiseAt(cell+23.));
     vec2 u=fract(uv)-center;
     float radius=length(u);
     float width=max(.016,.61*length(fwidth(uv)));
     float ring=1.-smoothstep(.0,width,abs(radius-(.157+.13*phase)*sqrt(age)));
     float activeDrop=smoothstep(.0,.16,rain-1.34*noiseAt(cell));
     float broken=smoothstep(.13,.65,noiseAt(uv*19.+phase));
     return activeDrop*ring*broken*(1.-age)*(1.-smoothstep(.046,.33,width));
   }
   uniform sampler2D mirror;
   uniform vec2 resolution;
   
   varying vec3 p;
   varying float depth;
   void main(){
    vec2 uv=gl_FragCoord.xy/resolution;
    vec2 q=p.xz;
    float d=distance(cameraPosition,p);
    float reach=smoothstep(8.,42.,d);
    float t=breezeTime;
    float patchiness=wash(q*vec2(.7,1.12)+vec2(t*.55,-t*.33));
    vec2 flow=q+vec2(.043,.097)*(patchiness-.5);
    float ripple=noiseAt(flow*vec2(1.65,9.2)+vec2(.51*t,1.76*t));
    float crossWave=noiseAt(flow*vec2(4.7,16.1)+vec2(-.86*t,2.55*t));
    float streak=noiseAt(flow*vec2(3.,32.)+vec2(t*.78,-t*2.46));
    float slope=(ripple-.5)*.94+(crossWave-.5)*.61+(streak-.5)*.37;
    float gust=smoothstep(.32,.73,wash(q*vec2(.11,.25)+clock*vec2(.2,.04)));
    float chop=swell*(.31+1.09*gust);
    slope*=(.48+.95*patchiness)*(.32+.68*min(1.,wind)+chop);
    float rings=0.;
    if(rain>.002){
      rings=splash(q*1.94,time*1.69)+splash(mat2(.8,.6,-.6,.8)*q*2.78+.35,time*2.45);
      slope+=rings*.98+rain*(streak-.5)*.46;
    }
    // Mirror camera shares the off-centre projection of the main camera.
    vec2 reflected=vec2(uv.x,1.-uv.y);
    reflected+=vec2((crossWave-.5)*.021+(.5-streak)*.015,.029*slope+.009*(patchiness-.5))*(1.-.68*reach)*(.35+.65*min(wind,1.)+.81*chop);

    vec3 sky=texture2D(mirror,reflected).rgb;
    vec3 blue=mix(vec3(.018,.315,.652),vec3(.159,.503,.731),reach);
    float shine=smoothstep(.43,.9,sky.r+.025*slope);
    vec3 col=mix(blue,sky*vec3(.78,.843,.93),.19+.6*shine+.15*reach);
    col=mix(col,sky*vec3(.226,.32,.58)+vec3(.0,.035,.285),1.-smoothstep(.10,.46,sky.b));
    col+=vec3(.064,.088,.11)*slope;
    col+=.12*smoothstep(.44,.68,slope)*smoothstep(.37,.63,patchiness);
    col*=1.-.34*shadeAt(p);
    // A translucent ochre shelf with separated white tongues along its edge.
    float margin=depth+.015*(ripple-.5)+.012*(crossWave-.5);
    float shelf=1.-smoothstep(-.02,.142,margin);
    col=mix(col,vec3(.54,.68,.68),.29*shelf);
    float lace=wash(q*vec2(3.2,2.3)+vec2(t*.47,t*.68));
    float rim=1.-smoothstep(.003,.017,abs(margin-.008));
    float trail=1.-smoothstep(.002,.012,abs(margin-.059+.063*(lace-.5)));
    float point=smoothstep(15.,24.,-p.z)*(1.-smoothstep(29.,37.,-p.z));
    float foam=rim*smoothstep(.31,.68,lace)+trail*smoothstep(.46,.7,lace);
    // A second broken crest rounds the tip of the spit beside the pier.
    float arc=abs(margin-.074-.041*sin(d*1.17-t*1.85)-.022*(lace-.5));
    foam+=point*(1.-smoothstep(.004,.021,arc))*(.4+.6*smoothstep(.26,.61,lace));
    col=mix(col,vec3(.59,.747,.91),point*.51*(1.-smoothstep(0.,.23,margin)));
    // Small rings break against the timber and the rocking yellow float.
    float radius=length((q-vec2(.02,-10.52))*vec2(.76,1.26));
    col=mix(col,vec3(.46,.637,.826),.56*(1.-smoothstep(.06,.53,radius)));
    float wave=fract(1.82*radius-t*.67+.12*ripple);
    float wake=(1.-smoothstep(.015,.13,abs(wave-.42)))*(1.-smoothstep(.35,1.18,radius))*smoothstep(.3,.61,ripple);
    col=mix(col,vec3(.899,.96,1.),clamp(.67*foam+.91*wake,0.,1.));
    vec3 dull=mix(vec3(.114,.242,.337),sky*vec3(.75,.84,.91),.5+.25*reach);
    col=mix(col,dull,cover*.9);
    col+=vec3(.22,.31,.37)*clamp(rings+.36*chop*smoothstep(.56,.95,slope),0.,1.);
    col+=cover*.37*clamp(foam+wake,0.,1.);
    gl_FragColor=vec4(col+paper(),1.);
   }`,
    }),
  )
  return { lake, land, mirror, lakeUniforms }
}
