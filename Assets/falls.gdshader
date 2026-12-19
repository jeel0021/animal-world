shader_type spatial;
render_mode cull_disabled,unshaded,depth_draw_never;
uniform sampler2D grain:repeat_enable;
varying vec3 p;
void vertex(){
 p=VERTEX;
 float f=smoothstep(.0,4.,-p.y);
 VERTEX.x+=sin(TIME*3.+p.x*6.+p.y)*(.045+.11*f);
 VERTEX.z+=.12*f*sin(TIME*3.7+p.x*7.+p.y);
}
void fragment(){
 float d=sqrt(max(.0,-p.y+.01));
 float t=TIME*.62;
 float n=texture(grain,vec2(p.x*.16,d*.22-t*.53)).r;
 float f=texture(grain,vec2(p.x*.63+n*.11,d*.51-t)).r;
 float a=texture(grain,vec2(p.x*.085,d*.18-t*.41)).r;
 float v=n*.44+f*.33+a*.23;
 ALBEDO=mix(vec3(.12,.22,.24),vec3(.96,.98,.96),smoothstep(.18,.74,v));
 float edge=1.-smoothstep(1.27,2.1,abs(p.x)+.46*(f-.5));
 float lace=texture(grain,vec2(p.x*1.9+n*.14,d*.31-t*.85)).r;
 ALPHA=edge*smoothstep(.14,.72,lace*.48+v*.52)*.85;
}
