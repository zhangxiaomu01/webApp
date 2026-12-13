import { atmosphere, cloudNoise, cloudPass } from './sky'
import { towerField, billowField } from './towers'
import cloudAtlasURL from '../cloud-study/clouds.png'
import { waveField } from './waves'
import * as T from 'three'

const noise = `
float hash(vec2 p){
  vec3 p3=fract(p.xyx*.1031);
  p3+=dot(p3,p3.yzx+33.33);
  return fract((p3.x+p3.y)*p3.z);
}
float noise(vec2 p){
 vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),
            mix(hash(i+vec2(0,1)),hash(i+vec2(1)),f.x),f.y);
}`

export function makeSea(scene: T.Scene, renderer: T.WebGLRenderer) {
  const target = new T.WebGLRenderTarget(1, 1)
  const cloudTarget = new T.WebGLRenderTarget(1, 1, { depthBuffer: false })
  const mirror = new T.PerspectiveCamera()
  const flip = new T.Matrix4().makeScale(1, -1, 1)
  const atlas = new T.TextureLoader().load(cloudAtlasURL)
  atlas.premultiplyAlpha = true
  atlas.anisotropy = 4
  const uniforms = {
    cloudAtlas: { value: atlas },
    volume: { value: cloudNoise() },
    towers: { value: towerField() },
    billows: { value: billowField() },
    highDetail: { value: false },
    cloudMap: { value: cloudTarget.texture },
    sunUV: { value: new T.Vector2() },
    solarDirection: { value: new T.Vector3() },
    mirrored: { value: false },
    inverseProjection: { value: new T.Matrix4() },
    time: { value: 0 },
    cover: { value: 0 },
    rain: { value: 0 },
    gale: { value: 0 },
    swell: { value: 0 },
    coast: { value: new T.Vector2(2000, 1) },
    shelter: { value: new T.Vector3(2000, 0, 1) },
    cloudiness: { value: 0 },
    clock: { value: 0 },
    wind: { value: 1 },
    motion: { value: 1 },
    travel: { value: 0 },
    warmth: { value: 0 },
    night: { value: 0 },
    dawn: { value: 0 },
    horizon: { value: new T.Color() },
    reflection: { value: target.texture },
    resolution: { value: new T.Vector2() },
  }
  // The mirror camera flips both world Y and screen Y. Fold the lower
  // hemisphere upwards in the cloud pass, then reuse it in both views.
  const clouds = new T.Mesh(
    new T.PlaneGeometry(2, 2),
    new T.ShaderMaterial({
      uniforms,
      depthTest: false,
      depthWrite: false,
      vertexShader: `
      varying vec3 direction;
      uniform mat4 inverseProjection;
      void main(){
        gl_Position=vec4(position.xy,0.,1.);
        direction=(inverseProjection*gl_Position).xyz*mat3(viewMatrix);
      }`,
      fragmentShader: cloudPass,
    }),
  )
  clouds.frustumCulled = false
  const vertexShader = `
 varying vec3 pos;
 varying vec4 clip;
 void main(){
  pos=(modelMatrix*vec4(position,1.)).xyz;
  clip=projectionMatrix*viewMatrix*vec4(pos,1.);
  gl_Position=clip;
 }`
  const dome = new T.Mesh(
    new T.SphereGeometry(1350, 48, 32),
    new T.ShaderMaterial({
      uniforms,
      vertexShader,
      side: T.BackSide,
      depthWrite: false,
      fragmentShader: noise + atmosphere,
    }),
  )
  dome.renderOrder = -2
  scene.add(dome)
  // Concentrate the wave mesh near the camera, with longer cells at the horizon.
  function waveGrid(segments: number) {
    const grid = new T.PlaneGeometry(2, 2, segments, segments)
    const vertices = grid.getAttribute('position')
    const spread = (u: number) => u * (46 + 854 * u ** 4)
    for (let i = 0; i < vertices.count; i++)
      vertices.setXY(i, spread(vertices.getX(i)), spread(vertices.getY(i)))
    return grid
  }
  const grid = waveGrid(320)
  const lightGrid = waveGrid(112)
  const ocean = new T.Mesh(
    grid,
    new T.ShaderMaterial({
      side: T.DoubleSide,
      vertexShader: `
       varying vec3 pos;
       varying vec4 seaState;
       uniform float travel,time,swell,wind;
       uniform vec2 coast;
       uniform vec3 shelter;
       ${noise}
       ${waveField}
       void main(){
         pos=(modelMatrix*vec4(position,1.)).xyz;
         vec2 p=pos.xz+vec2(travel,0.);
         float rail=smoothstep(1.3,6.8,abs(pos.z));
         float shore=(1.-smoothstep(104.,133.,abs(pos.x-coast.x)/coast.y))*smoothstep(1.,5.,-pos.z)*(1.-smoothstep(98.,117.,-pos.z));
         shore=max(shore,1.-smoothstep(shelter.z,shelter.z+6.,length(pos.xz-shelter.xy)));
         float range=1.-smoothstep(72.,200.,length(pos.xz-cameraPosition.xz));
         float intensity=1.055*swell+.048*smoothstep(0.,1.12,wind);
         seaState=vec4(0.);
         if(rail*range*intensity>0.)seaState=waveAt(p)*rail*range*intensity*(1.-.95*shore);
         pos.y+=seaState.x;
         gl_Position=projectionMatrix*viewMatrix*vec4(pos,1.);
       }`,
      uniforms,
      fragmentShader: `
    varying vec3 pos;
    uniform vec2 resolution;
    uniform sampler2D reflection;
    uniform float clock,time,travel,warmth,night,wind,motion,swell,cover,rain;
    varying vec4 seaState;
    uniform vec3 horizon;
    ${noise}
    void main(){
       vec3 view=normalize(cameraPosition-pos);
       float distanceToEye=length(cameraPosition-pos);
       vec2 p=pos.xz+vec2(travel,0.);
       // A moving gust roughens only part of the surface. Wave crests lag the gust.
       vec2 along=vec2(.975,.222);
       vec2 across=vec2(-along.y,along.x);
       vec2 windPos=vec2(dot(p,along),dot(p,across));
       float patchNoise=noise((windPos+vec2(clock*2.2,0.))*vec2(.075,.145));
       float gust=smoothstep(.21,.82,patchNoise);
       // A second train of short, crossing ripples breaks up long bright lines.
       vec2 q=(windPos+vec2(clock*.83,0.))*vec2(.72,1.85);
       float a=noise(q)-.5;
       float b=noise(q*2.23+vec2(clock*.42,-clock*.18))-.5;
       float c=noise(q*vec2(4.,6.)+clock*.31)-.5;
       vec2 crossWind=mat2(.81,.59,-.59,.81)*windPos;
       float chop=noise((crossWind+vec2(clock*.61,0.))*vec2(1.52,.64)+a*.67)-.5;
       float force=min(1.75,wind)*(.32+.99*gust);
       float ripple=(a+.51*b+.24*c+.46*chop)*(.11+.79*force);
       float nearRail=abs(pos.z)-1.22;
       float wake=motion*exp(-abs(nearRail)*1.8)*smoothstep(-20.,-8.,pos.x)*(1.-smoothstep(12.,15.,pos.x));
       vec2 uv=gl_FragCoord.xy/resolution;
       uv.y=1.-uv.y;
       uv+=vec2(a*.006*(.12+force),ripple*(.016+.018*wake))*min(1.,42./distanceToEye);
       // Fine slopes catch light on the windward faces. Filter out texture
       // smaller than the pixel footprint before it reaches the horizon.
       float resolved=1.-smoothstep(.085,.48,length(fwidth(windPos)));
       vec2 detail=along*(chop+.49*b+.22*c)+across*(.63*a-.35*b);
       vec2 gradient=seaState.yz+detail*(.017+.105*swell)*force*resolved;
       vec3 normal=normalize(vec3(-gradient.x,1.,-gradient.y));
       vec2 tilt=(mat3(viewMatrix)*vec3(normal.x,0.,normal.z)).xy;
       uv+=vec2(tilt.x*.107,-tilt.y*.16+seaState.x*.082)*min(1.,50./distanceToEye);
       vec2 cell=p*3.35;
       vec2 id=floor(cell);
       float age=fract(time*1.83+hash(id));
       vec2 centre=.32+.36*vec2(hash(id+6.42),hash(id+22.37));
       float radius=length(fract(cell)-centre);
       float ring=(1.-smoothstep(.01,.08,abs(radius-.30*age)))*(1.-age);
       ring*=rain*(1.-smoothstep(9.,32.,distanceToEye))*step(.42,hash(id+12.3))*(1.-swell*.86);
       uv.y+=ring*.009;
       vec3 refl=texture2D(reflection,clamp(uv,.001,.999)).rgb;
       vec3 deep=mix(vec3(.012,.42,.52),vec3(.105,.135,.29),warmth);
       deep=mix(deep,vec3(.006,.019,.068),night);
       deep=mix(deep,vec3(.012,.083,.126)*(1.-.81*night),cover);
       float weight=clamp(.97-view.y*.78,.30,.97);
       vec3 color=mix(deep,refl,weight);
       float slope=clamp(dot(normal,normalize(vec3(.8,.46,.19))),0.,1.);
       vec3 waveTone=deep*(.36+1.58*slope)+vec3(.012,.05,.068)*max(seaState.x,0.)*(1.-night);
       color=mix(color,waveTone,swell*(.71+.18*max(0.,normal.z)));
       color*=1.+swell*(.48*slope+.19*seaState.x-.21);
       color*=1.+.14*ripple-.038*force;
       float spark=smoothstep(.39,.61,ripple)*smoothstep(.16,.42,c+.18)*resolved;
       float foam=smoothstep(.39,.62,ripple+.48*wake)*wake;
       // Only steep, exposed peaks break. Anchor foam detail to the moving
       // front instead of the much faster wind that moves the surface grain.
       float froth=0.;
       if(seaState.w>.12 && seaState.x>.08){
         vec2 front=windPos+vec2(3.26*time,0.);
         float lace=noise(front*vec2(2.1,.87)+.28*chop);
         float edge=seaState.w+.14*seaState.x+.24*(lace-.5)+.085*b;
         float breaker=smoothstep(.31,.57,edge);
         float streak=smoothstep(.19,.44,edge)*smoothstep(.51,.86,lace+.18*c);
         froth=min(1.,breaker*(.57+.42*lace)+.49*streak)
            *smoothstep(.12,.26,seaState.w)*smoothstep(.08,.29,seaState.x);
       }
       color=mix(color,vec3(.83,.95,.99)*(1.-.83*night)*(1.-.45*cover),froth);
       color+=vec3(.98,1.,1.)*((spark+.57*foam)*(1.-.83*cover)*(1.-.68*swell)+ring*.19)*(1.-.86*night)*(1.-smoothstep(25.,83.,distanceToEye));
       color=mix(color,horizon,cover*.79*smoothstep(36.,168.,distanceToEye));
       gl_FragColor=vec4(mix(color,horizon,smoothstep(230.,700.,distanceToEye)),1.);
       #include <colorspace_fragment>
    }`,
    }),
  )
  ocean.rotation.x = -Math.PI / 2
  scene.add(ocean)
  const solarRay = new T.Vector3()
  mirror.matrixAutoUpdate = false
  function render(camera: T.PerspectiveCamera, quality: number, fullClouds: boolean) {
    renderer.getDrawingBufferSize(uniforms.resolution.value)
    const { x, y } = uniforms.resolution.value
    ocean.geometry = quality < 0.8 ? lightGrid : grid
    const scale = Math.min(0.8 * quality, 1440 / x)
    target.setSize(Math.ceil(x * scale), Math.ceil(y * scale))
    dome.position.copy(camera.position)
    ocean.position.set(camera.position.x, 0, camera.position.z)
    camera.updateMatrixWorld()
    const altitude = T.MathUtils.lerp(
      T.MathUtils.lerp(0.215, 0.125, uniforms.warmth.value),
      0.185,
      uniforms.night.value,
    )
    uniforms.solarDirection.value.set(-0.55, altitude, -1).normalize()
    if (uniforms.cloudiness.value > 0) {
      // The drawing buffer already reflects the quality setting. Scale once.
      const cloudScale = fullClouds ? 1 : Math.min(0.62, 1152 / x)
      uniforms.highDetail.value = fullClouds
      solarRay.copy(uniforms.solarDirection.value).transformDirection(camera.matrixWorldInverse)
      if (solarRay.z < -0.001) {
        solarRay.applyMatrix4(camera.projectionMatrix)
        uniforms.sunUV.value.set(0.5 + 0.5 * solarRay.x, 0.5 + 0.5 * solarRay.y)
      } else uniforms.sunUV.value.set(-1, -1)
      cloudTarget.setSize(Math.ceil(x * cloudScale), Math.ceil(y * cloudScale))
      uniforms.inverseProjection.value.copy(camera.projectionMatrixInverse)
      renderer.setRenderTarget(cloudTarget)
      renderer.render(clouds, camera)
    }
    mirror.projectionMatrix.copy(camera.projectionMatrix)
    mirror.matrix.multiplyMatrices(flip, camera.matrixWorld).multiply(flip)
    mirror.matrixWorldNeedsUpdate = true
    ocean.visible = false
    dome.position.y = -camera.position.y
    uniforms.mirrored.value = true
    renderer.setRenderTarget(target)
    renderer.render(scene, mirror)
    renderer.setRenderTarget(null)
    dome.position.y = camera.position.y
    uniforms.mirrored.value = false
    ocean.visible = true
    renderer.render(scene, camera)
  }
  return { uniforms, render, cloudTarget, ocean }
}
