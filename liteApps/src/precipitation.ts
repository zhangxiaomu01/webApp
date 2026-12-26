import * as T from 'three'

// Use a camera-centred volume of world-space streaks. The track moves along -X.
export function precipitation(
  scene: T.Scene,
  uniforms: Record<string, T.IUniform>,
  shelter: 'train' | 'cottage' = 'train',
) {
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
    defines: shelter === 'cottage' ? { LAKE_RAIN: 1 } : {},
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
    uniform float night,wind;
    varying vec3 world;
    varying float opacity;
    void main(){
      #ifdef LAKE_RAIN
        // The overhang shelters the tea table and doors, including oblique rain.
        vec3 hit=world-vec3(.233,.0,.052)*wind*max(0.,3.13-world.y);
        if(world.y<0. || (world.y<3.13 && hit.x> -13.98 && hit.x< -4.16 && hit.z< -23.24 && hit.z> -33.34))discard;
      #else
      if(world.y<0.|| (abs(world.x)<14.12 && abs(world.z)<1.53 && world.y<4.23))discard;
      #endif
      gl_FragColor=vec4(vec3(.76,.88,1.)*(1.-night*.64),opacity);
      #include <colorspace_fragment>
    }`,
  })
  const rain = new T.LineSegments(geometry, material)
  rain.frustumCulled = false
  rain.renderOrder = 4
  // Don't render sky streaks twice in the water's reflection pass.
  rain.layers.set(shelter === 'train' ? 1 : 0)
  scene.add(rain)
  return rain
}
