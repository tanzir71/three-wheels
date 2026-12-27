// Every surface in the game goes through light() and air(). That is the whole trick: one sun, one canopy map, one haze, for everything.
// Colours are display colours from start to end (no linear step, no float targets): cheap on small graphics chips and easy to paint by eye.
export const COMMON = /* glsl */`
precision highp float; precision highp sampler2DShadow;
uniform vec3 eye, sunDir, sunCol, skyCol, hazeNear, hazeFar; uniform vec2 res; uniform float T, solar, wet, haze, hazeLow, openCover, mirrored, mirrorY, dustiness;
uniform vec3 shift; uniform vec4 oth4[8]; uniform int nOth;   // shift: added to a place before it is looked up in any noise, so that nothing changes when the game moves you to the next map. oth4: x, z, turn and size of everything else that stands on the ground
uniform sampler2D noiseT, coverT; uniform sampler2DShadow sunT, carT; uniform mat4 sunM, carM, carInv; uniform vec3 coverBox;
#define sat(x) clamp(x, 0., 1.)
#define ss smoothstep
float N(vec2 p){ return textureLod(noiseT, p/256., 0.).r; }
float N2(vec2 p){ return N(p)*.62 + N(p*2.17 + 19.)*.38; }
float lum(vec3 c){ return dot(c, vec3(.3, .58, .12)); }
float bell(float x){ return exp(-x*x); }
vec3 honey(){ return sunCol; }

// how much canopy is overhead: the trees seen from above, blurred. Cheap, soft, and it gives every forest its dark floor and bright gaps
float cover(vec3 p, float up){
  vec2 q = (p.xz - coverBox.xy)/coverBox.z*.5 + .5; float f = 1. - ss(.40, .49, max(abs(q.x - .5), abs(q.y - .5)));
  float a = textureLod(coverT, q, 1.6).r*.38 + textureLod(coverT, q, 3.6).r*.62; return mix(openCover, a, f)*(1. - ss(2., 11., up));
}
// direct sun: one still shadow map for the place, one tiny live one for the tuktuk, and drifting gaps in the cloud
float beam(vec3 p){
  vec3 q = (sunM*vec4(p, 1.)).xyz*.5 + .5; q.z -= .0011; vec2 r = vec2(.00052, .00023); float k = texture(sunT, q)*.28;
  k += (texture(sunT, q + vec3(r, 0.)) + texture(sunT, q - vec3(r, 0.)) + texture(sunT, q + vec3(-r.y, r.x, 0.)) + texture(sunT, q + vec3(r.y, -r.x, 0.)))*.18;
  k = mix(k, .62 - .5*openCover, ss(.40, .49, max(abs(q.x - .5), abs(q.y - .5))));
  vec3 c = (carM*vec4(p, 1.)).xyz*.5 + .5; if(all(lessThan(abs(c - .5), vec3(.49)))){ c.z -= .004; k *= .25*(texture(carT, c + vec3(.0012, .0007, 0.)) + texture(carT, c - vec3(.0012, .0007, 0.)) + texture(carT, c + vec3(-.0007, .0012, 0.)) + texture(carT, c + vec3(.0007, -.0012, 0.))); }
  return k*solar*(.66 + .48*N((p.xz + shift.xz)*.045 + T*.02));
}
// the dark patch a vehicle leaves under itself, worked out from its shape instead of sampled
float contact(vec3 p){ vec3 q = (carInv*vec4(p, 1.)).xyz; vec2 d = max(abs(q.xz - vec2(0., -.05)) - vec2(.50, 1.05), 0.); float r = length(d); float c = 1. - .78*exp(-r*r*7.)*ss(.7, -.05, q.y);
  for(int i = 0; i < nOth; i++){ vec4 o = oth4[i]; vec2 e = p.xz - o.xy; float z = abs(o.w); if(dot(e, e) > z*z*9.) continue; float sn = sin(o.z), cs = cos(o.z); e = vec2(e.x*cs - e.y*sn, e.x*sn + e.y*cs); e = max(abs(e) - (o.w > 0. ? vec2(.42, .90)*z : vec2(.1)*z), 0.)/max(.35, z*.7); c *= 1. - .70*exp(-dot(e, e)*7.); } return c; }

vec3 light(vec3 c, vec3 p, vec3 n, float up, float ao, float leaf, out float b){
  float k = cover(p, up); b = beam(p); vec3 w = p + shift; float gap = N(w.xz*.11 + w.y*.06) - .5; vec3 v = normalize(p - eye);
  vec3 amb = skyCol*(1.10 - .74*k + .16*gap); amb.g *= 1. + .035*k; amb.b *= 1. + .05*k;            // shade leans green and blue
  float nl = dot(n, sunDir); vec3 lit = c*amb*(.70 + .30*n.y)*ao;
  lit += b*sunCol*(c*(leaf > 0. ? .35 + .65*sat(nl*.5 + .5) : sat(nl*1.15 + .08))*.86 + .018*ao);
  lit += b*leaf*c*vec3(.95, .86, .22)*(.16 + .95*pow(sat(dot(v, sunDir)), 3.));                          // light through the leaf
  return lit;
}
vec3 air(vec3 c, vec3 p){
  vec3 d = p - eye; float r = length(d); vec3 v = d/max(r, .01); float s = sat(dot(v, sunDir)); float drift = N2((p.xz + shift.xz)*.018 + vec2(T*.10, -T*.05));
  float low = exp(-max(0., p.y - mirrorY + .5)*.20)*hazeLow; float m = haze*(.72 + .56*drift) + low*(.0035 + .009*ss(.4, .8, drift));
  float a = 1. - exp(-max(0., r - 3.)*m); vec3 h = mix(hazeNear, hazeFar, ss(18., 190., r)); h += solar*sunCol*(pow(s, 5.)*.30 + pow(s, 32.)*.22)*(1. - hazeNear*.6);
  return mix(c, h, a);
}`;

export const SKYF = /* glsl */`
uniform sampler2D skyT; uniform float sunAz, skyGain, mist; uniform vec3 skyTone;
vec3 skyAt(vec3 d, float lod){ float az = atan(d.x, d.z) - sunAz; return mix(textureLod(skyT, vec2(az/6.2831853 + .5, .5 + asin(clamp(d.y, -1., 1.))/3.14159265), lod).rgb*skyGain*skyTone, hazeFar*.96, mist); }`;

