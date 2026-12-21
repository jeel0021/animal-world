shader_type sky;
uniform float cover=.16;
uniform vec2 drift=vec2(0.);
uniform sampler2D clouds:repeat_enable,filter_linear_mipmap;
uniform vec3 sun_dir = vec3(.6,.7,.35);
uniform float daylight = 1.;
uniform float twilight = 0.;
float random_cell(vec3 p) {
 p=fract(p*vec3(.1031,.1030,.0973));
 p+=dot(p,p.yzx+33.33);
 return fract((p.x+p.y)*p.z);
}
void sky(){
 vec3 d=EYEDIR;
 float h=max(d.y,0.);
 vec3 top=mix(vec3(.003,.007,.026),vec3(.105,.33,.63),daylight);
 vec3 rim=mix(vec3(.033,.069,.136),vec3(.72,.84,.93),daylight);
 float facing=dot(d,sun_dir);
 rim=mix(rim,vec3(1.52,.40,.105),twilight*(.42+.58*max(facing,0.)));
 vec3 col=mix(rim,top,pow(h,.48));
 vec3 grid=d*215.;
 float stars=step(.989,random_cell(floor(grid)))*(1.-smoothstep(.055,.24,length(fract(grid)-.5)));
 col+=stars*vec3(2.,2.2,2.7)*(1.-daylight)*smoothstep(.02,.25,h);
 vec3 warm=mix(vec3(1.,.88,.64),vec3(1.,.36,.08),twilight);
 col+=warm*(7.*smoothstep(.99966,.99978,facing)+.63*pow(max(facing,0.),65.));
 col+=vec3(.61,.8,1.)*(2.6*smoothstep(.99953,.99967,-facing)+.09*pow(max(-facing,0.),90.));
 vec2 uv=d.xz/(h+.19)*.23+drift;
 float vapor=texture(clouds,uv).r*.74+texture(clouds,uv*2.4).r*.26;
 float cloud=smoothstep(.59-cover*.37,.83-cover*.29,vapor)*smoothstep(-.02,.16,h);
 vec3 haze=mix(vec3(.055,.085,.14),vec3(.9,.95,1.),daylight)*(1.-.55*cover);
 col=mix(col,haze,cloud);
 COLOR=mix(rim*.48,col,smoothstep(-.12,.0,d.y));
}
