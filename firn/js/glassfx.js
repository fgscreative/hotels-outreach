// Firn glass: liquid glass letters (or a droplet) that refract the picture beneath them,
// with chromatic edges and slow moving light. Own code, WebGL1, no dependencies.
// glass({parent, before, z, source, mask, scale, live}) -> {render, kill, el}
//   source(): {el: HTMLImageElement|HTMLCanvasElement, rect: DOMRect, fit: 'cover'|'fill', key}
//   mask(ctx, s, host): draw white shapes; client px -> mask px = (x - host.left) * s
const VS = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
const FS = `precision highp float;
uniform sampler2D uSrc,uMask,uH;uniform vec2 uRes,uMRes;uniform vec4 uHost,uSR;uniform vec2 uCov;uniform float uT,uRefr,uBump,uTint,uAlpha;
uniform vec3 uC1,uC2,uC3;
vec3 src(vec2 c){vec2 uv=(c-uSR.xy)/uSR.zw;uv=(uv-.5)*uCov+.5;return texture2D(uSrc,clamp(uv,.001,.999)).rgb;}
void main(){vec2 cuv=vec2(gl_FragCoord.x,uRes.y-gl_FragCoord.y)/uRes;
 float m=texture2D(uMask,cuv).r;if(m<.004){gl_FragColor=vec4(0.);return;}
 vec2 c=uHost.xy+cuv*uHost.zw;vec2 tx=1./uMRes;
 float h=texture2D(uH,cuv).r;
 float hl=texture2D(uH,cuv-vec2(tx.x,0.)).r,hr=texture2D(uH,cuv+vec2(tx.x,0.)).r,hu=texture2D(uH,cuv-vec2(0.,tx.y)).r,hd=texture2D(uH,cuv+vec2(0.,tx.y)).r;
 vec3 n=normalize(vec3((hl-hr)*uBump,(hu-hd)*uBump,1.));
 vec2 o=-n.xy*uRefr*(.55+.45*h);
 vec3 col;col.r=src(c+o*.78).r;col.g=src(c+o).g;col.b=src(c+o*1.26).b;
 vec2 j=vec2(1.6,0.);col=col*.6+.1*(src(c+o+j.xy)+src(c+o-j.xy)+src(c+o+j.yx)+src(c+o-j.yx));
 float t=uT;vec3 L1=normalize(vec3(cos(t*.42),sin(t*.42),.55)),L2=normalize(vec3(cos(t*.31+2.3),sin(t*.31+2.3),.45)),L3=normalize(vec3(-.4,-.7,.6));
 float s1=pow(max(dot(n,L1),0.),36.),s2=pow(max(dot(n,L2),0.),22.),s3=pow(max(dot(n,L3),0.),60.);
 float rim=smoothstep(.05,.75,1.-n.z);
 col=col*(1.04-.08*rim)+uC1*s1*.85+uC2*s2*.7+uC3*(s3*.9+rim*.18);
 col=mix(col,uC3,uTint*(.35+.65*h));
 float a=smoothstep(0.,.55,m)*uAlpha;gl_FragColor=vec4(col*a,a);}`;
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);
export function glass(o) {
  const cv = document.createElement('canvas');
  cv.className = 'gfx';cv.setAttribute('aria-hidden', 'true');
  cv.style.cssText = `position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none;z-index:${o.z ?? 2}`;
  o.parent.insertBefore(cv, o.before || null);
  const gl = cv.getContext('webgl', { premultipliedAlpha: true, alpha: true, antialias: false });
  if (!gl) { cv.remove(); return null; }
  const sh = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x)); return x; };
  const pr = gl.createProgram();gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS));gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS));gl.linkProgram(pr);gl.useProgram(pr);
  const b = gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER, b);gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const lp = gl.getAttribLocation(pr, 'p');gl.enableVertexAttribArray(lp);gl.vertexAttribPointer(lp, 2, gl.FLOAT, false, 0, 0);
  const U = n => gl.getUniformLocation(pr, n);
  const tex = u => { const t = gl.createTexture();gl.activeTexture(gl.TEXTURE0 + u);gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);return t; };
  const tS = tex(0), tM = tex(1), tH = tex(2);
  gl.uniform1i(U('uSrc'), 0);gl.uniform1i(U('uMask'), 1);gl.uniform1i(U('uH'), 2);
  const P = Object.assign({ refr: 26, bump: 9, tint: .1, alpha: 1, c1: '#E39A4E', c2: '#9fc9d1', c3: '#E9EDF0', blur: 7 }, o.look || {});
  gl.uniform3fv(U('uC1'), hex(P.c1));gl.uniform3fv(U('uC2'), hex(P.c2));gl.uniform3fv(U('uC3'), hex(P.c3));
  const mc = document.createElement('canvas'), mx = mc.getContext('2d'), hc = document.createElement('canvas'), hx = hc.getContext('2d');
  const sc = document.createElement('canvas'), sx = sc.getContext('2d');
  let srcKey = null, vis = false, dead = false, lastSig = '', empty = true;
  const io = new IntersectionObserver(e => { vis = e[0].isIntersecting; }, { rootMargin: '100px' });io.observe(o.parent);
  function upload(t, unit, el) { gl.activeTexture(gl.TEXTURE0 + unit);gl.bindTexture(gl.TEXTURE_2D, t);gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, el); }
  function render(now) {
    if (dead || !vis) return;
    const pr0 = o.parent.getBoundingClientRect();const host = o.area ? o.area() : pr0;if (!host || host.width < 2 || host.height < 2) return;
    if (o.area) { const st = cv.style;st.left = (host.left - pr0.left) + 'px';st.top = (host.top - pr0.top) + 'px';st.width = host.width + 'px';st.height = host.height + 'px'; }
    const s = Math.min(devicePixelRatio || 1, 2) * (o.scale || .75);
    const W = Math.max(2, Math.round(host.width * s)), H = Math.max(2, Math.round(host.height * s));
    if (cv.width !== W || cv.height !== H) { cv.width = W;cv.height = H; }
    const ms = s * .5, MW = Math.max(2, Math.round(host.width * ms)), MH = Math.max(2, Math.round(host.height * ms));
    if (mc.width !== MW || mc.height !== MH) { mc.width = hc.width = MW;mc.height = hc.height = MH; }
    const sig = (o.sig ? o.sig(now) : Math.random()) + '|' + MW + 'x' + MH + '|' + Math.round(host.left) + ',' + Math.round(host.top);
    if (sig !== lastSig) {
      lastSig = sig;mx.setTransform(1, 0, 0, 1, 0, 0);mx.fillStyle = '#000';mx.fillRect(0, 0, MW, MH);mx.fillStyle = '#fff';
      empty = o.mask(mx, ms, host, now) === false;
      if (!empty) { hx.filter = 'none';hx.fillStyle = '#000';hx.fillRect(0, 0, MW, MH);hx.filter = `blur(${Math.max(1, P.blur * ms)}px)`;hx.drawImage(mc, 0, 0);hx.filter = 'none';
        upload(tM, 1, mc);upload(tH, 2, hc); }
    }
    if (empty) { gl.clearColor(0, 0, 0, 0);gl.clear(gl.COLOR_BUFFER_BIT);return; }
    const S = o.source();if (!S || !S.el) return;
    const r = S.rect;let el = S.el;
    if (S.key !== srcKey || o.live) {
      if (el instanceof HTMLCanvasElement) { // keep uploads small: half-size copy of a live canvas
        const k = Math.min(1, 1280 / el.width);sc.width = Math.max(2, Math.round(el.width * k));sc.height = Math.max(2, Math.round(el.height * k));sx.drawImage(el, 0, 0, sc.width, sc.height);el = sc;
      } else if (!el.complete || !el.naturalWidth) return;
      upload(tS, 0, el);srcKey = S.key;
    }
    let cov = [1, 1];
    if (S.fit === 'cover' && S.el.naturalWidth) { const ia = S.el.naturalWidth / S.el.naturalHeight, ra = r.width / r.height;cov = ia > ra ? [ra / ia, 1] : [1, ia / ra]; }
    gl.viewport(0, 0, W, H);gl.uniform2f(U('uRes'), W, H);gl.uniform2f(U('uMRes'), MW, MH);
    gl.uniform4f(U('uHost'), host.left, host.top, host.width, host.height);gl.uniform4f(U('uSR'), r.left, r.top, r.width, r.height);gl.uniform2f(U('uCov'), cov[0], cov[1]);
    gl.uniform1f(U('uT'), now / 1000);gl.uniform1f(U('uRefr'), P.refr);gl.uniform1f(U('uBump'), P.bump);gl.uniform1f(U('uTint'), P.tint);gl.uniform1f(U('uAlpha'), P.alpha);
    gl.clearColor(0, 0, 0, 0);gl.clear(gl.COLOR_BUFFER_BIT);gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  return { el: cv, render, kill() { dead = true;io.disconnect();cv.remove(); } };
}
// Draw the characters of a text element into a mask, following any per-character transforms and opacity.
export function textMask(el, ctx, s, host, clip) {
  const cs = getComputedStyle(el), fs = parseFloat(cs.fontSize);
  ctx.font = `${cs.fontWeight} ${fs * s}px ${cs.fontFamily}`;ctx.textBaseline = 'alphabetic';
  const m = ctx.measureText('H'), asc = m.fontBoundingBoxAscent / s, desc = m.fontBoundingBoxDescent / s;
  const up = cs.textTransform === 'uppercase';
  ctx.save();
  if (clip) { ctx.beginPath();const x = (clip.left - host.left) * s, y = (clip.top - host.top) * s;ctx.roundRect ? ctx.roundRect(x, y, clip.width * s, clip.height * s, (clip.r || 0) * s) : ctx.rect(x, y, clip.width * s, clip.height * s);ctx.clip(); }
  let n = 0;const rg = document.createRange();
  const walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);let tn;
  while ((tn = walk.nextNode())) {
    const t = tn.textContent;const par = tn.parentElement;let a = 1, e = par;
    while (e && e !== el.parentElement) { a *= parseFloat(getComputedStyle(e).opacity);e = e.parentElement; }
    if (a < .02) continue;ctx.globalAlpha = Math.min(1, a);
    for (let i = 0; i < t.length; i++) {
      const ch = up ? t[i].toUpperCase() : t[i];if (ch.trim() === '') continue;
      rg.setStart(tn, i);rg.setEnd(tn, i + 1);const r = rg.getBoundingClientRect();if (!r.width) continue;
      const base = r.top + (r.height - (asc + desc)) / 2 + asc;
      ctx.fillText(ch, (r.left - host.left) * s, (base - host.top) * s);n++;
    }
  }
  ctx.restore();ctx.globalAlpha = 1;return n > 0;
}
// Cheap signature of a text element's character boxes (skip mask work when nothing moved).
export function textSig(el) {
  let s = '';const rg = document.createRange();const walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);let tn;
  while ((tn = walk.nextNode())) { const par = tn.parentElement;s += getComputedStyle(par).opacity + ':';
    for (let i = 0; i < tn.textContent.length; i++) { rg.setStart(tn, i);rg.setEnd(tn, i + 1);const r = rg.getBoundingClientRect();s += (r.left * 2 | 0) + ',' + (r.top * 2 | 0) + ',' + (r.width | 0) + ';'; } }
  return s;
}
