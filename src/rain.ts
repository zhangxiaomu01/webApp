import * as T from 'three'
import type { makeSea } from './sea'
import { windowGlass } from './model'

// The back faces of the actual panes carry the beads seen from a passenger seat.
export function wetWindows(cars: T.Group, uniforms: ReturnType<typeof makeSea>['uniforms']) {
  const material = new T.ShaderMaterial({
    uniforms,
    side: T.BackSide,
    transparent: true,
    depthWrite: false,
    vertexShader: `
      varying vec2 pane;
      void main(){
        pane=position.xy;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader: `
      varying vec2 pane;
      uniform float time,rain,night;
      float hash(vec2 p){return fract(sin(dot(p,vec2(42.1,143.7)))*1843.37);}
      float beads(vec2 p,float rate){
        vec2 id=floor(p);
        float r=hash(id);
        float t=fract(time*rate*(.45+.5*r)+hash(id+5.3));
        vec2 delta=fract(p)-vec2(.18+.64*r,.8-.6*t*t);
        delta.x+=.014*sin(32.*t+7.*r);
        delta.y*=.79-.25*t;
        float size=.018+.033*hash(id+.17);
        float light=1.-smoothstep(.1,.68,length(delta/size+vec2(.28,.31)));
        float rim=1.-smoothstep(.04,.36,abs(length(delta)/size-.89));
        return (light+.4*rim)*smoothstep(.0,.14,t)*(1.-smoothstep(.72,1.,t))*step(.36,r);
      }
      void main(){
        float a=beads(pane*5.,.58)+beads(pane*11.+.4,.3);
        gl_FragColor=vec4(.78,.9,1.,a*.58*rain*(1.-.4*night));
        #include <colorspace_fragment>
      }`,
  })
  const panes: T.Mesh[] = []
  cars.traverse((node) => {
    if (node instanceof T.Mesh && node.material === windowGlass) panes.push(node)
  })
  for (const pane of panes) {
    const film = new T.Mesh(pane.geometry, material)
    film.layers.set(1)
    film.renderOrder = 5
    pane.add(film)
  }
  return material
}

// Use a camera-centred volume of world-space streaks. The track moves along -X.
export function precipitation(scene: T.Scene, uniforms: ReturnType<typeof makeSea>['uniforms']) {
  const drops = 12500
  const data = new Float32Array(drops * 6)
  const ends = new Float32Array(drops * 2)
  for (let i = 0; i < drops; i++) {
    const seed = [Math.random(), Math.random(), Math.random()]
    data.set(seed, i * 6)
    data.set(seed, i * 6 + 3)
    ends[i * 2 + 1] = 1
  }
  const geometry = new T.BufferGeometry()
  geometry.setAttribute('position', new T.BufferAttribute(data, 3))
  geometry.setAttribute('tail', new T.BufferAttribute(ends, 1))
  const material = new T.ShaderMaterial({
    uniforms,
    transparent: true,
    depthWrite: false,
    vertexShader: `
    attribute float tail;
    uniform float time,travel,clock,wind,rain,motion;
    varying float opacity;
    varying vec3 world;
    void main(){
      float speed=13.+position.y*6.;
      vec3 size=vec3(48.,27.,48.);
      vec3 shift=vec3(travel+clock*3.8,time*speed,clock*.84);
      vec3 local=mod(position*size-shift-cameraPosition+size*.5,size)-size*.5;
      vec3 streak=vec3(7.*motion+wind*3.8,speed,wind*.84);
      world=cameraPosition+local+streak*tail*(.014+.012*position.z);
      float seed=fract(dot(position,vec3(17.5,33.1,83.2)));
      float density=smoothstep(seed-.09,seed+.1,rain)*smoothstep(.0,.1,rain);
      float fade=(1.-smoothstep(14.,23.,length(local)))*smoothstep(.45,2.7,length(local));
      opacity=fade*density*mix(.23,.4,rain)*(.8+.35*position.z)*(1.-tail*.89);
      gl_Position=projectionMatrix*viewMatrix*vec4(world,1.);
    }`,
    fragmentShader: `
    uniform float night;
    varying vec3 world;
    varying float opacity;
    void main(){
      if(world.y<0.|| (abs(world.x)<14.12 && abs(world.z)<1.53 && world.y<4.23))discard;
      gl_FragColor=vec4(vec3(.76,.88,1.)*(1.-night*.64),opacity);
      #include <colorspace_fragment>
    }`,
  })
  const rain = new T.LineSegments(geometry, material)
  rain.frustumCulled = false
  rain.renderOrder = 4
  // Don't render sky streaks twice in the water's reflection pass.
  rain.layers.set(1)
  scene.add(rain)
  return rain
}