// ground() is shared by the land and by the road's outer edge, so the seam between them cannot be seen
export const GROUND = /* glsl */`
uniform sampler2D maskT, gA, gB, gC, gAn, gCn; uniform vec3 mA, mB, mC, tA, tB, tC; uniform float extent, tea, cropKind, rockAt; uniform sampler2D passT; uniform vec3 passE, passW, mP; uniform vec2 gateZ;
// inside a pass both maps wear the same ground: one extra scan, in the colour of that pass
float passK(vec3 p, out vec3 t){ float e = ss(60., 110., p.x - 1000.)*(1. - ss(60., 100., abs(p.z - gateZ.x))), w = (1. - ss(250., 300., p.x + 1360.))*(1. - ss(60., 100., abs(p.z - gateZ.y))); t = e > w ? passE : passW; return max(e, w); }
vec3 scan(sampler2D t, vec3 mean, vec2 p){ vec2 q = mat2(.80, .60, -.60, .80)*p; float k = ss(.35, .65, N(p*.23)); return mix(texture(t, p*.31).rgb, texture(t, q*.197 + .37).rgb, k)/mean; }
struct Gnd { vec3 c; vec3 n; float rough; };
Gnd ground(vec3 p, vec3 n0){
  Gnd g; vec2 f0 = p.xz, q = p.xz + shift.xz; vec4 m = texture(maskT, f0/extent*.5 + .5); float slope = 1. - n0.y; float a = N2(q*.21), b = N(q*1.7), c = N(q*7.);   // m: b crop, g forest, r wet
  vec3 A = scan(gA, mA, q)*tA, B = scan(gB, mB, q*.8)*tB; float forest = m.g;
  float k = ss(.32, .68, forest*1.1 + .55*(a - .5) + .20*(b - .5)); g.c = mix(B, A, k);                        // B open ground, A under trees
  vec3 na = texture(gAn, q*.31).rgb; vec2 s = (na.gb - .5)*vec2(1.1, -1.1); s.y = -s.y; g.rough = na.r;
  if(slope > .03){ float r = ss(rockAt, rockAt + .16, slope + .13*(b - .5) + .10*(a - .5)); if(r > .001){
    vec3 w = pow(abs(n0), vec3(4.)); w /= w.x + w.y + w.z; vec3 u = (p + shift)*.115; vec3 rc = (texture(gC, u.zy).rgb*w.x + texture(gC, u.xz).rgb*w.y + texture(gC, u.xy).rgb*w.z)/mC*tC; vec3 rn = texture(gCn, u.zy).rgb*w.x + texture(gCn, u.xz).rgb*w.y + texture(gCn, u.xy).rgb*w.z;
    rc *= .66 + .62*N(vec2((p.y + shift.y)*.55 + a*3., q.x*.03)); float moss = ss(.45, .8, n0.y + .5*(a - .5))*wet; rc = mix(rc, rc*vec3(.62, .86, .42), moss*.8); g.c = mix(g.c, rc, r); s = mix(s, (rn.gb - .5)*1.6, r); } }
  if(tea > 0.){                                                                                                 // tea: clipped rows seen from afar, real bushes near
    float t = ss(.30, .42, m.b + .16*(a - .5))*tea; float row = abs(fract(f0.y/1.34) - .5)*2.; float cut = ss(.035, .012, abs(fract((f0.x + 5.*sin(f0.y*.02))/19.) - .5)*2.); float top = ss(.95, .45, row)*(1. - cut);
    vec3 tc = mix(vec3(.17, .13, .085), vec3(.180, .262, .110)*(.70 + .75*b)*(.8 + .4*a), top); g.c = mix(g.c, tc, t); s += t*vec2(b - .5, (fract(f0.y/1.34) - .5)*-1.0*top)*.9; }
  if(cropKind > 0.){ float t = ss(.36, .5, m.b + .12*(a - .5));
    if(cropKind < 1.5){ vec2 f = f0/vec2(17., 11.); vec2 id = floor(f + .12*a); vec2 e = abs(fract(f + .12*a) - .5); float bund = ss(.47, .485, max(e.x, e.y)); vec3 pc = mix(vec3(.27, .36, .10), vec3(.50, .44, .16), N(id*7.3))*(.80 + .4*b); g.c = mix(g.c, mix(pc, tA*1.05, bund), t); }   // paddies with banks
    else if(cropKind < 2.5){ vec3 sc = scan(gB, mB, q*.55); float cr = ss(.30, .85, lum(sc)); g.c = mix(g.c, vec3(.905, .895, .865)*(.86 + .15*cr)*(.95 + .08*a), t); s *= 1. - .55*t; g.rough = mix(g.rough, .5, t); }   // salt
    else { vec2 f = mat2(.94, .34, -.34, .94)*f0/vec2(26., 9.); vec2 id = floor(f + .22*a); float e = abs(fract(f.y + .22*a) - .5); vec3 pc = mix(vec3(.60, .50, .27), vec3(.40, .42, .18), N(id*9.1)); pc *= .84 + .26*N(q*vec2(1.2, 9.)); g.c = mix(g.c, mix(pc, vec3(.33, .30, .25), ss(.455, .485, e)), t); } }     // barley terraces with stone edges
  vec3 pt; float pk = passK(p, pt); if(pk > .002){ vec3 pc = scan(passT, mP, q*.9)*pt; pc = mix(pc, pc*vec3(.70, .86, .52), ss(.45, .75, a*.6 + b*.4)*wet*.7); g.c = mix(g.c, pc, pk); s *= 1. - .7*pk; m.r = mix(m.r, .5, pk); forest = mix(forest, .5, pk); }
  g.c *= .84 + .32*a; g.c *= mix(1., .74, wet*ss(.25, .8, m.r)*(1. - .4*forest)); g.n = normalize(n0 + vec3(s.x, 0., s.y)*.85); g.c *= .90 + .20*c; return g;
}`;

export const terrainV = /* glsl */`
uniform highp sampler2D heightT; uniform float cell, side; in vec3 inst; out vec3 wp; out float up;
float H(ivec2 i){ return texelFetch(heightT, clamp(i, ivec2(0), ivec2(1024)), 0).r; }
void main(){ vec2 g = position.xz*inst.z; vec2 ij = inst.xy + g; vec2 q = clamp(ij, 0., 1024.); float h = H(ivec2(q)); wp = vec3(q.x*cell - side, h - position.y*inst.z*1.4, q.y*cell - side); gl_Position = projectionMatrix*viewMatrix*vec4(wp, 1.); }`;
export const terrainF = /* glsl */`
in vec3 wp; out vec4 frag; uniform highp sampler2D heightT; uniform float cell, side;
float Hs(vec2 p){ return textureLod(heightT, ((p + side)/cell + .5)/1025., 0.).r; }
void main(){ if(mirrored > .5 && wp.y < mirrorY + .05) discard; float d = distance(wp, eye); float e = max(1.6, d*.012); vec3 n = normalize(vec3(Hs(wp.xz - vec2(e, 0.)) - Hs(wp.xz + vec2(e, 0.)), 2.*e, Hs(wp.xz - vec2(0., e)) - Hs(wp.xz + vec2(0., e))));
  Gnd g = ground(wp, n); float b; vec3 c = light(g.c, wp, g.n, 0., 1., 0., b); vec3 v = normalize(eye - wp); float f = pow(1. - sat(dot(v, g.n)), 4.); c += skyCol*f*wet*.16*(1. - g.rough); frag = vec4(air(c*contact(wp), wp), 1.); }`;

export const farV = /* glsl */`out vec3 wp; out vec3 nr; void main(){ wp = position; nr = normal; gl_Position = projectionMatrix*viewMatrix*vec4(position, 1.); gl_Position.z = min(gl_Position.z, gl_Position.w*.99999); }`;
export const farF = /* glsl */`in vec3 wp; in vec3 nr; out vec4 frag; uniform vec3 farA, farB; void main(){ if(mirrored > .5 && wp.y < mirrorY) discard; vec3 n = normalize(nr*vec3(1.9, 1., 1.9)); vec2 wq = wp.xz + shift.xz; float a = N2(wq*.012), b = N(wq*.09), s = 1. - normalize(nr).y; vec3 c = mix(farA, farB, ss(.10, .32, s + .2*(a - .5)))*(.70 + .6*b)*(.8 + .4*a); float l = sat(dot(n, sunDir)); c *= skyCol*.72 + sunCol*solar*l*.62; frag = vec4(air(c, wp), 1.); }`;

export const skyF = /* glsl */`in vec2 uv0; out vec4 frag; uniform mat4 invVP; void main(){ vec4 q = invVP*vec4(uv0*2. - 1., 1., 1.); vec3 d = normalize(q.xyz/q.w - eye); if(mirrored > .5) d.y = abs(d.y); vec3 c = skyAt(d, 0.); float s = sat(dot(d, sunDir)); float low = 1. - ss(.0, .16, d.y); vec3 h = hazeFar + solar*sunCol*pow(s, 5.)*.22*(1. - .6*wet); c = mix(c, h, (1. - ss(.0, mix(.055, .17, sat(haze*150.)), d.y))*.94); c += solar*sunCol*(pow(s, 9.)*.10*(1. - .7*wet) + pow(s, 260.)*.55*(1. - .8*wet)); c = mix(c, hazeFar, mist); frag = vec4(c, 1.); }`;
export const fullV = /* glsl */`out vec2 uv0; void main(){ uv0 = position.xy*.5 + .5; gl_Position = vec4(position.xy, .99999, 1.); }`;

