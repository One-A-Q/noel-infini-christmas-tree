# -*- coding: utf-8 -*-
"""
Noel Infini — Python 点阵圣诞树生成器
按参考图算法生成 13 万+ 3D 点位，输出单文件 WebGL 交互页面。
"""
import math, random, struct, base64, os

random.seed(20261225)
PTS = []
STAR_PTS = []   # 五角星单独成组，渲染时始终正对镜头

def add(x, y, z, c, size, twinkle=0.0):
    PTS.append((x, y, z, c[0], c[1], c[2], size,
                random.random() * 6.28318530718, twinkle))

def add_star(x, y, z, c, size, twinkle=0.0):
    STAR_PTS.append((x, y, z, c[0], c[1], c[2], size,
                     random.random() * 6.28318530718, twinkle))

def mix(a, b, t):
    return a + (b - a) * t

def green_color(s, ft):
    v = max(0.0, min(1.0, s * 0.72 + ft * 0.20 + random.uniform(-0.14, 0.14)))
    if v < 0.45:
        u = v / 0.45
        return (int(mix(12, 38, u)), int(mix(88, 168, u)), int(mix(48, 92, u)))
    if v < 0.78:
        u = (v - 0.45) / 0.33
        return (int(mix(38, 92, u)), int(mix(168, 224, u)), int(mix(92, 140, u)))
    u = (v - 0.78) / 0.22
    return (int(mix(92, 178, u)), int(mix(224, 250, u)), int(mix(140, 190, u)))

GROUND_Y = -1.04   # 地面上移，树干随之缩短
BASE_Y = -0.86     # 树冠起点上移
TOP_Y = 1.30       # 树冠顶点上移
RMAX = 1.06

def build_branch(th, y0, L, ft):
    cs, sn = math.cos(th), math.sin(th)
    droop = 0.04 + 0.075 * (1 - ft)
    for i in range(36):
        s = i / 35
        rr = 0.035 + L * s
        yy = y0 - droop * s * s
        px, pz = rr * cs, rr * sn
        for k in range(3):
            j = 0.010 + 0.014 * s
            add(px + random.uniform(-j, j), yy + random.uniform(-j, j),
                pz + random.uniform(-j, j), green_color(s * 0.55, ft),
                0.6 + random.random() * 0.4, 0.20)
    for i in range(18):
        s = 0.12 + 0.86 * i / 17
        rr = 0.035 + L * s
        yy = y0 - droop * s * s
        cx, cz = rr * cs, rr * sn
        for side in (-1, 1):
            px, pz = -sn * side, cs * side
            tl = (0.10 + 0.16 * (1 - ft)) * (0.55 + 0.45 * math.sin(math.pi * s)) * (0.72 + 0.56 * random.random())
            for k in range(18):
                u = k / 17
                d = tl * u
                nx = cx + px * d + cs * random.uniform(-0.010, 0.010)
                nz = cz + pz * d + sn * random.uniform(-0.010, 0.010)
                ny = yy - 0.022 * u + random.uniform(-0.011, 0.011)
                add(nx, ny, nz, green_color(min(1.0, s * 0.72 + u * 0.32), ft),
                    0.55 + random.random() * 0.55, 0.30)
    for k in range(40):
        u = random.random()
        d = 0.09 * u
        add((0.035 + L) * cs + cs * d + random.uniform(-0.02, 0.02),
            y0 - droop + random.uniform(-0.03, 0.02),
            (0.035 + L) * sn + sn * d + random.uniform(-0.02, 0.02),
            green_color(1.0, ft), 0.7 + random.random() * 0.6, 0.35)

TIERS = 16
for t in range(TIERS):
    ft = t / (TIERS - 1)
    y = BASE_Y + (TOP_Y - BASE_Y) * ft
    R = RMAX * (1 - ft) ** 0.82 * (0.93 + 0.14 * random.random())
    n = int(7 + (1 - ft) * 4 + random.random() * 2)
    ph = t * 0.47
    for b in range(n):
        th = 2 * math.pi * b / n + ph + random.uniform(-0.07, 0.07)
        build_branch(th, y, R, ft)

for i in range(1700):
    y = random.uniform(GROUND_Y, -0.30)
    t = (y - GROUND_Y) / (-0.30 - GROUND_Y)
    r = 0.095 * (1 - 0.5 * t)
    a = random.random() * 6.283
    rr = r * (0.72 + 0.3 * random.random())
    c = (int(mix(52, 104, random.random())),
         int(mix(30, 62, random.random())),
         int(mix(16, 38, random.random())))
    if random.random() < 0.07:
        c = (255, 165, 66)
    add(rr * math.cos(a), y, rr * math.sin(a), c, 0.7 + random.random() * 0.9, 0.4)

def star_outline(a):
    p = a * 10
    idx = int(p) % 10
    f = p - int(p)
    r0 = 0.30 if idx % 2 == 0 else 0.125
    r1 = 0.30 if (idx + 1) % 2 == 0 else 0.125
    a0 = math.pi / 2 + idx * math.pi / 5
    a1 = math.pi / 2 + (idx + 1) * math.pi / 5
    return (mix(r0 * math.cos(a0), r1 * math.cos(a1), f),
            mix(r0 * math.sin(a0), r1 * math.sin(a1), f))

STAR_Y = 1.60
for k in range(3000):
    a = random.random()
    u = math.sqrt(random.random())
    ox, oy = star_outline(a)
    v = 0.55 + 0.45 * u + random.uniform(-0.10, 0.10)
    add_star(ox * u, STAR_Y + oy * u, random.gauss(0, 0.020),
        (255, int(mix(150, 238, v)), int(mix(50, 150, v))),
        0.9 + random.random() * 1.2, 0.7)
for k in range(1000):
    ox, oy = star_outline(random.random())
    add_star(ox, STAR_Y + oy, random.gauss(0, 0.012), (255, 245, 205),
        1.2 + random.random() * 0.9, 0.85)

LIGHT_COLS = [(255, 190, 90), (255, 240, 205), (255, 140, 60), (190, 255, 220), (255, 215, 150)]
for i in range(2400):
    ft = random.random() ** 0.72
    y = BASE_Y + (TOP_Y - BASE_Y) * ft
    R = RMAX * (1 - ft) ** 0.82
    th = random.random() * 2 * math.pi
    rr = R * (0.42 + 0.62 * random.random())
    add(rr * math.cos(th), y, rr * math.sin(th), random.choice(LIGHT_COLS),
        1.2 + random.random() * 1.7, 0.9)

for i in range(800):
    ft = random.random() ** 0.70
    y = BASE_Y + (TOP_Y - BASE_Y) * ft
    R = RMAX * (1 - ft) ** 0.82
    th = random.random() * 2 * math.pi
    rr = R * (0.35 + 0.70 * random.random())
    add(rr * math.cos(th), y, rr * math.sin(th), (215, 255, 235),
        1.1 + random.random() * 1.7, 0.95)

