// Wavelength in metres, bearing relative to the track, amplitude, initial phase.
// Closely spaced frequencies give moving sets of waves. Short waves have a
// wider directional spread so their crests break up across the swell.
type Wave = [number, number, number, number]
const swell: Wave[] = [
  [23.7, 9, 0.126, 1.82],
  [18.3, 24, 0.167, 5.24],
  [15.8, 16, 0.153, 2.18],
  [13.6, -8, 0.109, 4.36],
  [11.3, 30, 0.097, 0.53],
]
const windSea: Wave[] = [
  [10.1, 5, 0.154, 4.85],
  [8.8, 18, 0.137, 1.76],
  [7.65, -19, 0.105, 0.41],
  [6.93, 39, 0.084, 3.34],
  [5.79, 11, 0.076, 5.78],
  [5.04, -31, 0.056, 1.05],
  [4.48, 26, 0.048, 2.84],
  [3.67, -9, 0.035, 3.93],
  [2.94, 47, 0.024, 0.67],
]

// Bake the dispersion relation into the shader once. Wind changes the energy
// in each band, while the wave phases stay continuous even as the wind drops.
export function spectrum(waves: Wave[]) {
  return waves.map(([length, bearing, amp, phase]) => {
    const k = (2 * Math.PI) / length
    const angle = (bearing * Math.PI) / 180
    return {
      x: k * Math.cos(angle),
      z: k * Math.sin(angle),
      rate: Math.sqrt(9.81 * k),
      amp,
      phase,
    }
  })
}
export const bands = [spectrum(swell), spectrum(windSea)]
function bandGLSL(band: (typeof bands)[number]) {
  return band
    .map(
      ({ x, z, rate, amp, phase }) =>
        `component(p,vec2(${x.toFixed(8)},${z.toFixed(8)}),${rate.toFixed(6)},${amp},${phase})`,
    )
    .join('+\n')
}

export const waveField = `
  // Height, horizontal gradient and dimensionless crest steepness.
  vec4 component(vec2 p,vec2 k,float rate,float amplitude,float offset){
    float angle=dot(p,k)+time*rate+offset;
    float height=amplitude*sin(angle);
    return vec4(height,amplitude*k*cos(angle),length(k)*height);
  }
  vec4 waveAt(vec2 p){
    vec4 longWaves=${bandGLSL(bands[0])};
    vec4 shortWaves=${bandGLSL(bands[1])};
    // Energy envelopes drift near the group velocity of their own band.
    vec2 w=vec2(dot(p,vec2(.975,.222)),dot(p,vec2(-.222,.975)));
    float set=noise((w+vec2(2.48*time,0.))*vec2(.029,.041));
    float squall=noise((w+vec2(1.53*time,0.))*vec2(.062,.094)+17.3);
    vec4 sea=longWaves*mix(.49,1.45,smoothstep(.14,.87,set))
            +shortWaves*mix(.27,1.57,smoothstep(.15,.85,squall));
    // Round out the troughs and narrow the crests. Keep the derivative in
    // sync with the displacement so the reflections turn with the wave.
    float h=sea.x;
    sea.x+=.29*(h*h-.095);
    sea.yz*=1.+.58*h;
    return sea;
  }`