// ---------- the road -------------------------------------------------------------------------------------------------
export const roadV = /* glsl */`in vec4 rd; in vec2 ro; uniform float pull; out vec3 wp; out vec4 r; out vec2 oth; void main(){ wp = position; r = rd; oth = ro; vec4 v = viewMatrix*vec4(position, 1.), n = projectionMatrix*vec4(v.xyz*(1. - pull), 1.); gl_Position = projectionMatrix*v; gl_Position.z = n.z/n.w*gl_Position.w; /* nearer by a share of the distance: smooth over every triangle, unlike polygonOffset */ }`;
export const roadF = /* glsl */`
in vec3 wp; in vec4 r; in vec2 oth; out vec4 frag; uniform sampler2D rT, rNt, reflT; uniform vec3 mR, tR; uniform vec4 roadP; uniform vec2 passPud; uniform vec3 lineCol;   // roadP: ruts, puddles, sealed 0..1, edge break
uniform highp sampler2D heightT; uniform float cell, side; float Hs(vec2 p){ return textureLod(heightT, ((p + side)/cell + .5)/1025., 0.).r; }
void main(){
  float u = r.x, s = r.y + shift.x, hw = r.z, x = abs(u); if(mirrored > .5 || (x > hw - .1 && oth.x < hw - .35)) discard; if(oth.y > .5 && ss(hw - .1, hw - 1.9, oth.x) > N(wp.xz*27.)*.96 + .03) discard; /* a side road dissolves into the main one */  vec2 q = vec2(u, s); float d = distance(wp, eye); vec3 pt; float pk = passK(wp, pt); vec4 roadQ = mix(roadP, vec4(.75, wp.x > 0. ? passPud.x : passPud.y, 0., 1.), pk);
  vec3 n0 = normalize(cross(dFdx(wp), dFdy(wp))); if(n0.y < 0.) n0 = -n0; vec3 nT = normalize(vec3(Hs(wp.xz - vec2(1.6, 0.)) - Hs(wp.xz + vec2(1.6, 0.)), 3.2, Hs(wp.xz - vec2(0., 1.6)) - Hs(wp.xz + vec2(0., 1.6))));
  float a = N2(q*.33), b = N(q*vec2(1.9, .8)), c = N(q*6.3), grain = N(q*vec2(13., .7));                       // broad, middle, fine, dragged along the road
  if(ss(mix(hw, r.w, .55), r.w, x) > N(wp.xz*31.)*.97 + .02) discard;
  Gnd g = ground(wp, normalize(mix(vec3(0., 1., 0.), nT, ss(hw, hw + 2.5, x))));
  float wob = .34*sin(s*.071) + .20*cos(s*.23); float e = x + (a - .5)*1.5*roadQ.w + (c - .5)*.42*roadQ.w; float on = 1. - ss(hw - .30, hw + .45, e);
  // three wheels leave three tracks: two at the sides, one down the middle where the front wheel runs
  float tx = u - wob; float side2 = abs(abs(tx) - .56), mid = abs(tx); float rut = (1. - ss(.05, .34, side2 + (b - .5)*.13)) + .62*(1. - ss(.04, .22, mid + (b - .5)*.12)); float lane2 = 1. - ss(.10, .42, abs(abs(tx - sign(tx)*1.45) - .56)); rut = sat(rut + .35*lane2)*roadQ.x; float hump = ss(.75, 1.25, x)*0.;
  vec3 t1 = texture(rT, q*.40 + vec2(0., .1)).rgb, t2 = texture(rT, mat2(.31, .95, -.95, .31)*q*.262 + .4).rgb; vec3 tex = mix(t1, t2, ss(.3, .7, a))/mR; vec3 nr = texture(rNt, q*.40 + vec2(0., .1)).rgb; if(pk > .002){ tex = mix(tex, mix(texture(passT, q*.40).rgb, texture(passT, mat2(.31, .95, -.95, .31)*q*.262 + .4).rgb, ss(.3, .7, a))/mP, pk); nr = mix(nr, vec3(.6, .5, .5), pk); } vec3 tRq = mix(tR, pt*1.04, pk), tAq = mix(tA, pt*.72, pk); float stone = lum(tex) - 1.; tex = mix(vec3(lum(tex)), tex, .7); tex = max(vec3(.0), 1. + (tex - 1.)*1.55); vec2 sl = (nr.gb - .5)*1.5;
  vec3 col = tRq*tex; col *= .80 + .38*a; float mud = ss(.42, .74, a*.6 + b*.4 + .22*rut); vec3 loam = tAq*.9*(.75 + .5*c);
  col = mix(col, loam*(.8 + .5*lum(tex)), mud*.52*(1. - roadQ.z)); col *= 1. - .20*rut*(1. - roadQ.z*.6); col += tRq*.24*(grain - .5)*rut*(1. - roadQ.z*.5); col += .20*tRq*max(0., stone)*(1. - rut*.6);
  float dirt = roadQ.z*ss(hw*.52, hw*.98, x + 1.1*(a - .5)); col = mix(col, loam*1.12, dirt*.75);
  if(lineCol.r > 0.){ float worn = ss(.30, .62, .55*b + .45*c + .12); float ln = (1. - ss(.052, .064, abs(u)))*step(fract(s/9.), .42) + (1. - ss(.045, .058, abs(x - hw + .42))); col = mix(col, lineCol*(.86 + .2*c), sat(ln)*worn*.86*roadQ.z); }
  float bank = ss(hw - .55, hw + .25, e); col = mix(col, mix(col, g.c, .55), bank*.6);
  // water: collects in the tracks and the low broad places
  float pn = N2(q*vec2(.62, .30) + 31.), pf = N(q*vec2(2.7, 1.5) + 7.); float low = .30*rut + .95*(pn - .5) + .34*(pf - .5) + .30*(a - .5) - .20*stone - .07*grain; float pud = ss(.20, .275, low + (roadQ.y - .5)*.62)*on*step(.001, roadQ.y)*(1. - ss(hw - .8, hw - .1, x)); float rim = bell((low + (roadQ.y - .5)*.62 - .19)/.05)*on; float film = wet*on*(.55 + .45*rut);
  vec2 cellp = q*5.; vec4 h = textureLod(noiseT, (floor(cellp) + .5)/256., 0.); vec2 o = fract(cellp) - .5 - (h.xy - .5)*.5; float age = fract(T*(1.3 + h.z*2.) + h.w*61.); float ring = length(o) - age*.36; float drop = bell(ring/.05)*sin(ring*40.)*(1. - age)*step(.42, h.z)*ss(20., 5., d)*step(.02, wet);
  vec3 V = normalize(eye - wp); vec3 nW = normalize(mix(vec3(0., 1., 0.), n0, .8) + vec3(sl.x, 0., sl.y)*(1. - pud)*1.25 + vec3(o.x, 0., o.y)*drop*1.6*pud);
  vec2 st = gl_FragCoord.xy/res; vec2 jit = (vec2(c, grain) - .5)*(.030*(1. - pud) + .003) + sl*vec2(.05, .10)*(1. - .93*pud) + o*drop*.6*pud; vec2 rs = vec2(.011, .030)*(1. - .92*pud);
  vec3 ref = texture(reflT, st + jit).rgb*.4 + texture(reflT, st + jit + rs).rgb*.2 + texture(reflT, st + jit - rs).rgb*.2 + texture(reflT, st + jit + vec2(-rs.x, rs.y)*1.7).rgb*.2;
  float nv = sat(dot(V, normalize(mix(nW, vec3(0., 1., 0.), .5)))); float fr = .05 + .95*pow(1. - nv, 4.2); col *= 1. - .34*film*(1. - pud); col = mix(col, loam*.62, pud*.62);
  float ao = contact(wp); float k; vec3 gl = light(mix(g.c, col, on), wp, normalize(mix(g.n, nW, on)), 0., 1., 0., k); gl *= ao;
  float w = on*(pud*(.30 + .70*fr) + film*(1. - pud)*(.06 + .52*fr)*(.55 + .8*nr.r*0. + .5*max(0., .5 - stone))); ref = min(ref, vec3(.80)) + max(ref - .80, 0.)*.25; gl = mix(gl, ref*(.90 + .1*ao), sat(w)); gl -= .035*rim*(1. - pud)*wet;
  // the sun on wet ground, sharp in water, broken on gravel
  vec3 Hh = normalize(V + sunDir); float gls = mix(26., 420., pud); float sp = pow(sat(dot(nW, Hh)), gls)*(gls + 8.)/60.; gl += sunCol*k*sp*on*(film*.34 + pud*.9)*(.35 + .65*nr.r); gl += skyCol*film*on*(1. - pud)*ss(.52, .86, nr.b + .3*max(0., stone))*.075*(.4 + rut);
  frag = vec4(air(gl, wp), 1.);
}`;