for i in range(700):
    a = random.random() * 6.283
    r = math.sqrt(random.random()) * 1.8
    c = random.choice([(120, 156, 180), (150, 185, 205), (190, 175, 140)])
    add(r * math.cos(a), GROUND_Y + random.random() * 0.03, r * math.sin(a),
        c, 0.4 + random.random() * 0.8, 0.7)

def pack(pts):
    buf = bytearray()
    for (x, y, z, r, g, b, size, phase, tw) in pts:
        buf += struct.pack('<hhhBBBBBB',
                           max(-32768, min(32767, int(x * 8192))),
                           max(-32768, min(32767, int(y * 8192))),
                           max(-32768, min(32767, int(z * 8192))),
                           r, g, b,
                           max(0, min(255, int(size * 32))),
                           max(0, min(255, int(phase / 6.28318530718 * 255))),
                           max(0, min(255, int(tw * 255))))
    return base64.b64encode(bytes(buf)).decode('ascii'), len(buf)

B64, nbytes = pack(PTS)
STAR_B64, nstar = pack(STAR_PTS)

TEMPLATE = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>Noël Infini · 荧光点阵圣诞树</title>
<style>
*{box-sizing:border-box}
html,body{height:100%;margin:0;background:#020406;overflow:hidden;color:#d9c08a;font-family:Arial,"Microsoft YaHei",sans-serif;user-select:none}
#gl{position:fixed;inset:0;width:100%;height:100%;display:block;touch-action:none;cursor:grab}
#gl.grabbing{cursor:grabbing}
.vig{position:fixed;inset:0;pointer-events:none;z-index:2;background:radial-gradient(ellipse at 50% 46%,transparent 34%,rgba(0,0,0,.62) 100%)}
.mist{position:fixed;left:-12%;right:-12%;bottom:-8%;height:30%;pointer-events:none;z-index:2;filter:blur(28px);background:radial-gradient(ellipse at 50% 100%,rgba(205,228,238,.30),rgba(115,160,175,.11) 46%,transparent 72%)}
.ui{position:fixed;z-index:3;pointer-events:none}
.rail{top:50%;right:34px;transform:translateY(-50%);display:flex;flex-direction:column;gap:12px;pointer-events:auto}
.rail button{width:44px;height:44px;border-radius:50%;border:1px solid rgba(217,192,138,.28);background:rgba(8,16,14,.46);color:#cdbb95;font-size:17px;cursor:pointer;transition:.25s;backdrop-filter:blur(8px)}
.rail button:hover,.rail button.on{border-color:#d9c08a;color:#fff3d6;background:rgba(40,60,48,.58);box-shadow:0 0 18px rgba(217,192,138,.18)}
.rail button.rec{border-color:#ff8a7a;color:#ffb3a7}
.rail button.rec.on{background:rgba(120,35,30,.7);box-shadow:0 0 20px rgba(255,110,90,.45)}
.rail button.folder{border-color:#d9c08a;color:#e8d4a6}
.rail button.folder.on{background:rgba(40,60,48,.66);box-shadow:0 0 18px rgba(217,192,138,.28)}
.rail button small{position:absolute;right:56px;white-space:nowrap;font-size:11px;letter-spacing:.12em;opacity:0;transition:.25s;padding-top:13px;color:#d9c08a;background:rgba(5,10,8,.72);padding:6px 10px;border-radius:5px}
.rail button:hover small{opacity:1}
.dock{bottom:30px;left:48px;display:flex;align-items:center;gap:18px;pointer-events:auto;padding:10px 22px;border:1px solid rgba(217,192,138,.18);border-radius:40px;background:rgba(6,12,11,.72);backdrop-filter:blur(14px)}
.dock .cap{font-size:11px;letter-spacing:.18em;color:#93a49a}
.snowbars{display:flex;gap:7px;align-items:flex-end;height:22px}
.snowbars i{display:block;width:15px;height:3px;border-radius:2px;background:rgba(217,192,138,.24);cursor:pointer;transition:.25s}
.snowbars i:nth-child(2){height:7px}.snowbars i:nth-child(3){height:12px}.snowbars i:nth-child(4){height:18px}
.snowbars i.on{background:#d9c08a;box-shadow:0 0 10px rgba(217,192,138,.5)}
.sep{width:1px;height:22px;background:rgba(217,192,138,.18)}
.hint{top:32px;right:40px;font-size:11px;letter-spacing:.12em;color:#85968c;text-align:right;line-height:1.9}
.toast{position:fixed;top:34px;left:50%;transform:translateX(-50%);z-index:5;font-size:12px;letter-spacing:.16em;color:#f0e2c4;opacity:0;transition:opacity .3s;pointer-events:none;background:rgba(5,10,8,.78);padding:8px 18px;border-radius:20px;border:1px solid rgba(217,192,138,.22)}
body.recording .toast{display:none}
body.recording .rail button:not(#recBtn),body.recording .dock,body.recording .hint{display:none}
body.recording #recBtn{position:fixed;top:30px;right:36px;width:46px;height:46px;z-index:6}
.envtip{position:fixed;left:50%;bottom:22px;transform:translateX(-50%);z-index:5;display:none;font-size:11px;letter-spacing:.08em;color:#e8c9a0;background:rgba(40,20,12,.82);border:1px solid rgba(255,150,110,.35);padding:8px 16px;border-radius:18px}
body.sandbox .envtip{display:block}
body.recording .envtip{display:none}
input[type=file]{display:none}
</style>
</head>
<body>
<canvas id="gl"></canvas>
<div class="vig"></div><div class="mist"></div>
<div class="ui rail">
  <button id="addBtn" title="上传照片">＋<small>上传照片（最多 180 张）</small></button>
  <button id="delBtn" title="删除选中照片">✕<small>删除选中照片</small></button>
  <button id="clearBtn" title="清空全部照片与缓存">✖<small>清空照片和缓存</small></button>
  <button id="cacheBtn" title="清除缓存照片">⌫<small>清除下次自动恢复的照片</small></button>
  <button id="autoBtn" class="on" title="自动旋转">↻<small>自动旋转开 / 关</small></button>
  <button id="pulseBtn" title="光波脉冲">✧<small>光波脉冲</small></button>
  <button id="resetBtn" title="复位视角">◎<small>复位视角</small></button>
  <button id="dirBtn" class="folder" title="选择录屏保存目录">▤<small>选择录屏保存目录</small></button>
  <button id="recBtn" class="rec" title="录屏">⏺<small>开始 / 停止录屏</small></button>
</div>
<div class="ui dock">
  <span class="cap">雪量</span>
  <div class="snowbars" id="snowbars"><i></i><i></i><i></i><i></i></div>
  <div class="sep"></div>
  <span class="cap">拖拽旋转 · 点击照片放大</span>
</div>
<div class="ui hint">拖拽旋转 · 滚轮缩放 · 点击照片放大<br>再点放大图 · 回到树上原位</div>
<div class="toast" id="toast"></div>
<div class="envtip">预览沙箱不支持目录直写 · 请在系统浏览器打开本文件后选文件夹</div>
<input type="file" id="file" accept="image/*" multiple>
<script>
var cv=document.getElementById('gl');
var gl=cv.getContext('webgl',{alpha:false,antialias:false,premultipliedAlpha:false});
if(!gl){document.body.innerHTML='<div style="padding:60px;color:#d9c08a;font:16px Georgia">当前浏览器未启用 WebGL，请换用 Chrome / Edge 打开。</div>';}
else{
function mul(a,b){var o=new Float32Array(16);for(var c=0;c<4;c++)for(var r=0;r<4;r++){var s=0;for(var k=0;k<4;k++)s+=a[k*4+r]*b[c*4+k];o[c*4+r]=s;}return o;}
function perspective(f,a,n,f2){var t=1/Math.tan(f/2),o=new Float32Array(16);o[0]=t/a;o[5]=t;o[10]=(f2+n)/(n-f2);o[11]=-1;o[14]=2*f2*n/(n-f2);return o;}
function rotY(a){var c=Math.cos(a),s=Math.sin(a);return new Float32Array([c,0,-s,0,0,1,0,0,s,0,c,0,0,0,0,1]);}
function rotX(a){var c=Math.cos(a),s=Math.sin(a);return new Float32Array([1,0,0,0,0,c,s,0,0,-s,c,0,0,0,0,1]);}
function translate(x,y,z){return new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,x,y,z,1]);}
function shader(type,src){var s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))console.error(gl.getShaderInfoLog(s));return s;}
function program(vs,fs){var p=gl.createProgram();gl.attachShader(p,shader(gl.VERTEX_SHADER,vs));gl.attachShader(p,shader(gl.FRAGMENT_SHADER,fs));gl.linkProgram(p);return p;}

var bgProg=program(
'attribute vec2 aP;varying vec2 vUv;void main(){vUv=aP*0.5+0.5;gl_Position=vec4(aP,0.0,1.0);}',
'precision mediump float;varying vec2 vUv;void main(){vec2 uv=vUv;vec3 c=mix(vec3(0.013,0.022,0.028),vec3(0.002,0.004,0.007),smoothstep(0.0,1.0,uv.y));float g=exp(-length((uv-vec2(0.5,0.24))*vec2(1.5,2.6))*2.7);c+=vec3(0.010,0.046,0.026)*g;float ground=smoothstep(0.26,0.15,uv.y);c+=vec3(0.10,0.14,0.16)*ground;gl_FragColor=vec4(c,1.0);}');
var ptProg=program(
'attribute vec3 aPos;attribute vec3 aColor;attribute float aSize;attribute float aPhase;attribute float aTwinkle;uniform mat4 uMVP;uniform float uTime;uniform float uK;uniform float uPulse;uniform float uFade;varying vec3 vC;varying float vA;void main(){vec4 p=uMVP*vec4(aPos,1.0);gl_Position=p;float tw=mix(1.0,0.70+0.30*sin(uTime*2.4+aPhase*5.0),aTwinkle);float w=max(p.w,0.7);gl_PointSize=clamp(aSize*uK/w*tw,1.0,72.0);float f=clamp(1.38-w*0.085,0.42,1.0);float d=length(aPos.xz)*0.46+(aPos.y+1.18)*0.34;float pw=exp(-pow((d-uPulse*1.75)*5.5,2.0))*step(0.005,uPulse)*step(uPulse,0.995);vC=aColor*(1.0+pw*1.5);vA=tw*f*uFade;}',
'precision mediump float;varying vec3 vC;varying float vA;void main(){vec2 q=gl_PointCoord*2.0-1.0;float d2=dot(q,q);if(d2>1.0)discard;float k=1.0-d2;float core=pow(k,3.0);float halo=pow(k,1.2)*0.30;float a=min(1.0,(core+halo)*vA*0.74);gl_FragColor=vec4(vC,a);}');
var texProg=program(
'attribute vec3 aPos;attribute vec2 aUV;uniform mat4 uMVP;varying vec2 vUV;void main(){gl_Position=uMVP*vec4(aPos,1.0);vUV=aUV;}',
'precision mediump float;uniform sampler2D uTex;uniform float uAlpha;uniform float uSel;uniform float uTime;uniform float uFocus;varying vec2 vUV;void main(){vec4 t=texture2D(uTex,vUV);float e=min(min(vUV.x,1.0-vUV.x),min(vUV.y,1.0-vUV.y));float line=smoothstep(0.019,0.005,e);float glow=smoothstep(0.062,0.0,e)*0.35;vec3 gold=vec3(1.0,0.87,0.45);vec3 col=mix(t.rgb,gold,min(1.0,line*(0.94+uSel*0.06)+glow*0.34));float a=max(t.a*0.95,line*0.94+glow*0.40)*uAlpha;if(uFocus>0.5){float per;if(vUV.y<vUV.x&&vUV.y<1.0-vUV.x)per=vUV.x;else if(vUV.x<vUV.y&&vUV.x<1.0-vUV.y)per=1.0-vUV.y;else if(1.0-vUV.x<vUV.y&&1.0-vUV.x<1.0-vUV.y)per=2.0-vUV.x;else per=3.0+vUV.y;per*=0.25;float run=pow(max(0.0,sin((per*6.0-uTime*0.85)*6.2831853)),10.0);float band=smoothstep(0.036,0.003,e);vec3 lamp=vec3(1.0,0.94,0.62)*run*band*1.25;col+=lamp;a=max(a,run*band);}gl_FragColor=vec4(col,a);}');

var bgBuf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,bgBuf);
gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);

function decode(b64){var bin=atob(b64),u=new Uint8Array(bin.length),i;for(i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);var dv=new DataView(u.buffer),n=u.length/12,out=new Float32Array(n*9);for(i=0;i<n;i++){var o=i*12,a=i*9;out[a]=dv.getInt16(o,true)/8192;out[a+1]=dv.getInt16(o+2,true)/8192;out[a+2]=dv.getInt16(o+4,true)/8192;out[a+3]=u[o+6]/255;out[a+4]=u[o+7]/255;out[a+5]=u[o+8]/255;out[a+6]=u[o+9]/32;out[a+7]=u[o+10]/255*6.2831853;out[a+8]=u[o+11]/255;}return out;}

var tree=decode('__POINTS_B64__');
var treeBuf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,treeBuf);gl.bufferData(gl.ARRAY_BUFFER,tree,gl.STATIC_DRAW);
var treeStar=decode('__STAR_B64__');
var treeStarBuf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,treeStarBuf);gl.bufferData(gl.ARRAY_BUFFER,treeStar,gl.STATIC_DRAW);
var skyArr=new Float32Array(700*9);
for(var i=0;i<700;i++){var o=i*9,a=Math.random()*6.283,r=8+Math.random()*8,y=(Math.random()*2-1)*7;skyArr[o]=r*Math.cos(a);skyArr[o+1]=y;skyArr[o+2]=r*Math.sin(a)-8;skyArr[o+3]=0.62;skyArr[o+4]=0.76;skyArr[o+5]=0.92;skyArr[o+6]=0.35+Math.random()*0.7;skyArr[o+7]=Math.random()*6.283;skyArr[o+8]=0.9;}
var skyBuf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,skyBuf);gl.bufferData(gl.ARRAY_BUFFER,skyArr,gl.STATIC_DRAW);

var SNOW=[380,900,1600,2700],snowIdx=1,snowData,snowBuf=gl.createBuffer();
function makeSnow(n){var a=new Float32Array(n*9);for(var i=0;i<n;i++){var o=i*9;a[o]=(Math.random()*2-1)*3.2;a[o+1]=(Math.random()*2-1)*2.2;a[o+2]=(Math.random()*2-1)*1.8;a[o+3]=0.80;a[o+4]=0.90;a[o+5]=1.0;a[o+6]=0.4+Math.random()*0.8;a[o+7]=Math.random()*6.283;a[o+8]=0.3;}return a;}
function setSnow(k){snowIdx=k;snowData=makeSnow(SNOW[k]);gl.bindBuffer(gl.ARRAY_BUFFER,snowBuf);gl.bufferData(gl.ARRAY_BUFFER,snowData,gl.DYNAMIC_DRAW);var b=document.querySelectorAll('#snowbars i');for(var i=0;i<4;i++)b[i].classList.toggle('on',i===k);}
setSnow(1);

var W=0,H=0,dpr=1;
function resize(){dpr=Math.min(window.devicePixelRatio||1,2);W=window.innerWidth;H=window.innerHeight;cv.width=W*dpr;cv.height=H*dpr;gl.viewport(0,0,cv.width,cv.height);}
window.addEventListener('resize',resize);resize();

var BASE_Y=-0.86,TOP_Y=1.30,RMAX=1.06;
function treeRadius(ft){return RMAX*Math.pow(1-ft,0.82);}
// 树冠锥面母线斜率 dR/dy（负值）：每上升 1 单位半径向内收多少
function coneSlope(ft){return -0.82*RMAX/(TOP_Y-BASE_Y)*Math.pow(Math.max(1-ft,0.0001),-0.18);}

/* ---------- 照片层 ---------- */
var photos=[],selected=-1,focusP=null,focusT=0,focusTarget=0,focusCorners=null,nowT=0;
// 按锥面面积等分采样，让照片在三角锥表面分布密度一致
var AREA_N=240,AREA_CUM=new Float32Array(AREA_N+1);
(function(){var s=0;for(var i=0;i<=AREA_N;i++){var ft=i/AREA_N,R=treeRadius(ft),k=coneSlope(ft);s+=Math.max(R,0.00012)*Math.sqrt(1+k*k);AREA_CUM[i]=s;}for(var j=0;j<=AREA_N;j++)AREA_CUM[j]/=s;})();
function ftByArea(u){for(var i=1;i<=AREA_N;i++){if(AREA_CUM[i]>=u){var d=AREA_CUM[i]-AREA_CUM[i-1],f=d>0?(AREA_CUM[i]-u)/d:0;return (i-1+f)/AREA_N;}}return 0.94;}
var texAttr={p:gl.getAttribLocation(texProg,'aPos'),uv:gl.getAttribLocation(texProg,'aUV')};
var texUni={mvp:gl.getUniformLocation(texProg,'uMVP'),tex:gl.getUniformLocation(texProg,'uTex'),a:gl.getUniformLocation(texProg,'uAlpha'),sel:gl.getUniformLocation(texProg,'uSel'),time:gl.getUniformLocation(texProg,'uTime'),focus:gl.getUniformLocation(texProg,'uFocus')};
var quadBuf=gl.createBuffer();
function makeTex(img){var t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);return t;}
function layoutPhotos(){
  var n=Math.max(photos.length,1);
  for(var i=0;i<photos.length;i++){
    var p=photos[i],g=i*137.508*Math.PI/180;
    // 黄金角绕锥面一圈，面积等分决定高度，整体分布均匀
    p.theta=g+(((i*53)%17)-8)*0.003;
    p.ft=Math.min(0.93,Math.max(0.035,ftByArea((i+0.5)/n)));
    p.y=BASE_Y+(TOP_Y-BASE_Y)*p.ft;
    var R=treeRadius(p.ft)*1.025;
    p.cx=R*Math.cos(p.theta);p.cz=R*Math.sin(p.theta);
    // 锥面局部坐标：右向沿圆周切线，上向沿母线（即树冠倾斜方向），法线朝外
    var k=coneSlope(p.ft),cs=Math.cos(p.theta),sn=Math.sin(p.theta),ul=Math.sqrt(k*k+1);
    p.rx=-sn;p.rz=cs;
    p.ux=k*cs/ul;p.uy=1/ul;p.uz=k*sn/ul;
    p.nx=cs/ul;p.ny=-k/ul;p.nz=sn/ul;
    // 更克制的小幅照片，不压住树体结构
    p.w=0.23+0.032*(i%3);
    p.h=p.w/p.aspect;
    if(p.h>0.215){p.h=0.215;p.w=p.h*p.aspect;}
  }
}
function photoVerts(p){
  var hw=p.w/2,hh=p.h/2;
  return [
    {x:p.cx-p.rx*hw-p.ux*hh,y:p.y-p.uy*hh,z:p.cz-p.rz*hw-p.uz*hh},
    {x:p.cx+p.rx*hw-p.ux*hh,y:p.y-p.uy*hh,z:p.cz+p.rz*hw-p.uz*hh},
    {x:p.cx+p.rx*hw+p.ux*hh,y:p.y+p.uy*hh,z:p.cz+p.rz*hw+p.uz*hh},
    {x:p.cx-p.rx*hw+p.ux*hh,y:p.y+p.uy*hh,z:p.cz-p.rz*hw+p.uz*hh}
  ];
}
// 与渲染矩阵一致的 rotX(pitch)*rotY(yaw) 向量变换
function rotateVec(x,y,z){var cy=Math.cos(yaw),sy=Math.sin(yaw),cx=Math.cos(pitch),sx=Math.sin(pitch);var x2=cy*x+sy*z,z1=-sy*x+cy*z,y3=cx*y-sx*z1,z3=sx*y+cx*z1;return {x:x2,y:y3,z:z3};}
// 照片转到树背面时被树冠挡住：法线背对镜头则完全不绘制
function photoVisible(p){
  var n=rotateVec(p.nx,p.ny,p.nz),c=rotateVec(p.cx,p.y,p.cz);
  var vx=-c.x,vy=-c.y,vz=camZ-c.z,vl=Math.sqrt(vx*vx+vy*vy+vz*vz)||1;
  // 归一化夹角：法线背对或近乎侧对镜头（小于 78°）的照片由树冠遮住
  return (n.x*vx+n.y*vy+n.z*vz)/vl>0.21;
}
function projPoint(v,m){var x=m[0]*v.x+m[4]*v.y+m[8]*v.z+m[12],y=m[1]*v.x+m[5]*v.y+m[9]*v.z+m[13],w=m[3]*v.x+m[7]*v.y+m[11]*v.z+m[15];return {x:(x/w*0.5+0.5)*W,y:(1-(y/w*0.5+0.5))*H,w:w};}
function inPoly(px,py,q){var c=false;for(var i=0,j=3;i<4;j=i++){if(((q[i].y>py)!==(q[j].y>py))&&(px<(q[j].x-q[i].x)*(py-q[i].y)/(q[j].y-q[i].y)+q[i].x))c=!c;}return c;}
function drawTexQuad(verts,mvp,tex,alpha,sel,focus){
  var a=new Float32Array(36),uv=[0,0,1,0,1,1,0,1],idx=[0,1,2,0,2,3];
  for(var j=0;j<6;j++){var i=idx[j],o=j*6;a[o]=verts[i].x;a[o+1]=verts[i].y;a[o+2]=verts[i].z;a[o+3]=uv[i*2];a[o+4]=uv[i*2+1];}
  gl.bindBuffer(gl.ARRAY_BUFFER,quadBuf);gl.bufferData(gl.ARRAY_BUFFER,a,gl.DYNAMIC_DRAW);
  if(L){[L.c,L.s,L.ph,L.tw].forEach(function(loc){if(loc!==texAttr.p&&loc!==texAttr.uv)gl.disableVertexAttribArray(loc);});}
  gl.enableVertexAttribArray(texAttr.p);gl.enableVertexAttribArray(texAttr.uv);
  gl.vertexAttribPointer(texAttr.p,3,gl.FLOAT,false,24,0);gl.vertexAttribPointer(texAttr.uv,2,gl.FLOAT,false,24,12);
  gl.uniformMatrix4fv(texUni.mvp,false,mvp);gl.uniform1f(texUni.a,alpha);gl.uniform1f(texUni.sel,sel||0);
  gl.uniform1f(texUni.time,nowT);gl.uniform1f(texUni.focus,focus?1:0);
  gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,tex);gl.uniform1i(texUni.tex,0);
  gl.drawArrays(gl.TRIANGLES,0,6);
}
function screenQuad(rect){var l=rect[0],t2=rect[1],r=rect[2],b=rect[3];return [{x:l,y:b,z:0},{x:r,y:b,z:0},{x:r,y:t2,z:0},{x:l,y:t2,z:0}];}
function ndcMVP(){return new Float32Array([2/W,0,0,0,0,-2/H,0,0,0,0,1,0,-1,1,0,1]);}
function focusRect(){var p=focusP;if(!p)return null;var ar=p.aspect,w=W*0.60,h=w/ar;if(h>H*0.72){h=H*0.72;w=h*ar;}return [(W-w)/2,(H-h)/2,(W+w)/2,(H+h)/2];}
function focusStartRect(p,mvp){var q=photoVerts(p).map(function(v){return projPoint(v,mvp);});return [Math.min.apply(null,q.map(function(v){return v.x;})),Math.min.apply(null,q.map(function(v){return v.y;})),Math.max.apply(null,q.map(function(v){return v.x;})),Math.max.apply(null,q.map(function(v){return v.y;}))];}
function ease(t){return t<0.5?2*t*t:1-Math.pow(-2*t+2,2)/2;}
function identityMVP(){return new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]);}
function rotScreenQuad(rect,ang){
  var cx=(rect[0]+rect[2])/2,cy=(rect[1]+rect[3])/2,ca=Math.cos(ang),sa=Math.sin(ang);
  function rp(x,y){var dx=x-cx,dy=y-cy;return {x:cx+dx*ca-dy*sa,y:cy+dx*sa+dy*ca};}
  var a=rp(rect[0],rect[3]),b=rp(rect[2],rect[3]),c=rp(rect[2],rect[1]),d=rp(rect[0],rect[1]);
  return [{x:a.x,y:a.y,z:0},{x:b.x,y:b.y,z:0},{x:c.x,y:c.y,z:0},{x:d.x,y:d.y,z:0}];
}
/* 精灵光粉：放大时沿图片边缘飞散的金色荧光点，寿命结束后消失 */
var MAXSP=560,spData=new Float32Array(MAXSP*9),spLife=new Float32Array(MAXSP),
    spMax=new Float32Array(MAXSP),spVX=new Float32Array(MAXSP),spVY=new Float32Array(MAXSP),spN=0;
