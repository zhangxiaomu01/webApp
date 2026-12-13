uniform sampler2D normals,wakeMap;
uniform vec4 wakeUV;
uniform float time,clock,travel,swell;

// Both the displaced mesh and its reflections follow the same water currents.
vec4 sampleWake(vec2 local,vec2 p,float exposure){
  float side=abs(local.y);
  vec2 uv=vec2(local.x,side)*wakeUV.xy+wakeUV.zw;
  float fade=smoothstep(.01,.14,uv.x)*(1.-smoothstep(.90,.99,uv.x))
      *(1.-smoothstep(.79,.96,uv.y))*smoothstep(.75,1.65,side)*exposure;
  if(fade<=0.)return vec4(0.);

  // Use signed world positions: opposing banks, and even neighbouring crests,
  // meet different eddies. Keep the first metres at the nose undisturbed.
  float behind=WAKE_NOSE-local.x;
  float age=.62*smoothstep(1.,21.,behind)+.38*smoothstep(10.,44.,behind);
  vec2 current=p+vec2(.23*time+.15*clock,.08*time);
  float eddy=textureLod(normals,current/vec2(32.,18.),0.).a-.502;
  vec4 chop=textureLod(normals,(current+vec2(.21*time,.12*clock))/vec2(14.,11.)+.37,0.)-.502;
  float drift=2.55*eddy+.93*chop.a+.24*chop.b;
  uv.y+=wakeUV.y*age*(1.+.22*swell)*drift;

  // Break up older ridges in patches, without adding new sources behind the train.
  float patchiness=smoothstep(-.24,.23,chop.a-.48*eddy+.52*chop.b);
  fade*=mix(1.,.42+.71*patchiness,age);
  return (textureLod(wakeMap,uv,0.)-vec4(vec3(128./255.),0.))*fade;
}