// ---------- plants ---------------------------------------------------------------------------------------------------
export const plantV = /* glsl */`
#ifdef LOW
uniform highp sampler2D heightT; uniform float cell, side; float Hs(vec2 p){ return textureLod(heightT, ((p + side)/cell + .5)/1025., 0.).r; }
#endif
in vec4 color; in vec4 iP; in vec4 iR; out vec3 wp; out vec3 nr; out vec2 tuv; out vec4 vc; out vec3 iv; out float up; uniform float windK; uniform vec3 carP;
void main(){ float a = iR.x*6.2832; mat2 R = mat2(cos(a), sin(a), -sin(a), cos(a)); vec3 p = position; p.xz = R*p.xz; p *= iP.w; vec3 n = normal; n.xz = R*n.xz; up = p.y; if(iR.w > 0.){ p.xz += R*vec2(0., 1.)*iR.w*p.y; p.y *= 1. - .28*iR.w; }   /* plants on the bank lean over the road */
  vec2 wq = iP.xz + shift.xz, wt = wq - vec2(3.1, 1.3)*T; float gust = .15 + .85*pow(.5 + .5*(.5*sin(dot(wt, vec2(.047, .021))) + .3*sin(dot(wt, vec2(-.031, .079)) + 2.) + .2*sin(dot(wt, vec2(.113, -.067)) + 4.)), 2.);
  float sw = color.g*windK*gust; p.xz += normalize(vec2(3.1, 1.3))*sw*(.10*up*.4 + .05*sin(T*(2.1 - .06*min(up, 20.)) + wq.x*.7 + up*.35)*min(up, 6.)*.5); p += color.b*sw*.035*sin(T*vec3(7.3, 8.1, 6.7) + position.yzx*5.3 + wq.x);
  wp = iP.xyz + p;
#ifdef LOW
  wp.y += clamp(Hs(wp.xz) - Hs(iP.xz), -1.2, 1.2);   /* low plants follow the slope, or their flat bottoms hang in the air */
#endif
  if(up < 2.2){ vec2 d = wp.xz - carP.xz; float r = length(d); wp.xz += d/max(r, .1)*ss(1.9, .5, r)*.45*min(1., up); wp.y -= ss(1.6, .4, r)*.35*up; }
  nr = n; tuv = uv; vc = color; iv = iR.yzw; gl_Position = projectionMatrix*viewMatrix*vec4(wp, 1.); }`;
export const plantF = /* glsl */`
in vec3 wp; in vec3 nr; in vec2 tuv; in vec4 vc; in vec3 iv; in float up; out vec4 frag; uniform sampler2D leafT, barkT; uniform vec3 barkCol, leafTint, tB; uniform vec2 fade; uniform float rooted; uniform vec3 carP;
void main(){ if(mirrored > .5 && wp.y < mirrorY + .05) discard; float d = distance(wp, eye); float k = N(gl_FragCoord.xy*1.37 + 7.); if(mirrored < .5){ vec3 q = carP + vec3(0., .95, 0.) - eye; float s = dot(wp - eye, q)/dot(q, q); if(s < .86 && s > 0. && ss(1.25, .85, distance(wp, eye + q*s)/(.35 + 1.25*s)) > k) discard; }   /* nothing that grows may stand between you and the tuktuk */ if(fade.y > 0. && ss(fade.x, fade.y, d) > k) discard; vec3 c; float leaf = step(.5, vc.b); vec3 n = normalize(nr); float sh = vc.r*1.275;
  if(leaf > .5){ vec4 t = texture(leafT, tuv, -.5); if(t.a < mix(.46, .30, ss(8., 50., d))) discard; c = t.rgb*leafTint*sh*(.80 + .42*iv.x); c = mix(c, c*vec3(1.22, 1.04, .62), ss(.62, 1., vc.a*.6 + iv.y*.5)*.55); c = mix(vec3(lum(c)), c, .78); if(rooted > .5){ float f = ss(.0, .26, up); c = mix(tB*.62, c, .25 + .75*f)*(.72 + .28*f); n = vec3(0., 1., 0.); } if(dot(n, eye - wp) < 0.) n = normalize(mix(-n, n, .55)); }
  else { vec3 t = texture(barkT, vec2(tuv.x*2., tuv.y*.55)).rgb/vec3(.258, .21, .166); c = barkCol*mix(vec3(1.), t, .75)*sh*(.8 + .3*iv.x); float m = ss(.45, .75, N((wp.xz + shift.xz)*2.3 + (wp.y + shift.y)*1.1))*wet; c = mix(c, c*vec3(.62, .84, .42), m*.55); }
  float b; vec3 l = light(c, wp, n, up*.8, 1., leaf, b); float f = pow(1. - abs(dot(normalize(eye - wp), n)), 3.); l += skyCol*f*wet*leaf*.055; frag = vec4(air(l, wp), 1.); }`;
export const cardV = /* glsl */`
in vec4 iP; in vec4 iR; out vec3 wp; out vec2 tuv; out vec3 iv; out float up, sz; uniform float slotSize[16]; uniform vec2 fadeIn;
void main(){ float k = iR.x; int s = int(k + .5); sz = slotSize[s]*iP.w; vec2 v = normalize(iP.xz - eye.xz); vec2 r = vec2(-v.y, v.x); float fl = iR.y > .5 ? 1. : -1.; wp = iP.xyz; wp.xz += r*position.x*sz*.5; up = (position.y*.5 + .5)*sz; wp.y += up - .15; wp.xz += normalize(vec2(3.1, 1.3))*.0022*up*up*.12*sin(T*1.3 + iP.x + shift.x);
  float fx = position.x*fl*.5 + .5; tuv = (vec2(float(s%4), float(s/4)) + vec2(.004 + .992*fx, .996 - .992*(position.y*.5 + .5)))/4.; iv = iR.yzw; gl_Position = projectionMatrix*viewMatrix*vec4(wp, 1.); }`;
export const cardF = /* glsl */`
in vec3 wp; in vec2 tuv; in vec3 iv; in float up, sz; out vec4 frag; uniform sampler2D cardT; uniform vec3 leafTint; uniform vec2 fadeIn;
void main(){ if(mirrored > .5 && wp.y < mirrorY + .05) discard; float d = distance(wp, eye); if(mirrored < .5 && ss(fadeIn.x, fadeIn.y, d) < N(gl_FragCoord.xy*1.37 + 7.)) discard; vec4 t = texture(cardT, tuv, -.6); if(t.a < mix(.44, .26, ss(40., 260., d))) discard;
  vec3 wq = wp + shift; float g1 = N(wq.xz*.9 + wq.y*.8), g2 = N(wq.xz*.25 + wq.y*.22); vec3 c = t.rgb*leafTint*(.82 + .36*iv.x)*(.80 + .24*g1 + .26*g2); c = mix(c, c*vec3(1.18, 1.03, .66), ss(.72, 1., iv.y)*.5); c = mix(vec3(lum(c)), c, .78); float h = up/sz; c *= mix(.62, 1.14, ss(.05, .85, h));
  vec3 n = normalize(vec3(eye.xz - wp.xz, 0.).xzy*vec3(1., 0., 1.)/max(d, 1.) + vec3(0., .55, 0.)); float b; vec3 l = light(c, wp, n, up*.8, 1., .8, b); frag = vec4(air(l, wp), 1.); }`;
