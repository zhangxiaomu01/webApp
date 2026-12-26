varying vec3 pos;
varying vec2 exposure;
uniform float wind,rain;
uniform vec2 coast;
uniform vec3 shelter;
void main(){
  pos=(modelMatrix*vec4(position,1.)).xyz;
  vec2 p=pos.xz+vec2(travel,0.);
  float nearCoast=(1.-smoothstep(104.,133.,abs(pos.x-coast.x)/coast.y))*smoothstep(1.,5.,-pos.z)*(1.-smoothstep(98.,117.,-pos.z));
  float island=1.-smoothstep(shelter.z,shelter.z+6.,length(pos.xz-shelter.xy));
  float openWater=1.-.86*max(nearCoast,island);
  float rail=smoothstep(1.3,6.8,abs(pos.z));
  float range=1.-smoothstep(66.,180.,length(pos.xz-cameraPosition.xz));
  exposure=vec2(openWater,rail);
  // Long low swells only. All texture-scale relief lives in the normals.
  float w=sin(dot(p,vec2(.238,.054))+time*1.54);
  w+=.56*sin(dot(p,vec2(.347,.026))+time*1.85+2.2);
  w+=.33*sin(dot(p,vec2(.431,.172))+time*2.13+.63);
  pos.y+=w*range*rail*openWater*(.002+.006*min(wind,1.)+.048*swell);
  pos.y+=sampleWake(pos.xz,p,openWater).b*.105;
  gl_Position=projectionMatrix*viewMatrix*vec4(pos,1.);
}