var spBuf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,spBuf);gl.bufferData(gl.ARRAY_BUFFER,spData.byteLength,gl.DYNAMIC_DRAW);
function spawnSpark(x,y,vx,vy,life){
  if(spN>=MAXSP)return;
  var i=spN++,o=i*9,r=Math.random();
  spData[o]=x/W*2-1;spData[o+1]=1-y/H*2;spData[o+2]=0;
  spData[o+3]=1.0;spData[o+4]=0.74+0.24*r;spData[o+5]=0.24+0.26*r;
  spData[o+6]=3.5+Math.random()*8.5;spData[o+7]=Math.random()*6.283;spData[o+8]=1.0;
  spLife[i]=life;spMax[i]=life;spVX[i]=vx;spVY[i]=vy;
}
function emitSparks(rq){
  var cx=(rq[0].x+rq[2].x)/2,cy=(rq[0].y+rq[2].y)/2;
  for(var k=0;k<10;k++){
    // 沿旋转后的图片实际边缘取点发射，光粉跟随图片朝向飞散
    var e=Math.floor(Math.random()*4),a=rq[e],b=rq[(e+1)%4],f=Math.random();
    var x=a.x+(b.x-a.x)*f,y=a.y+(b.y-a.y)*f;
    var dx=x-cx,dy=y-cy,dl=Math.sqrt(dx*dx+dy*dy)||1,spd=40+Math.random()*120;
    // 径向飞散 + 切向分量，像精灵飞过留下的尾巴光粉
    spawnSpark(x,y,dx/dl*spd-dy/dl*spd*0.45,dy/dl*spd+dx/dl*spd*0.45,0.50+Math.random()*0.95);
  }
}
function updateSparks(dt){
  var i=0;
  while(i<spN){
    spLife[i]-=dt;
    if(spLife[i]<=0){
      var last=--spN;
      if(i!==last){for(var j=0;j<9;j++)spData[i*9+j]=spData[last*9+j];spLife[i]=spLife[last];spMax[i]=spMax[last];spVX[i]=spVX[last];spVY[i]=spVY[last];}
      continue;
    }
    spData[i*9]+=spVX[i]/W*2*dt;spData[i*9+1]-=spVY[i]/H*2*dt;
    spVX[i]*=0.984;spVY[i]*=0.984;
    spData[i*9+8]=Math.sin(spLife[i]/spMax[i]*1.5708)*0.96;
    i++;
  }
}
function drawSparks(){
  if(!spN)return;
  gl.useProgram(ptProg);
  gl.bindBuffer(gl.ARRAY_BUFFER,spBuf);gl.bufferSubData(gl.ARRAY_BUFFER,0,spData.subarray(0,spN*9));
  gl.disableVertexAttribArray(texAttr.p);gl.disableVertexAttribArray(texAttr.uv);
  ['aPos','aColor','aSize','aPhase','aTwinkle'].forEach(function(n){gl.enableVertexAttribArray(gl.getAttribLocation(ptProg,n));});
  drawPoints(spBuf,spN,identityMVP(),nowT,dpr*1.7,-1,1);
}