// low plants for the ground shot from above, and blobs for the canopy map
export const blobV = /* glsl */`in vec4 iP; in vec4 iR; out vec2 q; out float k; uniform mat4 M; uniform float slotSize[16]; uniform float spread; void main(){ q = position.xy; float r = iR.x > 15.5 ? 1.0*iP.w : slotSize[int(iR.x + .5)]*iP.w*.30; k = iR.x > 15.5 ? .3 : 1.; float a = iR.y*6.28; vec3 w = iP.xyz + vec3(q.x*cos(a) - q.y*sin(a), 0., q.x*sin(a) + q.y*cos(a))*r*spread; w.y += slotSize[int(min(iR.x, 15.) + .5)]*iP.w*position.z; gl_Position = M*vec4(w, 1.); }`;
export const coverF = /* glsl */`in vec2 q; in float k; out vec4 frag; void main(){ float r = dot(q, q); if(r > 1.) discard; frag = vec4(vec3(.62*(1. - r*r)*k), 1.); }`;
export const dappleF = /* glsl */`in vec2 q; in float k; uniform sampler2D leafT; out vec4 frag; void main(){ vec2 t = (q*.5 + .5); float a = texture(leafT, (t + vec2(0., 0.))/4., -1.).a; float a2 = texture(leafT, (fract(t*1.9) + vec2(2., 0.))/4., -1.).a; if(max(a, a2*.9) < .5 || dot(q, q) > 1.) discard; frag = vec4(1.); }`;

// ---------- vehicles and props ---------------------------------------------------------------------------------------
export const solidV = /* glsl */`in vec4 color; in vec4 _mat; out vec3 wp, op, nr, on; out vec4 vc, mt; out vec2 tuv;
#ifdef INST
in vec4 iM0, iM1, iM2, iM3; in vec4 iC; out vec4 ic;
#endif
void main(){ op = position; on = normal; vc = color; mt = _mat; tuv = uv;
#ifdef INST
 mat4 M = mat4(iM0, iM1, iM2, iM3); ic = iC;
#else
 mat4 M = modelMatrix;
#endif
 wp = (M*vec4(position, 1.)).xyz; nr = normalize(mat3(M)*normal); gl_Position = projectionMatrix*viewMatrix*vec4(wp, 1.); }`;
export const tuktukF = /* glsl */`
in vec3 wp, op, nr, on; in vec4 vc, mt; in vec2 tuv; out vec4 frag; uniform float grime, brake, blink, lampOn, bodyY; uniform vec3 mudCol, tA;
void main(){ if(mirrored > .5 && wp.y < mirrorY + .01) discard; vec3 n = normalize(nr), v = normalize(eye - wp); if(dot(n, v) < 0.) n = -n; float d = distance(wp, eye); vec3 c = vc.rgb; float ro = mt.r, me = mt.g, coat = mt.b; float h = (carInv*vec4(wp, 1.)).y; vec3 lp = (carInv*vec4(wp, 1.)).xyz;
  vec2 q = lp.xz*2.1 + lp.y*vec2(1.7, 2.3); float a = N2(q*2.), b = N(q*11.), f = N(q*37.); float cloth = step(.9, ro);
  // road dirt climbs from the wheels; a film everywhere; clean edges where hands and rain rub
  float splash = ss(1.05, .22, h + .75*(a - .5) + .36*(b - .5))*grime; splash *= mix(1., .45, step(.8, me)); splash *= 1. - .62*ss(.70, .95, lp.z)*step(ro, .6); /* the front wheel throws its dirt back, not up over its own fender and the face */ float speck = step(.80, f)*ss(1.25, .3, h)*grime; c = mix(c, mudCol*(.72 + .5*b), sat(splash*.86 + speck*.45)); c = mix(c, c*.86 + mudCol*.05, .5*grime*a); ro = mix(ro, .82, splash); coat *= 1. - splash*.9; me *= 1. - splash*.8;
  c *= .93 + .10*b; if(cloth > .5) c *= .93 + .10*N(lp.xy*vec2(40., 30.) + lp.z*20.);
  vec2 dc = lp.xy*34. + lp.z*21.; vec4 r4 = textureLod(noiseT, (floor(dc) + .5)/256., 0.); vec2 dp = fract(dc) - .5 - (r4.xy - .5)*.5; float bead = wet*(1. - ss(.10, .16 + .12*r4.w, length(dp)))*step(.62, r4.z)*(1. - cloth)*(1. - splash)*ss(9., 4., d); n = normalize(n + (vec3(dp, 0.)*bead*3.));
  float up = max(0., h - .1)*.25; float ao = vc.a; float k; vec3 l = light(c, wp, n, up, mix(ao, 1., .18), 0., k); float cv = cover(wp, 0.);
  vec3 R = reflect(-v, n); float lod = 1. + ro*6.5; vec3 env = skyAt(vec3(R.x, max(R.y, .02), R.z), lod); vec3 gnd = mix(tA, hazeNear, .25)*.62; float trees = ss(.42, .05, R.y + .22*(N(R.xz*9. + R.y*5.) - .5))*mix(.25, .95, sat(cv*1.6)); env = mix(env, skyCol*vec3(.13, .17, .13), trees); env = mix(env, gnd, ss(.03, -.12, R.y)); env *= mix(1., .55, cv);
  float nv = sat(dot(n, v)), fr = pow(1. - nv, 5.); float F = mix(.035, .72, me) + (1. - me)*coat*(.03 + .62*fr) + (1. - me)*.10*fr*(1. - ro); l = mix(l, l*.35, me*.9); l += env*F*mix(vec3(1.), c*1.35 + .12, me)*(.35 + .65*ao)*(1. - .55*cloth);
  vec3 H = normalize(v + sunDir); float gl = mix(420., 9., sqrt(ro)); l += sunCol*k*pow(sat(dot(n, H)), gl)*(gl + 8.)/70.*(.05 + .75*coat + me*.7)*(1. - cloth*.9)*sat(dot(n, sunDir)*4.); l += skyCol*bead*.10*ss(.2, .8, dp.y + .5);
  float g = mt.a; if(g > .2){ if(g < .3) l = mix(l, vec3(1., .985, .93), .35 + .65*lampOn); else if(g < .6) l = l*1.1 + vec3(.95, .42, .03)*blink; else l = l*1.12 + vec3(1., .07, .03)*(.22*lampOn + .95*brake)*(.55 + .6*nv); }
  frag = vec4(mix(l, air(l, wp), .8), .5); }`;
