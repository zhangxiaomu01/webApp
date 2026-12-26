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

export { precipitation } from './precipitation'