var fileInput=document.getElementById('file');
document.getElementById('addBtn').addEventListener('click',function(){fileInput.click();});

/* ---------- 照片缓存（IndexedDB） ---------- */
function openPhotoDB(){return new Promise(function(res){try{var r=indexedDB.open('noel-photos',1);r.onupgradeneeded=function(){var db=r.result;if(!db.objectStoreNames.contains('p'))db.createObjectStore('p',{keyPath:'id',autoIncrement:true});};r.onsuccess=function(){res(r.result);};r.onerror=function(){res(null);};}catch(e){res(null);}});}
function idbPhotosAll(){return openPhotoDB().then(function(db){return new Promise(function(res){if(!db)return res([]);try{var out=[],req=db.transaction('p','readonly').objectStore('p').openCursor();req.onsuccess=function(e){var c=e.target.result;if(c){out.push(c.value);c.continue();}else res(out);};req.onerror=function(){res([]);};}catch(e){res([]);}});});}
function idbPhotosAdd(blobs){return openPhotoDB().then(function(db){return new Promise(function(res){if(!db)return res([]);try{var keys=[],tx=db.transaction('p','readwrite'),store=tx.objectStore('p');blobs.forEach(function(b){var q=store.add({blob:b,ts:Date.now()});q.onsuccess=function(){keys.push(q.result);};});tx.oncomplete=function(){res(keys);};tx.onerror=function(){toast('照片缓存写入失败 · 仅本次会话有效');res(keys);};}catch(e){res([]);}});});}
function idbPhotoDel(id){if(id==null)return;openPhotoDB().then(function(db){if(!db)return;try{db.transaction('p','readwrite').objectStore('p').delete(id);}catch(e){}});}
function idbPhotosClear(){openPhotoDB().then(function(db){if(!db)return;try{db.transaction('p','readwrite').objectStore('p').clear();}catch(e){}});}
function addPhotoFromBlob(blob,id,quiet){
  var url=URL.createObjectURL(blob),img=new Image();
  img.onload=function(){
    if(photos.length>=180){URL.revokeObjectURL(url);return;}
    var p={id:id,img:img,tex:makeTex(img),aspect:img.naturalWidth/img.naturalHeight,url:url};
    photos.push(p);layoutPhotos();selected=photos.length-1;
    if(!quiet)toast('已贴合树冠 '+photos.length+' / 180 张 · 点击照片可放大');
  };
  img.onerror=function(){URL.revokeObjectURL(url);if(id!=null)idbPhotoDel(id);};
  img.src=url;
}
fileInput.addEventListener('change',function(e){
  var fs=Array.prototype.slice.call(e.target.files);fileInput.value='';
  var room=180-photos.length,take=fs.slice(0,room);
  if(fs.length>room)toast('最多 180 张，已截取可添加数量');
  if(!take.length)return;
  idbPhotosAdd(take).then(function(keys){
    take.forEach(function(f,i){addPhotoFromBlob(f,keys[i]!=null?keys[i]:null);});
  });
});
document.getElementById('delBtn').addEventListener('click',function(){
  if(selected<0)return;
  var p=photos[selected];
  gl.deleteTexture(p.tex);if(p.url)URL.revokeObjectURL(p.url);
  if(p.id!=null)idbPhotoDel(p.id);
  photos.splice(selected,1);selected=-1;if(focusP)cancelFocus();toast('已删除该照片（缓存同步删除）');
});
document.getElementById('clearBtn').addEventListener('click',function(){
  photos.forEach(function(p){gl.deleteTexture(p.tex);if(p.url)URL.revokeObjectURL(p.url);});
  photos=[];selected=-1;if(focusP)cancelFocus();idbPhotosClear();toast('已清空照片和缓存');
});
document.getElementById('cacheBtn').addEventListener('click',function(){idbPhotosClear();toast('缓存照片已清除 · 下次打开不再恢复');});
idbPhotosAll().then(function(items){
  var list=items.slice(0,180);if(!list.length)return;
  list.forEach(function(rec){if(rec&&rec.blob)addPhotoFromBlob(rec.blob,rec.id,true);});
  toast('已恢复缓存照片 '+list.length+' 张');
});
function cancelFocus(){focusP=null;focusT=0;focusTarget=0;}