export const glassF = /* glsl */`in vec3 wp, op, nr, on; in vec4 vc, mt; in vec2 tuv; out vec4 frag; void main(){ if(mirrored > .5) discard; vec3 n = normalize(nr), v = normalize(eye - wp); if(dot(n, v) < 0.) n = -n; vec3 R = reflect(-v, n); vec3 e = skyAt(vec3(R.x, abs(R.y) + .02, R.z), 2.); float cv = cover(wp, 0.); e = mix(e, skyCol*vec3(.16, .2, .16), ss(.4, .0, R.y)*sat(cv*1.5)); float f = .10 + .8*pow(1. - sat(dot(n, v)), 3.); vec3 lp = (carInv*vec4(wp, 1.)).xyz; float dirt = N2(lp.xy*vec2(5., 7.))*.16; frag = vec4(mix(e, vec3(.55, .5, .42), dirt), sat(f + dirt*.8)); }`;
export const decalF = /* glsl */`in vec3 wp, op, nr, on; in vec4 vc, mt; in vec2 tuv; out vec4 frag; uniform sampler2D sheetT; uniform float grime; uniform vec3 mudCol; void main(){ vec4 t = texture(sheetT, tuv, -.7); if(t.a < .3) discard; vec3 n = normalize(nr), v = normalize(eye - wp); if(dot(n, v) < 0.) n = -n; vec3 lp = (carInv*vec4(wp, 1.)).xyz; float a = N2(lp.xy*vec2(9., 11.)), b = N(lp.xy*43.); vec3 c = t.rgb*(.86 + .16*a); float s = ss(.95, .2, lp.y + .5*(a - .5))*grime; c = mix(c, mudCol*(.8 + .4*b), s*.72); float k; vec3 l = light(c, wp, n, .1, .95, 0., k); l += skyCol*pow(1. - sat(dot(n, v)), 5.)*.2; frag = vec4(l, .5); }`;
/** the words on the back of another tuktuk */
export const wordsF = /* glsl */`in vec3 wp, op, nr, on; in vec4 vc, mt; in vec2 tuv; out vec4 frag; uniform sampler2D wordT; void main(){ if(mirrored > .5 && wp.y < mirrorY + .02) discard; vec4 t = texture(wordT, tuv, -.6); if(t.a < .35) discard; float k; vec3 l = light(t.rgb, wp, normalize(nr), .1, .95, 0., k); frag = vec4(air(l, wp), 1.); }`;
// ---------- everything that lives: people, animals, birds, the bus, other tuktuks. One shader. _mat.a says which cloth a point belongs to, _mat.g which part of the body moves
export const folkV = /* glsl */`in vec4 color; in vec4 _mat; out vec3 wp, op, nr; out vec4 vc, mt; flat out vec4 cA, cB, cC, cD; uniform vec4 pv; uniform float kind;
#ifdef LITE
in float _part; uniform vec3 pw[3];
#endif
#ifdef INST
in vec4 iM0, iM1, iM2, iM3; in vec4 iA, iB, iC, iD;
#else
uniform vec4 iA, iB, iC, iD;
#endif
mat2 rot(float a){ float s = sin(a), c = cos(a); return mat2(c, s, -s, c); }
void turnAt(inout vec2 p, inout vec2 n, vec2 at, float a){ mat2 r = rot(a); p = at + r*(p - at); n = r*n; }
void main(){ vec3 p = position, n = normal; op = p; vc = color; mt = _mat; cA = iA; cB = iB; cC = iC; cD = iD; float g = _mat.g; bool A = abs(g - .25) < .06, B = abs(g - .5) < .06, H = abs(g - .75) < .06;   // iA.w: how much it moves, iB.w: turn of the head, iC.w: its own number or the step it is in
  if(kind < .5){ if(A && iA.w > .001) turnAt(p.xy, n.xy, pv.xy, -iA.w*(2.45 + .28*sin(T*8.5 + iC.w*6.))); if(H) turnAt(p.xz, n.xz, vec2(0., pv.z), -iB.w); p.x += pv.w*sin(T*.8 + iC.w*6.28)*.009*max(0., p.y - .3); }
  else if(kind < 1.5){ if(A || B) turnAt(p.yz, n.yz, vec2(pv.y, abs(p.z) < .1 ? 0. : sign(p.z)*pv.z), iA.w*(A ? 1. : -1.)*sin(iC.w)); if(H){ turnAt(p.xz, n.xz, vec2(0., pv.w), -iB.w); p.y -= iA.w*.03*abs(cos(iC.w)); } }
  else if(kind < 2.5){ if(A){ float a = iA.w*sin(iC.w) + .10, x = abs(p.x)*mix(.16, 1., ss(.0, .06, iA.w)); a += .5*iA.w*sin(iC.w - 1.1)*x; p.x = sign(p.x)*x*cos(a); p.y += x*sin(a); n = normalize(vec3(-sign(p.x)*sin(a), cos(a), 0.)); } p.y -= .05*iA.w*sin(iC.w); }
#ifdef LITE
  int w = int(_part*4. + .5); if(w > 0){ vec3 at = pw[w - 1]; turnAt(p.zy, n.zy, at.zy, -iC.w); if(w == 1) turnAt(p.xz, n.xz, at.xz, -iB.w); }
#endif
#ifdef INST
  mat4 M = mat4(iM0, iM1, iM2, iM3);
#else
  mat4 M = modelMatrix;
#endif
  wp = (M*vec4(p, 1.)).xyz; nr = normalize(mat3(M)*n); gl_Position = projectionMatrix*viewMatrix*vec4(wp, 1.); }`;
export const folkF = /* glsl */`
in vec3 wp, op, nr; in vec4 vc, mt; flat in vec4 cA, cB, cC, cD; out vec4 frag; uniform float kind, lampOn, aboard, pale; uniform vec3 mudCol;
void main(){ if(mirrored > .5 && wp.y < mirrorY + .02) discard; vec3 n = normalize(nr), v = normalize(eye - wp); if(dot(n, v) < 0.) n = -n; vec3 c = vc.rgb; float z = mt.a, ro = mt.r, me = kind > 2.5 ? mt.g : 0., coat = mt.b, d = distance(wp, eye); vec3 own = fract(floor(cC.w*4096.)*vec3(.0713, .0371, .1193)); float weave = N(op.xy*vec2(46., 38.) + op.z*31.), broad = N2(op.xy*7. + op.z*5.);
  if(pale > .001){ float f = pow(1. - sat(dot(n, v)), 1.6); frag = vec4(mix(vec3(.66, .80, .84), vec3(.96, .99, 1.), f)*(.86 + .14*n.y), pale*(.30 + .60*f)); return; }
  bool cloth = false; if(abs(z - .3) < .03){ c = cA.rgb; cloth = kind < .5; if(cloth && own.x > .66){ float k = own.x > .83 ? op.y : op.x; c = mix(c, mix(c*.62, cD.rgb, own.z*.6), step(.55 + .2*own.y, fract(k*mix(9., 24., own.y)))); } }
  else if(abs(z - .4) < .03){ c = cB.rgb; cloth = kind < .5; if(cloth && own.y > .45){ float k = .5*step(.62, fract(op.y*11.)) + .5*step(.62, fract((op.x + op.z)*11.)); c = mix(c, mix(c*1.7 + .06, cA.rgb, .4), k*.55*own.y); } }
  else if(kind < 2.5 && abs(z - .5) < .03) c = cC.rgb; else if(kind < 2.5 && abs(z - .6) < .03){ c = cD.rgb; cloth = true; } else if(kind < 2.5 && abs(z - .7) < .03) c = mix(vec3(.050, .040, .034), vec3(.70, .68, .65), cD.w);
  if(cloth){ c *= .84 + .20*weave + .12*broad; ro = .92; } else if(kind > .5 && kind < 1.5){ c *= .80 + .34*broad; if(own.x > .5 && abs(z - .3) < .03) c = mix(c, cB.rgb, ss(.52, .60, broad + .15*own.y)); }
  if(kind > 2.5){ float foot = ss(1.0, .1, op.y + .5*(broad - .5)); c = mix(c, mudCol*(.75 + .4*weave), foot*.6); coat *= 1. - foot; }
  float up = max(0., op.y - 1.)*.25, k; vec3 l = light(c, wp, n, up, mix(vc.a, 1., .15), 0., k); float cv = cover(wp, 0.), nv = sat(dot(n, v)), fr = pow(1. - nv, 5.); vec3 R = reflect(-v, n), env = skyAt(vec3(R.x, max(R.y, .02), R.z), 1. + ro*6.); env = mix(env, skyCol*vec3(.16, .19, .16), ss(.40, .02, R.y)*mix(.3, .95, sat(cv*1.6)))*mix(1., .55, cv);
  l = mix(l, l*.4, me*.9) + env*(mix(.03, .7, me) + (1. - me)*coat*(.03 + .6*fr) + (1. - me)*.10*fr*(1. - ro))*(.4 + .6*vc.a); l += .10*skyCol*pow(1. - nv, 3.)*(kind < 1.5 ? 1. : 0.);                                                                  // a thin edge of sky light, so a figure stands off the forest behind it
  l += sunCol*k*coat*pow(sat(dot(n, normalize(v + sunDir))), 60.)*.8; if(kind > 2.5){ if(abs(z - .25) < .03) l = mix(l, vec3(1., .985, .93), .35 + .65*lampOn); else if(abs(z - .75) < .03) l = l*1.1 + vec3(1., .07, .03)*.3*lampOn; }
  frag = vec4(mix(l, air(l, wp), aboard > .5 ? .8 : 1.), aboard > .5 ? .5 : 1.); }`;
