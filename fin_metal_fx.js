/**
 * Vanilla port of metal-fx liquid metal ring (MIT, Jakub Antalik).
 * https://metal.jakubantalik.com — shared WebGL + per-button 2D compositing.
 */
(function (global) {
  "use strict";

  var CANONICAL_GL_SIZE = 512;
  var CANONICAL_PILL_W = 140;
  var CANONICAL_PILL_H = 40;
  var PILL_SHADER_SCALE = 1.6;
  var CIRCLE_SHADER_SCALE = 1.3;
  var FRAME_MS = 33;

  var PRESET = {
    colors: ["#000000", "#aae8ff", "#c5fe9e", "#f7888d", "#0d0d0d", "#fffdc3", "#007cff"],
    alphas: [1, 1, 1, 1, 1, 1, 1],
    direction: 80,
    speed: 1.2,
    intensity: 2,
    scale: 1.6,
    softness: 0.18,
    distortion: 0.3,
    complexity: 0.68,
    shape: 1,
    blur: 1,
    vignette: 0.26,
    vigOpacity: 0.6,
    shaderOpacity: 0.92,
  };

  var VERT = "attribute vec2 a_position;void main(){gl_Position=vec4(a_position,0.0,1.0);}";

  var FRAG = [
    "precision highp float;",
    "uniform vec2 u_resolution;uniform float u_time;",
    "uniform vec3 u_color1,u_color2,u_color3,u_color4,u_color5,u_color6,u_color7;",
    "uniform float u_alpha1,u_alpha2,u_alpha3,u_alpha4,u_alpha5,u_alpha6,u_alpha7;",
    "uniform float u_intensity,u_scale,u_direction,u_softness,u_distortion,u_complexity,u_shape;",
    "uniform float u_vignette,u_vigOpacity,u_blur,u_shaderOpacity;",
    "vec3 mod289(vec3 x){return x-floor(x*(1.0/289.0))*289.0;}",
    "vec2 mod289v2(vec2 x){return x-floor(x*(1.0/289.0))*289.0;}",
    "vec3 permute(vec3 x){return mod289((x*34.0+1.0)*x);}",
    "float snoise(vec2 v){const vec4 C=vec4(0.211324865405187,0.366025403784439,-0.577350269189626,0.024390243902439);",
    "vec2 i=floor(v+dot(v,C.yy));vec2 x0=v-i+dot(i,C.xx);vec2 i1=(x0.x>x0.y)?vec2(1.0,0.0):vec2(0.0,1.0);",
    "vec4 x12=x0.xyxy+C.xxzz;x12.xy-=i1;i=mod289v2(i);",
    "vec3 p=permute(permute(i.y+vec3(0.0,i1.y,1.0))+i.x+vec3(0.0,i1.x,1.0));",
    "vec3 m=max(0.5-vec3(dot(x0,x0),dot(x12.xy,x12.xy),dot(x12.zw,x12.zw)),0.0);m=m*m;m=m*m;",
    "vec3 x_=2.0*fract(p*C.www)-1.0;vec3 h=abs(x_)-0.5;vec3 ox=floor(x_+0.5);vec3 a0=x_-ox;",
    "m*=1.79284291400159-0.85373472095314*(a0*a0+h*h);vec3 g;g.x=a0.x*x0.x+h.x*x0.y;g.yz=a0.yz*x12.xz+h.yz*x12.yw;",
    "return 130.0*dot(m,g);}",
    "float fbm(vec2 p,float oct){float val=0.0,amp=0.5;int n=int(oct);",
    "for(int i=0;i<7;i++){if(i>=n)break;val+=amp*snoise(p);p*=2.0;amp*=0.5;}return val;}",
    "float nfbm(vec2 p){return fbm(p,3.0+u_complexity*4.0);}",
    "vec3 palette(float t){t=clamp(t,0.0,1.0);t=t*t*(3.0-2.0*t);float k=64.0;",
    "float w1=u_alpha1*exp(-k*t*t),w2=u_alpha2*exp(-k*(t-0.25)*(t-0.25)),w3=u_alpha3*exp(-k*(t-0.5)*(t-0.5)),",
    "w4=u_alpha4*exp(-k*(t-0.75)*(t-0.75)),w5=u_alpha5*exp(-k*(t-1.0)*(t-1.0));",
    "float total=w1+w2+w3+w4+w5+0.0001;return(u_color1*w1+u_color2*w2+u_color3*w3+u_color4*w4+u_color5*w5)/total;}",
    "vec2 warp(vec2 p,float t){float str=u_distortion*2.0;return vec2(nfbm(p+vec2(t*0.1,0.0)),nfbm(p+vec2(0.0,t*0.12)+5.0))*str;}",
    "vec3 computeEffect(vec2 uv,float aspect,float t,float dist,float cpx){",
    "vec2 p=(uv-0.5)*u_scale;p.x*=aspect;p+=vec2(cos(u_direction),sin(u_direction))*t*0.15;",
    "float freq=3.0+cpx*8.0,val=0.0;val+=sin(p.x*freq+t);val+=sin(p.y*freq+t*1.3);",
    "val+=sin((p.x+p.y)*freq*0.7+t*0.7);val+=sin(length(p)*freq*0.8-t*1.5);vec2 w=warp(p,t);",
    "val+=(w.x+w.y)*dist;val=val*0.2*u_intensity+0.5;return palette(clamp(val,0.0,1.0));}",
    "void main(){vec2 uv=gl_FragCoord.xy/u_resolution;float aspect=u_resolution.x/u_resolution.y;",
    "float t=u_time,dist=u_distortion,cpx=u_complexity;vec3 col;",
    "if(u_blur<0.01){col=computeEffect(uv,aspect,t,dist,cpx);}else{float r=u_blur*0.02;",
    "col=computeEffect(uv,aspect,t,dist,cpx)*0.4;col+=computeEffect(uv+vec2(r,0.0),aspect,t,dist,cpx)*0.15;",
    "col+=computeEffect(uv+vec2(-r,0.0),aspect,t,dist,cpx)*0.15;col+=computeEffect(uv+vec2(0.0,r),aspect,t,dist,cpx)*0.15;",
    "col+=computeEffect(uv+vec2(0.0,-r),aspect,t,dist,cpx)*0.15;}",
    "col=pow(col,vec3(1.3));float edgeDist=min(min(uv.x,1.0-uv.x),min(uv.y,1.0-uv.y));",
    "float vigPx=40.0/min(u_resolution.x,u_resolution.y);float vigRange=vigPx*(1.0+u_vignette*3.0);",
    "float vig=edgeDist*edgeDist/(vigRange*vigRange);vig=smoothstep(0.0,1.0,vig);",
    "col*=mix(1.0,vig,u_vignette*u_vigOpacity);",
    "gl_FragColor=vec4(col,u_shaderOpacity);}",
  ].join("");

  var SHARED = null;
  var wrapMap = new WeakMap();
  var reflectionTargets = [];

  var REF_RANGE = 12;
  var REF_ATTACH = 32;
  var REF_OVERLAP = 1;
  var REF_BASE_ALPHA = 0.55;
  var REF_BOOST_ALPHA = 1.0;
  var REF_GRAD_NEAR = 1.0;
  var REF_GRAD_MID = 0.85;
  var REF_GRAD_FAR = 0.0;
  var REF_INTENSITY = 1.3;
  var REF_MAX_ALPHA = 3.6;
  var REF_GLOBAL = 0.7;
  var REF_STROKE_EXTRA = 0.52;
  var REF_DRAW_W = 235;
  var REF_FILL_EXTRA = 2.535;
  var REF_FILL_MUL = 0.7;
  var REF_CIRCLE_ATT = 0.5;

  function shortestRectDistance(a, b) {
    var dx = Math.max(a.left - b.right, b.left - a.right, 0);
    var dy = Math.max(a.top - b.bottom, b.top - a.bottom, 0);
    return Math.sqrt(dx * dx + dy * dy);
  }

  function isHorizontalNeighbour(a, b) {
    var overlap = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
    if (overlap < REF_OVERLAP) return false;
    var gap = Math.max(a.left - b.right, b.left - a.right, 0);
    return gap <= REF_ATTACH;
  }

  function roundRectPath(ctx, x, y, w, h, r) {
    var rr = Math.max(0, Math.min(r, w * 0.5, h * 0.5));
    if (ctx.roundRect) { ctx.roundRect(x, y, w, h, rr); return; }
    ctx.moveTo(x + rr, y);
    ctx.lineTo(x + w - rr, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + rr);
    ctx.lineTo(x + w, y + h - rr);
    ctx.quadraticCurveTo(x + w, y + h, x + w - rr, y + h);
    ctx.lineTo(x + rr, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - rr);
    ctx.lineTo(x, y + rr);
    ctx.quadraticCurveTo(x, y, x + rr, y);
  }

  function drawSource(ctx, src, sw, sh, dst) {
    if (!dst.flipX && !dst.flipY) {
      ctx.drawImage(src, 0, 0, sw, sh, dst.x, dst.y, dst.w, dst.h);
      return;
    }
    ctx.save();
    if (dst.flipX) { ctx.translate(dst.x + dst.w, 0); ctx.scale(-1, 1); }
    if (dst.flipY) { ctx.translate(0, dst.y + dst.h); ctx.scale(1, -1); }
    ctx.drawImage(src, 0, 0, sw, sh, dst.flipX ? 0 : dst.x, dst.flipY ? 0 : dst.y, dst.w, dst.h);
    ctx.restore();
  }

  function readCornerRadius(el) {
    var input = el.querySelector("input,button") || el;
    var br = parseFloat(getComputedStyle(input).borderTopLeftRadius);
    return Number.isFinite(br) && br > 0 ? br : 20;
  }

  function removeReflectionTarget(el) {
    for (var i = reflectionTargets.length - 1; i >= 0; i--) {
      var t = reflectionTargets[i];
      if (t.el !== el) continue;
      if (t.wrap && t.wrap.parentNode === el) el.removeChild(t.wrap);
      reflectionTargets.splice(i, 1);
      return;
    }
  }

  function addReflectionTarget(el, inst, anchorEl) {
    for (var i = 0; i < reflectionTargets.length; i++) {
      if (reflectionTargets[i].el === el) return reflectionTargets[i];
    }
    var wrap = document.createElement("div");
    wrap.className = "fin-metal-reflection-layer";
    wrap.setAttribute("aria-hidden", "true");
    var canvas = document.createElement("canvas");
    canvas.className = "fin-metal-reflection-fill";
    var strokeCanvas = document.createElement("canvas");
    strokeCanvas.className = "fin-metal-reflection-stroke";
    var ctx = canvas.getContext("2d", { alpha: true });
    var strokeCtx = strokeCanvas.getContext("2d", { alpha: true });
    if (!ctx || !strokeCtx) return null;
    wrap.appendChild(canvas);
    wrap.appendChild(strokeCanvas);
    var cs = getComputedStyle(el);
    if (cs.position === "static") el.style.position = "relative";
    if (cs.isolation !== "isolate") el.style.isolation = "isolate";
    el.appendChild(wrap);
    var target = {
      el: el, inst: inst, anchorEl: anchorEl,
      thin: el.getAttribute("data-metal-reflect") === "thin",
      wrap: wrap, canvas: canvas, ctx: ctx,
      strokeCanvas: strokeCanvas, strokeCtx: strokeCtx,
      cornerRadius: readCornerRadius(el),
    };
    reflectionTargets.push(target);
    return target;
  }

  function maskedFillPasses(ctx, src, sw, sh, tw, th, totalAlpha, grad, dst, fillBox, dpr) {
    var fillBand = Math.max(1, Math.round((REF_RANGE + 12) * dpr));
    var remaining = Math.max(0, totalAlpha);
    var first = true;
    for (var i = 0; i < 3 && remaining > 1e-4; i++) {
      var a = Math.min(1, remaining);
      ctx.save();
      ctx.beginPath();
      roundRectPath(ctx, fillBox.x, fillBox.y, fillBox.w, fillBox.h, fillBox.r);
      roundRectPath(ctx, fillBox.x + fillBand, fillBox.y + fillBand, fillBox.w - 2 * fillBand, fillBox.h - 2 * fillBand, Math.max(0, fillBox.r - fillBand));
      ctx.clip("evenodd");
      ctx.globalCompositeOperation = first ? "source-over" : "lighter";
      first = false;
      ctx.globalAlpha = a;
      drawSource(ctx, src, sw, sh, dst);
      ctx.globalAlpha = 1;
      ctx.globalCompositeOperation = "destination-in";
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, tw, th);
      ctx.restore();
      remaining -= a;
    }
  }

  function maskedStrokePasses(ctx, src, sw, sh, tw, th, strokeBox, intensity, strokeBand, grad, dst) {
    var remaining = intensity * REF_STROKE_EXTRA;
    var first = true;
    for (var i = 0; i < 3 && remaining > 1e-4; i++) {
      var a = Math.min(1, remaining);
      ctx.save();
      ctx.beginPath();
      roundRectPath(ctx, strokeBox.x, strokeBox.y, strokeBox.w, strokeBox.h, strokeBox.r);
      roundRectPath(ctx, strokeBox.x + strokeBand, strokeBox.y + strokeBand, strokeBox.w - 2 * strokeBand, strokeBox.h - 2 * strokeBand, Math.max(0, strokeBox.r - strokeBand));
      ctx.clip("evenodd");
      ctx.globalCompositeOperation = first ? "source-over" : "lighter";
      first = false;
      ctx.globalAlpha = a;
      drawSource(ctx, src, sw, sh, dst);
      ctx.globalAlpha = 1;
      ctx.globalCompositeOperation = "destination-in";
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, tw, th);
      ctx.restore();
      remaining -= a;
    }
  }

  function paintReflections() {
    if (!reflectionTargets.length) return;
    try {
    var dpr = global.devicePixelRatio || 1;
    var anchorRects = new Map();

    reflectionTargets.forEach(function (t) {
      var tRect = t.el.getBoundingClientRect();
      var aRect = anchorRects.get(t.anchorEl);
      if (!aRect) {
        aRect = t.anchorEl.getBoundingClientRect();
        anchorRects.set(t.anchorEl, aRect);
      }
      if (tRect.width < 1 || tRect.height < 1) return;
      if (aRect.width < 1 || aRect.height < 1) return;
      if (!isHorizontalNeighbour(aRect, tRect)) {
        if (t.canvas.width !== 1) { t.canvas.width = 1; t.canvas.height = 1; }
        if (t.strokeCanvas.width !== 1) { t.strokeCanvas.width = 1; t.strokeCanvas.height = 1; }
        return;
      }

      var anchorCanvas = t.inst.canvas;
      var sw = anchorCanvas.width | 0;
      var sh = anchorCanvas.height | 0;
      if (sw < 4 || sh < 4) return;

      var acx = (aRect.left + aRect.right) * 0.5;
      var tcx = (tRect.left + tRect.right) * 0.5;
      var dx = acx - tcx;
      var dist = shortestRectDistance(aRect, tRect);
      var proximity = 1 - Math.min(1, dist / REF_RANGE);
      proximity = proximity * proximity * (3 - 2 * proximity);
      var intensity = REF_BASE_ALPHA + (REF_BOOST_ALPHA - REF_BASE_ALPHA) * proximity;
      var reflectionAlpha = Math.min(REF_MAX_ALPHA, intensity * REF_INTENSITY * REF_GLOBAL);
      var overscan = 2;
      t.wrap.style.inset = (-overscan) + "px";
      t.wrap.style.borderRadius = t.cornerRadius + "px";

      var tw = Math.max(1, Math.round((tRect.width + overscan * 2) * dpr));
      var th = Math.max(1, Math.round((tRect.height + overscan * 2) * dpr));
      if (t.canvas.width !== tw) t.canvas.width = tw;
      if (t.canvas.height !== th) t.canvas.height = th;
      if (t.strokeCanvas.width !== tw) t.strokeCanvas.width = tw;
      if (t.strokeCanvas.height !== th) t.strokeCanvas.height = th;

      var ctx = t.ctx;
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.clearRect(0, 0, tw, th);
      var strokeCtx = t.strokeCtx;
      strokeCtx.setTransform(1, 0, 0, 1, 0, 0);
      strokeCtx.clearRect(0, 0, tw, th);

      var bandDev = Math.min(REF_RANGE * dpr, Math.max(tw, th));
      var g0x = dx > 0 ? tw : 0;
      var g1x = dx > 0 ? tw - bandDev : bandDev;
      var grad = ctx.createLinearGradient(g0x, th * 0.5, g1x, th * 0.5);
      grad.addColorStop(0, "rgba(0,0,0," + REF_GRAD_NEAR + ")");
      grad.addColorStop(0.5, "rgba(0,0,0," + REF_GRAD_MID + ")");
      grad.addColorStop(1, "rgba(0,0,0," + REF_GRAD_FAR + ")");

      var anchorCssW = sw / dpr;
      var overlapTop = Math.max(aRect.top, tRect.top);
      var overlapBot = Math.min(aRect.bottom, tRect.bottom);
      var strokeBox = { x: 0, y: 0, w: tw, h: th, r: Math.max(0, t.cornerRadius * dpr) };
      var strokeBand = Math.max(1, Math.round(dpr));

      if (t.thin) {
        ctx.clearRect(0, 0, tw, th);
        var thinBoost = reflectionAlpha * 1.32;
        var thinWdpr = Math.max(1, Math.round(50 * dpr));
        var thinDst = {
          x: dx > 0 ? tw - thinWdpr : 0,
          y: Math.round((overlapTop - tRect.top + overscan) * dpr),
          w: thinWdpr,
          h: Math.max(1, Math.round((overlapBot - overlapTop) * dpr)),
          flipX: true,
          flipY: false,
        };
        var thinAlpha = Math.min(1.45, thinBoost);
        strokeCtx.save();
        strokeCtx.globalAlpha = thinAlpha;
        strokeCtx.globalCompositeOperation = "lighter";
        drawSource(strokeCtx, anchorCanvas, sw, sh, thinDst);
        strokeCtx.globalCompositeOperation = "destination-in";
        strokeCtx.fillStyle = grad;
        strokeCtx.fillRect(0, 0, tw, th);
        strokeCtx.restore();
        var bloomWdpr = Math.max(1, Math.round(72 * dpr));
        var bloomDst = {
          x: dx > 0 ? tw - bloomWdpr : 0,
          y: thinDst.y,
          w: bloomWdpr,
          h: thinDst.h,
          flipX: true,
          flipY: false,
        };
        strokeCtx.save();
        strokeCtx.globalAlpha = Math.min(0.88, thinAlpha * 0.52);
        strokeCtx.globalCompositeOperation = "lighter";
        drawSource(strokeCtx, anchorCanvas, sw, sh, bloomDst);
        strokeCtx.globalCompositeOperation = "destination-in";
        strokeCtx.fillStyle = grad;
        strokeCtx.fillRect(0, 0, tw, th);
        strokeCtx.restore();
        var hairBand = Math.max(1, Math.round(1.2 * dpr));
        maskedStrokePasses(strokeCtx, anchorCanvas, sw, sh, tw, th, strokeBox, thinBoost * 0.36, hairBand, grad, thinDst);
        return;
      }

      var refWdpr = Math.max(1, Math.round(REF_DRAW_W * Math.max(0.1, anchorCssW / 140) * dpr));
      var dst = {
        x: dx > 0 ? tw - refWdpr : 0,
        y: Math.round((overlapTop - tRect.top + overscan) * dpr),
        w: refWdpr,
        h: Math.max(1, Math.round((overlapBot - overlapTop) * dpr)),
        flipX: true,
        flipY: false,
      };
      var fillAlpha = Math.min(REF_MAX_ALPHA, reflectionAlpha * REF_FILL_EXTRA * REF_FILL_MUL * REF_CIRCLE_ATT);
      maskedFillPasses(ctx, anchorCanvas, sw, sh, tw, th, fillAlpha, grad, dst, strokeBox, dpr);
      maskedStrokePasses(strokeCtx, anchorCanvas, sw, sh, tw, th, strokeBox, reflectionAlpha, strokeBand, grad, dst);
    });
    } catch (e) { /* reflection optional */ }
  }

  function clearReflections(root) {
    if (!root) {
      reflectionTargets.slice().forEach(function (t) { removeReflectionTarget(t.el); });
      return;
    }
    root.querySelectorAll("[data-metal-reflect]").forEach(removeReflectionTarget);
  }

  function linkReflections(root) {
    clearReflections(root);
    var anchorWrap = root.querySelector(".fin-dock__form .fin-metal-wrap") || root.querySelector(".fin-metal-wrap");
    if (!anchorWrap) return;
    var inst = wrapMap.get(anchorWrap) || mountWrap(anchorWrap);
    if (!inst) return;
    var scope = anchorWrap.closest(".fin-dock__form") || root;
    scope.querySelectorAll("[data-metal-reflect]").forEach(function (el) {
      addReflectionTarget(el, inst, anchorWrap);
    });
  }

  function relink(root) {
    linkReflections(root);
    paintReflections();
  }

  function hexToRgb(hex) {
    var h = hex.replace("#", "");
    if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
    return [
      parseInt(h.slice(0, 2), 16) / 255,
      parseInt(h.slice(2, 4), 16) / 255,
      parseInt(h.slice(4, 6), 16) / 255,
    ];
  }

  function compile(gl, type, src) {
    var sh = gl.createShader(type);
    gl.shaderSource(sh, src);
    gl.compileShader(sh);
    if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) {
      throw new Error(gl.getShaderInfoLog(sh) || "shader compile failed");
    }
    return sh;
  }

  function ensureShared() {
    if (SHARED) return SHARED;
    var dpr = Math.min(2, global.devicePixelRatio || 1);
    var size = Math.round(CANONICAL_GL_SIZE * dpr);
    var canvas = document.createElement("canvas");
    canvas.width = size;
    canvas.height = size;
    canvas.style.cssText = "position:fixed;left:-9999px;top:0;width:1px;height:1px;opacity:0;pointer-events:none;";
    document.body.appendChild(canvas);
    var gl = canvas.getContext("webgl", { alpha: true, premultipliedAlpha: false, antialias: false, preserveDrawingBuffer: true });
    if (!gl) return null;
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    var prog = gl.createProgram();
    gl.attachShader(prog, compile(gl, gl.VERTEX_SHADER, VERT));
    gl.attachShader(prog, compile(gl, gl.FRAGMENT_SHADER, FRAG));
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return null;
    gl.useProgram(prog);
    var buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, -1, 1, 1, -1, 1, 1]), gl.STATIC_DRAW);
    var pos = gl.getAttribLocation(prog, "a_position");
    gl.enableVertexAttribArray(pos);
    gl.vertexAttribPointer(pos, 2, gl.FLOAT, false, 0, 0);
    var names = [
      "u_resolution", "u_time", "u_color1", "u_color2", "u_color3", "u_color4", "u_color5", "u_color6", "u_color7",
      "u_alpha1", "u_alpha2", "u_alpha3", "u_alpha4", "u_alpha5", "u_alpha6", "u_alpha7",
      "u_intensity", "u_scale", "u_direction", "u_softness", "u_distortion", "u_complexity", "u_shape",
      "u_vignette", "u_vigOpacity", "u_blur", "u_shaderOpacity",
    ];
    var uniforms = {};
    for (var i = 0; i < names.length; i++) uniforms[names[i]] = gl.getUniformLocation(prog, names[i]);
    SHARED = {
      glCanvas: canvas, gl: gl, program: prog, uniforms: uniforms,
      startMs: performance.now(), rafId: 0, lastMs: 0, instances: new Set(), presetDirty: true,
    };
    return SHARED;
  }

  function uploadPreset(s) {
    var gl = s.gl, u = s.uniforms, p = PRESET;
    gl.uniform2f(u.u_resolution, s.glCanvas.width, s.glCanvas.height);
    for (var i = 0; i < 7; i++) {
      var rgb = hexToRgb(p.colors[i]);
      gl.uniform3f(u["u_color" + (i + 1)], rgb[0], rgb[1], rgb[2]);
      gl.uniform1f(u["u_alpha" + (i + 1)], p.alphas[i]);
    }
    gl.uniform1f(u.u_intensity, p.intensity);
    gl.uniform1f(u.u_scale, p.scale);
    gl.uniform1f(u.u_direction, (p.direction * Math.PI) / 180);
    gl.uniform1f(u.u_softness, p.softness);
    gl.uniform1f(u.u_distortion, p.distortion);
    gl.uniform1f(u.u_complexity, p.complexity);
    gl.uniform1f(u.u_shape, p.shape);
    gl.uniform1f(u.u_vignette, p.vignette);
    gl.uniform1f(u.u_vigOpacity, p.vigOpacity);
    gl.uniform1f(u.u_blur, p.blur);
    gl.uniform1f(u.u_shaderOpacity, p.shaderOpacity);
    s.presetDirty = false;
  }

  function resizeInst(inst) {
    inst.dpr = global.devicePixelRatio || 1;
    var w = Math.max(1, Math.round(inst.cssW * inst.dpr));
    var h = Math.max(1, Math.round(inst.cssH * inst.dpr));
    if (inst.canvas.width !== w) inst.canvas.width = w;
    if (inst.canvas.height !== h) inst.canvas.height = h;
  }

  function punchHole(inst) {
    var stroke = inst.ringPx * inst.dpr;
    var w = inst.canvas.width, h = inst.canvas.height;
    var innerR = Math.max(0, (inst.radius - inst.ringPx) * inst.dpr);
    var ctx = inst.ctx;
    ctx.save();
    ctx.globalCompositeOperation = "destination-out";
    ctx.fillStyle = "#000";
    ctx.beginPath();
    if (ctx.roundRect) ctx.roundRect(stroke, stroke, w - 2 * stroke, h - 2 * stroke, innerR);
    else ctx.rect(stroke, stroke, w - 2 * stroke, h - 2 * stroke);
    ctx.fill();
    ctx.restore();
  }

  function copyToInst(inst, src) {
    var dpr = inst.dpr, dw = inst.canvas.width, dh = inst.canvas.height;
    if (dw < 1 || dh < 1) return;
    var cw = src.width, ch = src.height;
    var bdW = CANONICAL_PILL_W * dpr, bdH = CANONICAL_PILL_H * dpr;
    var srcW = (dw * (cw / bdW)) / inst.shaderScale;
    var srcH = (dh * (ch / bdH)) / inst.shaderScale;
    if (srcW > cw) srcW = cw;
    if (srcH > ch) srcH = ch;
    var sx = Math.max(0, (cw - srcW) / 2);
    var sy = Math.max(0, (ch - srcH) / 2);
    inst.ctx.clearRect(0, 0, dw, dh);
    inst.ctx.globalAlpha = inst.strength;
    inst.ctx.drawImage(src, sx, sy, srcW, srcH, 0, 0, dw, dh);
    inst.ctx.globalAlpha = 1;
    punchHole(inst);
  }

  function tick(now) {
    var s = SHARED;
    if (!s || !s.instances.size) {
      if (s) s.rafId = 0;
      return;
    }
    s.rafId = requestAnimationFrame(tick);
    if (now - s.lastMs < FRAME_MS) return;
    s.lastMs = now;
    var gl = s.gl;
    if (s.presetDirty) uploadPreset(s);
    var t = ((now - s.startMs) / 1000) * PRESET.speed;
    gl.viewport(0, 0, s.glCanvas.width, s.glCanvas.height);
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT);
    gl.uniform1f(s.uniforms.u_time, t);
    gl.drawArrays(gl.TRIANGLES, 0, 6);
    s.instances.forEach(function (inst) {
      if (inst.visible) copyToInst(inst, s.glCanvas);
    });
    paintReflections();
  }

  function startLoop() {
    if (!SHARED || SHARED.rafId) return;
    SHARED.rafId = requestAnimationFrame(tick);
  }

  function measureWrap(wrap) {
    var rect = wrap.getBoundingClientRect();
    var cssW = Math.max(1, Math.round(rect.width));
    var cssH = Math.max(1, Math.round(rect.height));
    var variant = wrap.getAttribute("data-metal-variant") || "button";
    var child = wrap.querySelector(".fin-metal-inner > *");
    var radius = 16;
    if (child) {
      var br = parseFloat(getComputedStyle(child).borderTopLeftRadius);
      if (Number.isFinite(br) && br > 0) radius = br;
    }
    if (variant === "circle") radius = Math.min(cssW, cssH) / 2;
    radius = Math.min(radius, Math.min(cssW, cssH) / 2);
    return { cssW: cssW, cssH: cssH, radius: radius, variant: variant };
  }

  function mountWrap(wrap) {
    try {
    if (wrapMap.has(wrap)) return wrapMap.get(wrap);
    var s = ensureShared();
    if (!s) return null;
    var canvas = wrap.querySelector(".fin-metal-canvas");
    if (!canvas) return null;
    var ctx = canvas.getContext("2d", { alpha: true });
    if (!ctx) return null;
    var m = measureWrap(wrap);
    var inst = {
      wrap: wrap, canvas: canvas, ctx: ctx,
      cssW: m.cssW, cssH: m.cssH, radius: m.radius,
      kind: m.variant === "circle" ? "circle" : "pill",
      ringPx: m.variant === "circle" ? 2 : 1,
      shaderScale: m.variant === "circle" ? CIRCLE_SHADER_SCALE : PILL_SHADER_SCALE,
      strength: parseFloat(wrap.getAttribute("data-metal-strength") || "0.88"),
      visible: true, dpr: 1,
    };
    resizeInst(inst);
    wrap.style.setProperty("--fin-metal-r", inst.radius + "px");
    s.instances.add(inst);
    wrapMap.set(wrap, inst);
    startLoop();
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { inst.visible = e.isIntersecting; });
    }, { rootMargin: "64px" });
    io.observe(wrap);
    var ro = new ResizeObserver(function () {
      var next = measureWrap(wrap);
      inst.cssW = next.cssW;
      inst.cssH = next.cssH;
      inst.radius = next.radius;
      wrap.style.setProperty("--fin-metal-r", inst.radius + "px");
      resizeInst(inst);
    });
    ro.observe(wrap);
    inst._io = io;
    inst._ro = ro;
    return inst;
    } catch (e) {
      return null;
    }
  }

  function sync(root) {
    if (!root) return;
    try {
      root.querySelectorAll(".fin-metal-wrap").forEach(function (wrap) {
        mountWrap(wrap);
      });
      relink(root);
      global.requestAnimationFrame(function () { relink(root); });
      global.setTimeout(function () { relink(root); }, 120);
      global.setTimeout(function () { relink(root); }, 320);
    } catch (e) { /* metal fx optional */ }
  }

  function destroy(root) {
    if (!root) return;
    try {
    clearReflections(root);
    if (!SHARED) return;
    root.querySelectorAll(".fin-metal-wrap").forEach(function (wrap) {
      var inst = wrapMap.get(wrap);
      if (!inst) return;
      inst._io && inst._io.disconnect();
      inst._ro && inst._ro.disconnect();
      SHARED.instances.delete(inst);
      wrapMap.delete(wrap);
    });
    } catch (e) { /* ignore */ }
  }

  global.FinMetalFx = { sync: sync, destroy: destroy, ensureShared: ensureShared, repaint: paintReflections };
})(window);