var yaw=0,pitch=0.05,camZ=5.05,vy=0,vp=0,drag=false,moved=false,lx=0,ly=0,auto=true,pulse=-1;
cv.addEventListener('pointerdown',function(e){drag=true;moved=false;lx=e.clientX;ly=e.clientY;vy=0;vp=0;cv.classList.add('grabbing');cv.setPointerCapture(e.pointerId);});
cv.addEventListener('pointermove',function(e){if(!drag)return;var dx=e.clientX-lx,dy=e.clientY-ly;lx=e.clientX;ly=e.clientY;if(Math.abs(dx)+Math.abs(dy)>2)moved=true;vy=dx*0.0055;vp=dy*0.0045;yaw+=vy;pitch+=vp;});
cv.addEventListener('pointerup',function(e){
  drag=false;cv.classList.remove('grabbing');
  if(moved)return;
  var x=e.clientX,y=e.clientY;
  if(focusP&&focusT>0.8){if(focusCorners&&x>=focusCorners[0]&&x<=focusCorners[2]&&y>=focusCorners[1]&&y<=focusCorners[3]){focusTarget=0;toast('照片已归位');}return;}
  var hit=-1,hitW=1e9,mvp=lastMVP;
  if(mvp){for(var i=0;i<photos.length;i++){var p=photos[i];if(!photoVisible(p))continue;var q=photoVerts(p).map(function(v){return projPoint(v,mvp);});if(q[0].w>0&&q[0].w<hitW&&inPoly(x,y,q)){hit=i;hitW=q[0].w;}}}
  if(hit>=0){selected=hit;focusP=photos[hit];focusTarget=1;focusT=Math.max(focusT,0.001);toast('点击放大图可回到树上');}
  else{pulse=0;toast('光波已触发');}
});
cv.addEventListener('wheel',function(e){camZ=Math.max(3.0,Math.min(9.0,camZ+e.deltaY*0.0025));e.preventDefault();},{passive:false});
function toast(t){var el=document.getElementById('toast');el.textContent=t;el.style.opacity=1;clearTimeout(toast._t);toast._t=setTimeout(function(){el.style.opacity=0;},1600);}
document.getElementById('autoBtn').addEventListener('click',function(){auto=!auto;this.classList.toggle('on',auto);this.firstChild.textContent=auto?'↻':'▷';toast(auto?'自动旋转：开':'自动旋转：关');});
document.getElementById('pulseBtn').addEventListener('click',function(){pulse=0;toast('光波已触发');});
document.getElementById('resetBtn').addEventListener('click',function(){yaw=0;pitch=0.05;camZ=5.05;vy=vp=0;toast('视角已复位');});
var bars=document.querySelectorAll('#snowbars i');for(var i=0;i<4;i++)(function(k){bars[k].addEventListener('click',function(){setSnow(k);toast('雪量已切换');});})(i);