export const propF = /* glsl */`
in vec3 wp, op, nr, on; in vec4 vc, mt; in vec2 tuv; in vec4 ic; out vec4 frag; uniform sampler2D thatchT, plasterT, barkT, gC; uniform vec3 mC;
vec3 tri(sampler2D t, vec3 p, vec3 w){ return texture(t, p.zy).rgb*w.x + texture(t, p.xz).rgb*w.y + texture(t, p.xy).rgb*w.z; }
void main(){ if(mirrored > .5 && wp.y < mirrorY + .02) discard; vec3 n = normalize(nr), v = normalize(eye - wp); if(dot(n, v) < 0.) n = -n; vec3 c = vc.rgb*ic.rgb; float g = mt.a; vec3 w = pow(abs(on), vec3(4.)); w /= w.x + w.y + w.z; vec3 wq = wp + shift; float a = N2(wq.xz*1.3 + wq.y*1.7), b = N(wq.xz*9. + wq.y*11.);
  if(g > .02 && g < .06) c *= mix(vec3(1.), tri(thatchT, op*.42, w)/vec3(.33, .313, .286), .9); else if(g < .10 && g > .06) c *= mix(vec3(1.), tri(plasterT, op*.55, w)/vec3(.448, .353, .235), .55); else if(g > .10 && g < .14) c *= mix(vec3(1.), tri(gC, op*.30, w)/mC, .95); else if(g > .14 && g < .2) c *= mix(vec3(1.), tri(barkT, op*vec3(1.1, .35, 1.1), w)/vec3(.258, .21, .166), .6);
  float foot = ss(.55, .0, op.y + .35*(a - .5)); c = mix(c, c*vec3(.66, .60, .50), foot*.6); c *= .84 + .3*a; float moss = ss(.55, .9, n.y*.6 + a*.6)*wet*step(.05, g); c = mix(c, c*vec3(.6, .86, .42), moss*.6); c *= mix(1., .80, wet*n.y*.8);
  float k; vec3 l = light(c, wp, n, max(0., op.y - 1.)*.3, vc.a, 0., k); vec3 R = reflect(-v, n); float f = pow(1. - sat(dot(n, v)), 4.); l += skyAt(vec3(R.x, abs(R.y), R.z), 5.)*(f*(.10 + .30*wet)*(1. - mt.r*.7) + mt.g*.22)*mix(1., .5, cover(wp, 0.)); frag = vec4(air(l, wp), 1.); }`;
export const waterF = /* glsl */`
in vec3 wp; out vec4 frag; uniform sampler2D reflT; uniform highp sampler2D heightT; uniform float cell, side; uniform vec3 deepCol, shoreCol;
void main(){ if(mirrored > .5) discard; float bed = textureLod(heightT, ((wp.xz + side)/cell + .5)/1025., 0.).r; float dep = wp.y - bed; if(dep < -.02) discard; float d = distance(wp, eye); vec2 q = wp.xz + shift.xz; float fine = ss(140., 8., d), mid = ss(520., 40., d);
  float gu = ss(.35, .8, N2(q*.012 - T*.05)); vec2 s = vec2(0.); s += (vec2(N(q*vec2(.9, 2.2) + T*vec2(.9, .5)), N(q*vec2(2.4, .8) - T*vec2(.4, .8) + 40.)) - .5)*.10*fine; s += (vec2(N(q*vec2(.22, .5) + T*.35), N(q*vec2(.45, .2) - T*.3 + 9.)) - .5)*.085*mid; s += (vec2(N(q*6. + T*2.1), N(q*6.7 - T*1.9)) - .5)*.07*fine*(.4 + gu); s *= .55 + .9*gu; s *= ss(-.02, .5, dep)*.75 + .25;
  vec3 n = normalize(vec3(s.x, 1., s.y)); vec3 V = normalize(eye - wp); vec2 st = gl_FragCoord.xy/res; vec3 r = texture(reflT, st + s*vec2(.55, 1.25)*(1. - .5*ss(40., 300., d))).rgb; float f = .035 + .965*pow(1. - sat(dot(V, n)), 4.6);
  vec3 body = mix(shoreCol, deepCol, ss(.05, 1.6, dep)); float k = beam(wp); body *= skyCol*.82 + sunCol*k*.35; vec3 c = mix(body, min(r, vec3(.86)), sat(f*.64 + .04)); vec3 H = normalize(V + sunDir); float sp = pow(sat(dot(n, H)), 700.)*9. + pow(sat(dot(n, H)), 90.)*.5; c += sunCol*solar*sp*(.3 + .7*k); float foam = ss(.10, .0, dep + .06*sin(T*1.2 + q.x*.8 + q.y*.6))*.35; c = mix(c, skyCol*.72, foam*N(q*5.)); frag = vec4(air(c, wp), 1.); }`;
export const waterV = /* glsl */`out vec3 wp; void main(){ wp = (modelMatrix*vec4(position, 1.)).xyz; gl_Position = projectionMatrix*viewMatrix*vec4(wp, 1.); }`;

// ---------- things in the air ----------------------------------------------------------------------------------------
export const rainV = /* glsl */`out vec2 q; out float al; uniform mat4 VP, prevVP; uniform vec3 camV; void main(){ int i = gl_InstanceID; vec4 h = texelFetch(noiseT, ivec2(i%256, i/256), 0), j = texelFetch(noiseT, ivec2(i%256, i/256 + 97), 0); vec3 box = vec3(26., 14., 26.); vec3 vel = vec3(2.4 + 1.4*j.x, -8.6 - 2.4*j.y, 1.0); vec3 p = mod(h.xyz*box + vel*T - (eye + shift) + box*.5, box) - box*.5 + eye; vec3 b = p - (vel - camV)*.024; vec4 a0 = VP*vec4(p, 1.), a1 = VP*vec4(b, 1.); q = position.xy; float r = length(p - eye); al = (.14 + .44*j.z*j.z)*ss(1.0, 2.6, r)*ss(13., 7., r)*wet; if(a0.w < .3 || a1.w < .3){ gl_Position = vec4(3.); return; } vec2 s0 = a0.xy/a0.w, s1 = a1.xy/a1.w; vec2 d = (s1 - s0)*res; vec2 t = normalize(d + 1e-4), nn = vec2(-t.y, t.x); float w = max(.7, res.y*.0021/a0.w); vec2 c = mix(s0, s1, q.y*.5 + .5); c += nn*q.x*w*2./res; gl_Position = vec4(c, a0.z/a0.w, 1.); }`;
export const rainF = /* glsl */`in vec2 q; in float al; out vec4 frag; void main(){ frag = vec4(skyCol*vec3(.86, .92, .97), al*(1. - q.x*q.x)*ss(-1., -.2, q.y)*ss(1., .3, q.y)); }`;
export const puffV = /* glsl */`in vec4 pA, pB, pC; out vec2 q; out vec4 m; out vec3 wp; uniform mat4 VP; void main(){ q = position.xy; m = pC; vec4 a = VP*vec4(pA.xyz, 1.); wp = pA.xyz; if(pB.w < .002 || a.w < .25){ gl_Position = vec4(3.); return; } vec4 b = VP*vec4(pA.xyz - pB.xyz*(pC.x < .5 ? .02 : .0), 1.); vec2 d = (a.xy/a.w - b.xy/b.w)*res*.5; float L = length(d); vec2 t = L > .5 ? d/L : vec2(0., 1.), n = vec2(-t.y, t.x); float r = pA.w*res.y/a.w; gl_Position = vec4(a.xy/a.w + (n*q.x*r + t*q.y*(r + L*.5))*2./res, a.z/a.w, 1.); m.w = pB.w; }`;
export const puffF = /* glsl */`in vec2 q; in vec4 m; in vec3 wp; out vec4 frag; uniform sampler2D depthT; uniform vec3 dustCol; uniform vec2 nf; void main(){ float r = dot(q, q); if(r > 1.) discard; float z = texture(depthT, gl_FragCoord.xy/res).r; float lz = nf.x*nf.y/(nf.y - z*(nf.y - nf.x)), pz = nf.x*nf.y/(nf.y - gl_FragCoord.z*(nf.y - nf.x)); if(pz > lz + .02) discard; if(m.x < .5){ vec3 c = skyCol*(.70 + .45*ss(-.2, .8, q.y + q.x*.4)); frag = vec4(c + sunCol*beam(wp)*.25, m.w*(1. - r)*.95); } else { vec2 u = q*1.7 + m.yz*9.; float f = N(u*2. + T*.2)*.55 + N(u*5.)*.3 + N(u*11.)*.15; vec3 c = mix(skyCol*.82, dustCol*(skyCol*.95 + sunCol*beam(wp)*.85), dustiness); frag = vec4(air(c, wp), m.w*pow(1. - r, 1.5)*(.2 + 1.5*f)*sat((lz - pz)*1.6)); } }`;

