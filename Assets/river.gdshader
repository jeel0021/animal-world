shader_type spatial;
render_mode specular_schlick_ggx;
uniform float current_time=0.;
uniform float rainfall=0.;
uniform bool planar=true;
uniform sampler2D flow:repeat_enable,filter_linear_mipmap;
uniform sampler2D reflected:filter_linear,repeat_disable;
varying vec3 p;
void vertex(){p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
 float t=current_time;
 vec2 q=p.xz;
 float a=texture(flow,q*vec2(.095,.19)-vec2(.015,.092)*t).r;
 float b=texture(flow,q*vec2(.24,.39)+vec2(.03,-.16)*t+a*.045).r;
 float c=texture(flow,q*.68-vec2(.029,.26)*t).r;
 vec2 ripple=vec2(a+b-1.,b+c-1.)*(1.+rainfall*.35);
 vec2 uv=vec2(SCREEN_UV.x,1.-SCREEN_UV.y)+ripple*vec2(.031,.088);
 vec3 mirror=planar ? texture(reflected,clamp(uv,.002,.998)).rgb : vec3(.105,.24,.28)+.035*ripple.y;
 float grazing=pow(1.-abs(dot(NORMAL,VIEW)),3.);
 float spray=1.-smoothstep(.22,1.6,length(vec2((abs(q.x-.4)-3.8)*.58,q.y+8.7))+.48*(a-.5));
 float foam=smoothstep(.41,.75,b*.63+a*.37)*spray;
 vec3 deep=vec3(.012,.075,.067)*(.68+.6*c);
 NORMAL=normalize(NORMAL+mat3(VIEW_MATRIX)*vec3(ripple.x,.0,ripple.y)*.24);
 ALBEDO=deep*.46;
 EMISSION=mix(deep*.6,mirror*.88,.25+.59*grazing)+vec3(.51,.63,.6)*foam;
 ROUGHNESS=.19+.16*foam;
 SPECULAR=.53;
}