/* ---------- 录屏 / 保存目录 ---------- */
var recorder=null,chunks=[],recording=false,dirHandle=null,dirReady=false;
var recBtn=document.getElementById('recBtn'),dirBtn=document.getElementById('dirBtn');
function stamp(){var d=new Date(),p=function(n){return (n<10?'0':'')+n;};return d.getFullYear()+p(d.getMonth()+1)+p(d.getDate())+'-'+p(d.getHours())+p(d.getMinutes())+p(d.getSeconds());}
function openDB(){return new Promise(function(res){try{var r=indexedDB.open('noel-dir',2);r.onupgradeneeded=function(){if(!r.result.objectStoreNames.contains('d'))r.result.createObjectStore('d');};r.onsuccess=function(){res(r.result);};r.onerror=function(){res(null);};}catch(e){res(null);}});}
function idbGet(){return openDB().then(function(db){return new Promise(function(res){if(!db)return res(null);try{var g=db.transaction('d','readonly').objectStore('d').get('handle');g.onsuccess=function(){res(g.result||null);};g.onerror=function(){res(null);};}catch(e){res(null);}});});}
function idbSet(h){return openDB().then(function(db){return new Promise(function(res){if(!db)return res();try{var tx=db.transaction('d','readwrite');tx.objectStore('d').put(h,'handle');tx.oncomplete=function(){res();};tx.onerror=function(){res();};}catch(e){res();}});});}
function setDirUI(){dirBtn.classList.toggle('on',!!dirHandle);var label=dirHandle?('保存目录：'+dirHandle.name):'选择录屏保存目录';dirBtn.title=label;dirBtn.querySelector('small').textContent=label;}
function isSandboxed(){try{if(window.top!==window.self)return true;}catch(e){return true;}return false;}
if(isSandboxed())document.body.classList.add('sandbox');
function downloadBlob(blob,name){var a=document.createElement('a'),u=URL.createObjectURL(blob);a.href=u;a.download=name;document.body.appendChild(a);a.click();document.body.removeChild(a);setTimeout(function(){URL.revokeObjectURL(u);},60000);}
idbGet().then(function(h){dirHandle=h;setDirUI();if(h){try{h.queryPermission({mode:'readwrite'}).then(function(pm){dirReady=(pm==='granted');}).catch(function(){dirReady=false;});}catch(e){}}});

