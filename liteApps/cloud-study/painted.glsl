uniform sampler2D cloudAtlas;

// Projection onto concentric cylindrical shells. Each row of the atlas is an
// independent formation. Longitude wraps in full turns, with no camera lock.
vec3 ribbonOfCloud(vec3 sky, vec3 d, float az, float alt, vec2 bounds, vec2 lat,
                   float turns, float phase, float opacity, float haze) {
  float v=(alt-lat.x)/(lat.y-lat.x);
  if(v<=0. || v>=1.)return sky;
  float u=fract((az+phase)*(turns/6.283185307));
  vec2 uv=vec2(u,1.-mix(bounds.y,bounds.x,v)/1024.);
  vec4 ink=textureLod(cloudAtlas,uv,0.);
  float alpha=clamp((ink.a-.015)/.97,0.,1.);
  if(alpha<.001)return sky;
  vec3 color=clamp(ink.rgb/max(ink.a,.01),0.,1.);
  float light=smoothstep(.48,1.,dot(color,vec3(.43,.46,.11)));
  float backlight=pow(max(0.,dot(solarDirection,d)),13.);
  vec3 sunny=mix(vec3(.42,.65,.85),vec3(1.,.995,.955),light);
  vec3 paint=mix(color,sunny,.46);
  vec3 dusk=mix(vec3(.40,.355,.59),vec3(1.,.775,.51),light);
  paint=mix(paint,dusk,warmth);
  paint=mix(paint,mix(vec3(.10,.155,.246),vec3(.26,.36,.52),light),night);
  paint=mix(paint,mix(vec3(.245,.374,.484),vec3(.68,.78,.85),light)*(1.-.67*night),cover*.79);
  paint+=vec3(.09,.068,.04)*backlight*(.28+light*.72)*(1.-night)*(1.-cover);
  alpha*=smoothstep(0.,.017,min(u,1.-u))*smoothstep(0.,.05,min(v,1.-v));
  float air=haze*(1.-smoothstep(.035,.28,alt));
  return mix(sky,paint,alpha*opacity*(1.-air));
}
vec3 paintSky(vec3 base,vec3 d,float h,float amount) {
  float alt=asin(h);
  float a=atan(d.x,-d.z);
  float open=amount*smoothstep(.01,.24,cloudiness);
  float broken=smoothstep(.28,.68,cloudiness);
  // High feathers, distant banks, then a closer and faster broken layer.
  base=ribbonOfCloud(base,d,a,alt,vec2(702.,1000.),vec2(.185,.523),3.,
                     .98+.0025*clock,open*(.35+.16*broken),.13);
  base=ribbonOfCloud(base,d,a,alt,vec2(0.,370.),vec2(.01,.285),4.,
                     1.418+.0034*clock,open*.99,.37);
  float middle=.42*broken;
  base=ribbonOfCloud(base,d,a,alt,vec2(377.,699.),vec2(.087,.293),5.,
                     .912+.0091*clock,open*middle,.19);
  if(broken>0.){
    base=ribbonOfCloud(base,d,a,alt,vec2(0.,370.),vec2(.125,.58),3.,
                       .99+.0062*clock,open*.74*broken,.23);
  }
  return base;
}