// ---------- the camera -----------------------------------------------------------------------------------------------
export const shutterF = /* glsl */`
in vec2 uv0; out vec4 frag; uniform sampler2D sceneT, depthT; uniform mat4 invVP, prevVP; uniform vec2 nf; uniform float shutter, dof, focus; uniform int taps;
float lin(float z){ return nf.x*nf.y/(nf.y - z*(nf.y - nf.x)); }
void main(){ vec4 a = texture(sceneT, uv0); float z = texture(depthT, uv0).r; float own = step(a.a, .75); vec4 w = invVP*vec4(uv0*2. - 1., z*2. - 1., 1.); w /= w.w; vec4 p = prevVP*w; vec2 mv = clamp((p.xy/p.w*.5 + .5 - uv0)*shutter*mix(.50, 1.05, ss(.10, .46, abs(uv0.x - .5))), vec2(-.075), vec2(.075))*(1. - own); float d = lin(z); float px = res.y/1080.;
  float far = ss(focus + 5., focus + 75., d)*5.5, near = ss(focus*.62, focus*.18, d)*11.; float coc = (far + near)*px*dof*(1. - own); float j = N(gl_FragCoord.xy*1.7 + fract(T*7.)*83.); vec3 sum = a.rgb; float ws = 1.; float n = float(taps);
  if(dot(mv*res, mv*res) > .25 || coc > .4) for(int i = 0; i < taps; i++){ float f = (float(i) + j)/n; float an = 2.39996*float(i) + 6.283*j; vec2 o = mv*(f - .5) + vec2(cos(an), sin(an))*sqrt(f)*coc/res; vec4 s = textureLod(sceneT, uv0 + o, 0.); float sd = lin(textureLod(depthT, uv0 + o, 0.).r); float k = step(.75, s.a)*(sd < d - 2.5 && coc < 1.5 ? .35 : 1.); k *= 1. + 1.2*ss(.8, 1., lum(s.rgb))*sat(coc*.3); sum += s.rgb*k; ws += k; }
  vec3 c = sum/ws; vec3 ray = w.xyz - eye; float L = min(length(ray), 70.); ray = normalize(ray); float sa = sat(dot(ray, sunDir));
  if(solar > .02){ float g = 0.; for(int i = 0; i < 7; i++){ float t = (float(i) + j)/7.; t = t*t; vec3 q = eye + ray*L*t; vec3 m = (sunM*vec4(q, 1.)).xyz*.5 + .5; g += texture(sunT, m)*ss(.5, .42, max(abs(m.x - .5), abs(m.y - .5))); } g /= 7.; c += sunCol*solar*g*(1. - exp(-L*.03))*(.045 + .24*pow(sa, 4.) + .30*pow(sa, 20.))*(1. - .75*own)*sat(haze*90.); }
  if(z < .99999 && d < 40.){ vec3 nn = normalize(cross(dFdx(w.xyz), dFdy(w.xyz))); if(dot(nn, w.xyz - eye) > 0.) nn = -nn; float oc = 0.; for(int i = 0; i < 6; i++){ float an = 1.047*float(i) + 6.283*j; vec2 o = vec2(cos(an), sin(an)*res.x/res.y)*clamp(.34/d, .003, .05)*(.3 + .7*fract(j + float(i)*.618)); float zz = texture(depthT, uv0 + o).r; vec4 q = invVP*vec4((uv0 + o)*2. - 1., zz*2. - 1., 1.); vec3 e = q.xyz/q.w - w.xyz; float l = length(e); oc += max(0., dot(e, nn)/max(l, .001) - .12)*ss(1.1, .15, l); } c *= 1. - min(.46, oc*.17)*ss(40., 22., d); }
  frag = vec4(c, 1.); }`;
export const postF = /* glsl */`
in vec2 uv0; out vec4 frag; uniform sampler2D lensT; uniform float splash, warmth, dropsOn;
void main(){ vec2 rel = uv0 - .5; vec2 p = rel*vec2(res.x/res.y, 1.); float rr = dot(p, p); vec2 st = .5 + rel*(.988 + .016*rr); vec2 bend = vec2(0.); float bead = 0., lit = 0.;
  if(wet > .02 && dropsOn > 0.) for(int k = 0; k < 2; k++){ float fr = k == 0 ? 7. : 15.; vec2 g = p*fr + float(k)*13.7; vec2 id = floor(g); vec4 h = textureLod(noiseT, (id + .5)/256., 0.); float cyc = T*(.10 + .12*h.x) + h.w; vec4 h2 = textureLod(noiseT, (id + floor(cyc)*vec2(17., 41.) + .5)/256., 0.); float ph = fract(cyc); vec2 q = fract(g) - .5 - (h2.xy - .5)*.55; q.y += .20*ph*ph*h2.w; float rad = (.03 + .15*h2.w*h2.w*h2.w); vec2 u = q/rad; u.y *= .86; float r = length(u); float on = step(1. - (.045 + .16*splash)*wet*(.35 + 1.5*ss(.1, .8, rr)), h2.z)*ss(0., .06, ph)*ss(1., .75, ph); float m = on*(1. - ss(.72, 1.08, r)); bend += u*m*vec2(.05, .085); bead = max(bead, m); lit += m*(bell(length(u - vec2(-.25, .45))/.34)*.45 - .22*ss(.2, .95, -u.y)); }
  vec3 a = textureLod(lensT, st + bend, bead*2.4).rgb; vec2 ca = rel*rr*.0016; a.r = mix(textureLod(lensT, st + ca, 0.).r, a.r, bead); a.b = mix(textureLod(lensT, st - ca, 0.).b, a.b, bead); a += lit*skyCol;
  vec3 soft = textureLod(lensT, st, 1.4).rgb; a += clamp((a - soft)*.24, -.05, .045)*(1. - bead); vec3 wide = textureLod(lensT, st, 4.).rgb, halo = textureLod(lensT, st, 6.).rgb; a += max(wide - .66, 0.)*.24 + max(halo - .56, 0.)*.22; a = mix(a, wide, .10*ss(.25, 1., rr)); a += (a - wide)*.055;
  vec3 met = textureLod(lensT, vec2(.5, .46), 9.).rgb; a *= clamp(1.14 - .42*(lum(met) - .36), .95, 1.20)*(1. - .46*rr*.62);
  float k = lum(a); float hot = ss(.12, .4, a.r - a.b)*ss(.08, .34, a.r - a.g); float green = ss(.01, .10, a.g - a.r)*ss(.01, .10, a.g - a.b); a = mix(a, a*vec3(.90, .955, 1.08), green*mix(1., .35, warmth)); a = mix(vec3(lum(a)), a, mix(.86, .93, warmth) + .13*hot);
  a *= mix(mix(vec3(.82, .97, 1.06), vec3(.945, 1.0, 1.035), warmth), mix(vec3(.985, 1.0, 1.012), vec3(1.05, 1.012, .925), warmth), ss(.10, .62, k)); a = max(vec3(0.), (a - .24)*mix(1.20, 1.12, warmth) + .215); a = mix(a, a*a*(3. - 2.*a), .13); a = min(a, .68) + .335*(1. - exp(-max(a - .68, 0.)*3.)); a += vec3(.008, .012, .015)*(1. - ss(0., .25, k));
  a += (textureLod(noiseT, (mod(floor(gl_FragCoord.xy) + floor(T*60.)*vec2(19., 7.), 256.) + .5)/256., 0.).g - .5)*.020*(1. - .5*k); frag = vec4(a, 1.); }`;