// 目录授权必须在用户点击手势内完成；onstop 是异步事件，不能再请求权限
async function ensureDir(){
  if(!dirHandle)return false;
  if(dirReady)return true;
  try{
    var pm=await dirHandle.queryPermission({mode:'readwrite'});
    if(pm!=='granted')pm=await dirHandle.requestPermission({mode:'readwrite'});
    dirReady=(pm==='granted');
  }catch(e){dirReady=false;}
  return dirReady;
}
async function pickDir(){
  if(isSandboxed()){toast('当前是预览沙箱，无法选目录；请在系统浏览器打开本文件后再选');return false;}
  if(typeof window.showDirectoryPicker!=='function'){toast('当前浏览器不支持目录直写，将使用浏览器下载');return false;}
  try{
    var h=await window.showDirectoryPicker({mode:'readwrite',id:'noel-mp4',startIn:'downloads'});
    var pm=await h.requestPermission({mode:'readwrite'});
    if(pm!=='granted'){toast('目录写入未授权，将使用浏览器下载');return false;}
    dirHandle=h;dirReady=true;idbSet(h);setDirUI();toast('已选定保存目录：'+h.name);return true;
  }catch(e){
    if(e&&/Sandboxed|sandbox/i.test(String(e.message||'')))toast('当前是预览沙箱，无法选目录；请在系统浏览器打开本文件后再选');
    else if(!e||e.name!=='AbortError')toast('选择目录失败：'+(e&&e.message||e));
    return false;
  }
}
dirBtn.addEventListener('click',function(){pickDir();});
async function saveBlob(blob){
  var name='圣诞树交互-'+stamp()+'.mp4';
  if(dirHandle&&dirReady){
    try{
      var f=await dirHandle.getFileHandle(name,{create:true}),w=await f.createWritable();
      await w.write(blob);await w.close();
      toast('已保存到 '+dirHandle.name+'：'+name);return true;
    }catch(e){dirReady=false;toast('目录写入失败，改用浏览器下载：'+(e&&e.message||e));}
  }
  downloadBlob(blob,name);toast('已下载到浏览器默认位置：'+name);return false;
}
async function toggleRec(){
  if(!recording){
    var readyStart=await ensureDir();
    if(!dirHandle)toast('未选目录 · 点右侧 ▤ 选择后可直接存入，否则使用浏览器下载');
    try{
      var stream=cv.captureStream(60);
      recorder=new MediaRecorder(stream,{mimeType:'video/mp4;codecs=avc1.42E01E',videoBitsPerSecond:8000000});
      chunks=[];
      recorder.ondataavailable=function(e){if(e.data&&e.data.size)chunks.push(e.data);};
      recorder.onstop=function(){
        var blob=new Blob(chunks,{type:'video/mp4'});chunks=[];recorder=null;
        stream.getTracks().forEach(function(t){t.stop();});
        if(blob.size)saveBlob(blob);else toast('录屏内容为空，请录长一点');
      };
      recorder.start(200);recording=true;
      document.body.classList.add('recording');recBtn.textContent='⏹';recBtn.classList.add('on');
      toast('录制中 · 画面仅保留树与照片 · 再点按钮停止');
    }catch(e){recording=false;recorder=null;toast('录屏启动失败：'+(e&&e.message||e));}
  }else{
    recording=false;
    var readyStop=await ensureDir();
    try{if(recorder)recorder.stop();}catch(e){}
    document.body.classList.remove('recording');recBtn.textContent='⏺';recBtn.classList.remove('on');
    toast(readyStop?'正在保存到 '+dirHandle.name+'…':'正在生成 MP4…');
  }
}
recBtn.addEventListener('click',toggleRec);

var L={p:gl.getAttribLocation(ptProg,'aPos'),c:gl.getAttribLocation(ptProg,'aColor'),s:gl.getAttribLocation(ptProg,'aSize'),ph:gl.getAttribLocation(ptProg,'aPhase'),tw:gl.getAttribLocation(ptProg,'aTwinkle')};
var U={mvp:gl.getUniformLocation(ptProg,'uMVP'),time:gl.getUniformLocation(ptProg,'uTime'),k:gl.getUniformLocation(ptProg,'uK'),pulse:gl.getUniformLocation(ptProg,'uPulse'),fade:gl.getUniformLocation(ptProg,'uFade')};
function drawPoints(buf,n,mvp,t,k,pulseVal,fade){gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.vertexAttribPointer(L.p,3,gl.FLOAT,false,36,0);gl.vertexAttribPointer(L.c,3,gl.FLOAT,false,36,12);gl.vertexAttribPointer(L.s,1,gl.FLOAT,false,36,24);gl.vertexAttribPointer(L.ph,1,gl.FLOAT,false,36,28);gl.vertexAttribPointer(L.tw,1,gl.FLOAT,false,36,32);gl.uniformMatrix4fv(U.mvp,false,mvp);gl.uniform1f(U.time,t);gl.uniform1f(U.k,k);gl.uniform1f(U.pulse,pulseVal);gl.uniform1f(U.fade,fade);gl.drawArrays(gl.POINTS,0,n);}

var last=0,lastMVP=null;
function frame(ms){var t=ms*0.001,dt=Math.min((ms-last)/1000||0.016,0.05);last=ms;nowT=t;
 if(auto&&!drag&&!focusP)yaw+=0.085*dt;
 if(!drag){yaw+=vy;pitch+=vp;vy*=0.90;vp*=0.90;}
 pitch=Math.max(-0.78,Math.min(0.78,pitch));
 if(pulse>=0){pulse+=dt/1.45;if(pulse>1)pulse=-1;}
 for(var i=1;i<snowData.length;i+=9){snowData[i]-=(0.12+snowData[i+5]*0.13)*dt;snowData[i-1]+=Math.sin(t*0.7+snowData[i+6])*0.0016;if(snowData[i]<-2.2){snowData[i]=2.2;snowData[i-1]=(Math.random()*2-1)*3.2;}}
 gl.bindBuffer(gl.ARRAY_BUFFER,snowBuf);gl.bufferSubData(gl.ARRAY_BUFFER,0,snowData);
 gl.disable(gl.BLEND);gl.useProgram(bgProg);gl.bindBuffer(gl.ARRAY_BUFFER,bgBuf);var bp=gl.getAttribLocation(bgProg,'aP');gl.enableVertexAttribArray(bp);gl.vertexAttribPointer(bp,2,gl.FLOAT,false,0,0);gl.drawArrays(gl.TRIANGLES,0,3);gl.disableVertexAttribArray(bp);
 gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.useProgram(ptProg);
 ['aPos','aColor','aSize','aPhase','aTwinkle'].forEach(function(n){gl.enableVertexAttribArray(gl.getAttribLocation(ptProg,n));});
 var proj=perspective(42*Math.PI/180,W/H,0.1,60),view=translate(0,0,-camZ),staticMVP=mul(proj,view),mvp=mul(proj,mul(view,mul(rotX(pitch),rotY(yaw)))),k=30*(H/900)*dpr;
 lastMVP=mvp;
 if(focusP){focusT+=(focusTarget-focusT)*Math.min(1,dt*4.2);if(focusTarget===0&&focusT<0.01){focusT=0;focusP=null;}}
 updateSparks(dt);
 var fade=focusP?1-ease(focusT)*0.72:1;
 drawPoints(skyBuf,700,staticMVP,t,k*0.55*0.7,-1,fade);
 drawPoints(treeBuf,tree.length/9,mvp,t,k,pulse<0?-1:pulse,fade);
 drawPoints(treeStarBuf,treeStar.length/9,staticMVP,t,k,pulse<0?-1:pulse,fade);
 drawPoints(snowBuf,snowData.length/9,staticMVP,t,k*0.6,-1,fade);
 gl.useProgram(texProg);
 var order=photos.map(function(p,i){return {i:i,z:projPoint({x:p.cx,y:p.y,z:p.cz},mvp).w};}).filter(function(o){return photoVisible(photos[o.i]);}).sort(function(a,b){return b.z-a.z;});
 if(focusP){
   order.forEach(function(o){var p=photos[o.i];if(p===focusP)return;drawTexQuad(photoVerts(p),mvp,p.tex,0.55*(1-ease(focusT)),p===selected?1:0,false);});
   var target=focusRect(),start=focusStartRect(focusP,mvp),e=ease(focusT);
   var rect=[0,1,2,3].map(function(i){return start[i]+(target[i]-start[i])*e;});
   var ang=(1-e)*Math.PI*2,rq=rotScreenQuad(rect,ang),xs=rq.map(function(v){return v.x;}),ys=rq.map(function(v){return v.y;});
   focusCorners=[Math.min.apply(null,xs),Math.min.apply(null,ys),Math.max.apply(null,xs),Math.max.apply(null,ys)];
   if(focusT>0.003&&focusT<0.997)emitSparks(rq);
   drawTexQuad(rq,ndcMVP(),focusP.tex,1,1,true);
 }else{
   order.forEach(function(o){var p=photos[o.i];drawTexQuad(photoVerts(p),mvp,p.tex,1,p===selected?1:0,false);});
 }
 drawSparks();
 requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
}
</script>
</body>
</html>'''

html = TEMPLATE.replace('__POINTS_B64__', B64).replace('__STAR_B64__', STAR_B64)
root = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(root, 'noel-infini.html')
with open(out, 'w', encoding='utf-8') as f:
    f.write(html)
os.makedirs('D:/Download', exist_ok=True)
print('points:', len(PTS) + len(STAR_PTS))
print('binary bytes:', nbytes + nstar)
print('html KB:', round(len(html.encode('utf-8')) / 1024, 1))
print('output:', out)
