#!/usr/bin/env python3
"""Generate an iframe-ready, offline interactive quadric-surfaces reference.

The parametric meshes are calculated in Python. The generated HTML contains
a small Canvas renderer and all data, with no external scripts or assets.
Run: python3 generate_quadric_surfaces.py
"""
from __future__ import annotations

from html import escape
from pathlib import Path
from math import cos, cosh, acosh, pi, sin, sinh, sqrt
import json

OUT = Path(__file__).resolve().parent / "index.html"


def mesh(fn, rows=42, cols=64, periodic=True):
    """Sample a parametric surface on a rectangular parameter grid."""
    ncols = cols if periodic else cols + 1
    vertices = []
    for i in range(rows + 1):
        for j in range(ncols):
            vertices.append([round(v, 6) for v in fn(i / rows, j / cols)])
    faces = []
    for i in range(rows):
        for j in range(cols):
            k = (j + 1) % ncols if periodic else j + 1
            faces.append([i*ncols+j, i*ncols+k, (i+1)*ncols+k, (i+1)*ncols+j])
    return {"vertices": vertices, "faces": faces}


def spec(slug, name, equation, speech, description, params, parts, residual):
    for part in parts:
        for x, y, z in part["vertices"]:
            assert abs(residual(x, y, z)) < 2e-5, (slug, x, y, z, residual(x,y,z))
    return dict(slug=slug, name=name, equation=equation, speech=speech,
                description=description, params=params, parts=parts)


def squared(letter):
    return f"<msup><mi>{letter}</mi><mn>2</mn></msup>"


def frac(n, d):
    return f"<mfrac>{n}{d}</mfrac>"


def squarefrac(n, d):
    return frac(squared(n), squared(d))


X = squarefrac("x", "a")
Y = squarefrac("y", "b")
Z = squarefrac("z", "c")
Z1 = frac("<mi>z</mi>", "<mi>c</mi>")
PLUS = "<mo>+</mo>"
MINUS = "<mo>−</mo>"
EQ = "<mo>=</mo>"


def equation(*parts):
    return "<math display='block' xmlns='http://www.w3.org/1998/Math/MathML'><mrow>" + "".join(parts) + "</mrow></math>"


surfaces = []

a, b, c = 3.1, 2.15, 2.4
surfaces.append(spec(
    "ellipsoid", "Ellipsoid", equation(X, PLUS, Y, PLUS, Z, EQ, "<mn>1</mn>"),
    "x squared over a squared plus y squared over b squared plus z squared over c squared equals one.",
    "A closed surface. Its intersections with the coordinate planes are ellipses.",
    (a, b, c), [mesh(lambda u,v: (a*sin(pi*u)*cos(2*pi*v), b*sin(pi*u)*sin(2*pi*v), c*cos(pi*u)))],
    lambda x,y,z: (x/a)**2+(y/b)**2+(z/c)**2-1))

a, b, c = 1.5, 1.28, 1.12
zmax = 3.85
rmax = sqrt(zmax/c)
surfaces.append(spec(
    "elliptic-paraboloid", "Elliptic paraboloid", equation(Z1, EQ, X, PLUS, Y),
    "z over c equals x squared over a squared plus y squared over b squared.",
    "An upward-opening bowl. Horizontal cross sections above its vertex are ellipses.",
    (a,b,c), [mesh(lambda u,v: (a*rmax*u*cos(2*pi*v), b*rmax*u*sin(2*pi*v), zmax*u*u))],
    lambda x,y,z: z/c-(x/a)**2-(y/b)**2))

a, b, c = 1.0, 0.82, 1.43
zmax = 3.9
surfaces.append(spec(
    "cone", "Elliptic cone", equation(X, PLUS, Y, EQ, Z),
    "x squared over a squared plus y squared over b squared equals z squared over c squared.",
    "Two nappes meet at the origin. Nonzero horizontal cross sections are ellipses.",
    (a,b,c), [mesh(lambda u,v,sign=sign: (a*zmax*u/c*cos(2*pi*v), b*zmax*u/c*sin(2*pi*v), sign*zmax*u))
              for sign in (-1,1)],
    lambda x,y,z: (x/a)**2+(y/b)**2-(z/c)**2))

a, b, c = 1.48, 1.18, 1.92
zmax = 3.55
def one_sheet(u,v):
    z = zmax*(2*u-1)
    r = sqrt(1+(z/c)**2)
    return a*r*cos(2*pi*v), b*r*sin(2*pi*v), z
surfaces.append(spec(
    "hyperboloid-one-sheet", "Hyperboloid of one sheet", equation(X, PLUS, Y, MINUS, Z, EQ, "<mn>1</mn>"),
    "x squared over a squared plus y squared over b squared minus z squared over c squared equals one.",
    "A connected surface with its narrowest elliptical cross section at z = 0.",
    (a,b,c), [mesh(one_sheet, rows=48)],
    lambda x,y,z: (x/a)**2+(y/b)**2-(z/c)**2-1))

a, b, c = 1.2, 1.0, 1.5
zmax = 3.75
umax = acosh(zmax/c)
def two_sheet(u,v,sign):
    return a*sinh(umax*u)*cos(2*pi*v), b*sinh(umax*u)*sin(2*pi*v), sign*c*cosh(umax*u)
surfaces.append(spec(
    "hyperboloid-two-sheets", "Hyperboloid of two sheets", equation(X, PLUS, Y, MINUS, Z, EQ, "<mo>−</mo><mn>1</mn>"),
    "x squared over a squared plus y squared over b squared minus z squared over c squared equals negative one.",
    "Two disconnected surfaces, with vertices at z = c and z = −c.",
    (a,b,c), [mesh(lambda u,v,sign=sign: two_sheet(u,v,sign)) for sign in (-1,1)],
    lambda x,y,z: (x/a)**2+(y/b)**2-(z/c)**2+1))

a, b, c = 1.66, 1.66, 1.0
lim = 3.0
def saddle(u,v):
    x, y = lim*(2*u-1), lim*(2*v-1)
    return x, y, c*((x/a)**2-(y/b)**2)
surfaces.append(spec(
    "hyperbolic-paraboloid", "Hyperbolic paraboloid", equation(Z1, EQ, X, MINUS, Y),
    "z over c equals x squared over a squared minus y squared over b squared.",
    "A saddle. The xz-plane and yz-plane produce parabolas opening in opposite directions.",
    (a,b,c), [mesh(saddle, rows=50, cols=50, periodic=False)],
    lambda x,y,z: z/c-(x/a)**2+(y/b)**2))


CSS = r"""
:root {
  color-scheme: light; font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  color: #162b43; background: #fff; --border:#cbd6e0; --muted:#42576c;
  --ink:#102c43; --accent:#05658a;
}
* { box-sizing: border-box; }
body { margin:0; }
main { max-width:1440px; margin:0 auto; padding:24px clamp(12px, 2.5vw, 34px) 26px; }
.page-header { display:flex; align-items:flex-end; justify-content:space-between; gap:20px; margin-bottom:22px; }
h1 { margin:0 0 6px; color:var(--ink); font-size:clamp(1.55rem, 3.0vw, 2.2rem); line-height:1.2; letter-spacing:-.025em; }
.page-header p { margin:0; color:var(--muted); font-size:.94rem; line-height:1.5; }
.grid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:16px; align-items:stretch; }
.card { border:1px solid var(--border); border-radius:10px; overflow:hidden; min-width:0;
  display:flex; flex-direction:column; background:#fff; box-shadow:0 1px 2px #152b4410; }
.card-head { padding:17px 15px 5px; text-align:center; min-height:112px; display:flex; flex-direction:column; justify-content:center; }
h2 { margin:0; font-size:clamp(1.02rem,1.65vw,1.28rem); line-height:1.32; font-weight:700; color:var(--ink); }
.equation { margin:10px 0 6px; min-height:41px; display:flex; align-items:center; justify-content:center; font-size:clamp(1.03rem,1.5vw,1.25rem); }
.equation math { max-width:100%; }
.plot-area { position:relative; height:clamp(245px, 26vw, 385px); margin:0 8px; background:#fff; }
canvas { width:100%; height:100%; display:block; cursor:grab; touch-action:pan-y pinch-zoom; border-radius:6px; }
canvas:active { cursor:grabbing; touch-action:none; }
canvas:focus-visible, button:focus-visible, summary:focus-visible { outline:3px solid #0a70ab; outline-offset:3px; }
.controls { display:flex; justify-content:center; align-items:center; gap:7px; padding:8px 10px 12px; flex-wrap:wrap; margin-top:auto; }
button { display:inline-flex; justify-content:center; align-items:center; gap:6px; border:1px solid #a7b7c5;
  background:white; color:#173b53; letter-spacing:.005em; font:600 .82rem system-ui,sans-serif;
  border-radius:6px; min-height:36px; padding:7px 10px; cursor:pointer; }
button:hover { background:#eef6fa; border-color:#5683a0; }
button:active { background:#deedf4; }
.icon-button { width:36px; font-size:1.12rem; padding:5px; }
.plot-actions { display:flex; gap:6px; padding-left:6px; }
.help { display:flex; align-items:flex-start; gap:10px; margin:0 0 10px; }
.help p { margin:0; font-size:.9rem; color:var(--muted); line-height:1.5; }
.card-note { border-top:1px solid #dce5eb; padding:10px 13px 13px; color:var(--muted); font-size:.82rem; line-height:1.52; min-height:66px; }
.card-note p { margin:0; }
.card-note .params { margin-top:5px; font-size:.77rem; color:#405769; font-variant-numeric:tabular-nums; }
.sr-only { position:absolute; width:1px; height:1px; padding:0; margin:-1px; overflow:hidden; clip:rect(0,0,0,0); white-space:nowrap; border:0; }
.footer { margin:14px 0 0; color:var(--muted); font-size:.82rem; }
[hidden] { display:none !important; }
.single .grid { max-width:700px; margin:0 auto; grid-template-columns:1fr; }
.single .plot-area { height:clamp(300px, 62vw, 510px); }
.single .page-header { max-width:700px; margin-inline:auto; }
.single .footer { max-width:700px; margin-inline:auto; }
.embedded main { padding:12px; }
.embedded .page-header { margin-bottom:15px; }
.embedded .footer { margin-top:10px; }
@media (max-width:920px) {
  .grid { grid-template-columns:repeat(2,minmax(0,1fr)); gap:12px; }
  .plot-area { height:clamp(260px, 40vw, 365px); }
}
@media (max-width:570px) {
  main { padding:14px 10px; }
  .page-header { display:block; margin-bottom:16px; }
  .page-header button { margin-top:10px; }
  .grid { grid-template-columns:1fr; }
  .plot-area { height:clamp(255px, 81vw, 370px); }
  .card-head { min-height:100px; padding-top:14px; }
  .card-note { min-height:0; }
}
@media print {
  .grid { grid-template-columns:repeat(3,minmax(0,1fr)); gap:8px; }
  .controls, .reset-all, .page-header p, .footer { display:none; }
  .card { break-inside:avoid; box-shadow:none; }
  .plot-area { height:230px; }
  .card-note { padding:7px; }
  main { padding:0; }
}
"""


JS = r"""
(() => {
  "use strict";
  const DATA = JSON.parse(document.getElementById("surface-data").textContent);
  const params = new URLSearchParams(location.search);
  const requestedSlug = params.get("surface");
  const activeSlug = requestedSlug === "paraboloid" ? "elliptic-paraboloid" : requestedSlug;
  const validSlug = DATA.some(s => s.slug === activeSlug);
  if (validSlug) document.body.classList.add("single");
  if (params.get("embed") === "1") document.body.classList.add("embedded");
  const DEFAULT = {yaw:-0.70, elevation:0.38, zoom:1};
  const clamp = (x,a,b) => Math.max(a,Math.min(b,x));
  const mix = (a,b,t) => Math.round(a + (b-a)*t);
  const AXIS = 4.6;
  const light = [-0.45,0.72,0.53];
  const graphs = [];

  function normal(a,b,c,d) {
    const u=[b[0]-a[0],b[1]-a[1],b[2]-a[2]];
    const v=[d[0]-a[0],d[1]-a[1],d[2]-a[2]];
    let n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];
    let len=Math.hypot(...n);
    if (len < 1e-10) {
      const w=[c[0]-a[0],c[1]-a[1],c[2]-a[2]];
      n=[w[1]*v[2]-w[2]*v[1],w[2]*v[0]-w[0]*v[2],w[0]*v[1]-w[1]*v[0]];
      len=Math.hypot(...n);
    }
    return len > 1e-10 ? n.map(x=>x/len) : [0,0,1];
  }

  class Graph {
    constructor(surface, card) {
      this.surface=surface;
      this.card=card;
      this.canvas=card.querySelector("canvas");
      this.ctx=this.canvas.getContext("2d");
      this.state={...DEFAULT};
      this.parts=surface.parts.map(part=>({
        vertices:part.vertices,
        faces:part.faces.map(ids=>({ids,normal:normal(...ids.map(i=>part.vertices[i]))}))
      }));
      this.frame=0;
      this.drag=null;
      this.bind();
      new ResizeObserver(()=>this.requestDraw()).observe(this.canvas);
      this.requestDraw();
    }
    reset(){ this.state={...DEFAULT}; this.requestDraw(); }
    rotate(dx,dy) {
      this.state.yaw+=dx;
      this.state.elevation=clamp(this.state.elevation+dy,-1.48,1.48);
      this.requestDraw();
    }
    zoom(amount){this.state.zoom=clamp(this.state.zoom*amount,0.58,1.75);this.requestDraw();}
    requestDraw(){
      if (!this.frame) this.frame=requestAnimationFrame(()=>{
        this.frame=0; this.draw();
      });
    }
    bind(){
      const c=this.canvas;
      c.addEventListener("pointerdown",e=>{
        if(e.pointerType==="mouse" && e.button!==0) return;
        this.drag={id:e.pointerId,x:e.clientX,y:e.clientY,kind:e.pointerType,active:e.pointerType!=="touch"};
        if(this.drag.active) c.setPointerCapture(e.pointerId);
      });
      c.addEventListener("pointermove",e=>{
        const d=this.drag;
        if(!d || e.pointerId!==d.id) return;
        const dx=e.clientX-d.x,dy=e.clientY-d.y;
        if(!d.active) {
          if(Math.abs(dx)<7 && Math.abs(dy)<7) return;
          if(Math.abs(dy)>Math.abs(dx)) { this.drag=null; return; }
          d.active=true;
          c.setPointerCapture(e.pointerId);
        }
        this.rotate(dx*.009,dy*.009); d.x=e.clientX;d.y=e.clientY;
      });
      const end=e=>{if(this.drag && e.pointerId===this.drag.id) this.drag=null;};
      c.addEventListener("pointerup",end);
      c.addEventListener("pointercancel",end);
      c.addEventListener("lostpointercapture",end);
      c.addEventListener("keydown",e=>{
        const commands={
          ArrowLeft:()=>this.rotate(-.16,0), ArrowRight:()=>this.rotate(.16,0),
          ArrowUp:()=>this.rotate(0,-.16), ArrowDown:()=>this.rotate(0,.16),
          "+":()=>this.zoom(1.15), "=":()=>this.zoom(1.15),
          "-":()=>this.zoom(1/1.15), "_":()=>this.zoom(1/1.15),
          Home:()=>this.reset()
        };
        if(commands[e.key]){e.preventDefault();commands[e.key]();}
      });
      this.card.querySelectorAll("button[data-action]").forEach(b=>b.addEventListener("click",()=>{
        const actions={left:()=>this.rotate(-.22,0),right:()=>this.rotate(.22,0),
          up:()=>this.rotate(0,-.22),down:()=>this.rotate(0,.22),
          in:()=>this.zoom(1.15),out:()=>this.zoom(1/1.15),reset:()=>this.reset()};
        actions[b.dataset.action]();
      }));
    }
    draw(){
      const c=this.canvas, ctx=this.ctx, rect=c.getBoundingClientRect();
      if(!ctx || rect.width < 4 || rect.height < 4) return;
      const dpr=Math.min(2,window.devicePixelRatio||1);
      const w=rect.width,h=rect.height;
      const pw=Math.round(w*dpr),ph=Math.round(h*dpr);
      if(c.width!==pw || c.height!==ph) {c.width=pw;c.height=ph;}
      ctx.setTransform(dpr,0,0,dpr,0,0);
      ctx.clearRect(0,0,w,h);
      ctx.fillStyle="#ffffff";ctx.fillRect(0,0,w,h);
      const scale=Math.min(w,h)*.089*this.state.zoom;
      const cx=w/2,cy=h/2+1;
      const yaw=this.state.yaw,elev=this.state.elevation;
      const sy=Math.sin(yaw),cyaw=Math.cos(yaw),se=Math.sin(elev),ce=Math.cos(elev);
      const rotate=(x,y,z)=>{
        const horizontal=cyaw*x-sy*y;
        const deep=sy*x+cyaw*y;
        return [horizontal,ce*z-se*deep,ce*deep+se*z];
      };
      const project=v=>{
        const r=rotate(...v);
        return [cx+scale*r[0],cy-scale*r[1],r[2]];
      };
      const axes=[
        {vector:[1,0,0],name:"x",color:"#43596d"},
        {vector:[0,1,0],name:"y",color:"#43596d"},
        {vector:[0,0,1],name:"z",color:"#43596d"}
      ];
      const segment=(p,q,color,width=1)=>{
        ctx.strokeStyle=color;ctx.lineWidth=width;ctx.beginPath();
        ctx.moveTo(p[0],p[1]);ctx.lineTo(q[0],q[1]);ctx.stroke();
      };
      // Draw axes before the surface so solid surfaces naturally occlude the interior.
      const axisInfo=axes.map(a=>({a,lo:project(a.vector.map(i=>-AXIS*i)),hi:project(a.vector.map(i=>AXIS*i))}));
      for(const {a,lo,hi} of axisInfo) {
        segment(lo,hi,"#75879a",1);
        const dir=[hi[0]-lo[0],hi[1]-lo[1]];
        const len=Math.hypot(...dir)||1,n=[-dir[1]/len,dir[0]/len];
        for(const t of [-4,-2,2,4]){
          const p=project(a.vector.map(i=>i*t));
          segment([p[0]-n[0]*3,p[1]-n[1]*3],[p[0]+n[0]*3,p[1]+n[1]*3],"#75879a",.9);
          // Labels at the outer ticks remain readable even for large surfaces.
          ctx.fillStyle="#526579";ctx.font="11px system-ui,sans-serif";
          ctx.textAlign="center";ctx.textBaseline="middle";
          ctx.fillText(String(t),p[0]+n[0]*11,p[1]+n[1]*11);
        }
      }
      const polygons=[];
      for(const part of this.parts){
        const projected=part.vertices.map(project);
        for(const face of part.faces){
          const pts=face.ids.map(i=>projected[i]);
          const depth=pts.reduce((sum,p)=>sum+p[2],0)/pts.length;
          const n=rotate(...face.normal);
          // Two-sided lighting: render both faces of an open quadric surface.
          const facing=n[2]<0?n.map(x=>-x):n;
          const diffuse=Math.max(0,facing[0]*light[0]+facing[1]*light[1]+facing[2]*light[2]);
          const t=clamp(.12+.81*diffuse+.035*depth,0,1);
          polygons.push({pts,depth,t});
        }
      }
      polygons.sort((a,b)=>a.depth-b.depth);
      for(const {pts,t} of polygons){
        const color="rgb("+mix(19,151,t)+","+mix(55,214,t)+","+mix(94,235,t)+")";
        ctx.beginPath();ctx.moveTo(pts[0][0],pts[0][1]);
        pts.slice(1).forEach(p=>ctx.lineTo(p[0],p[1]));
        ctx.closePath();ctx.fillStyle=color;ctx.fill();
        ctx.lineWidth=.45;ctx.strokeStyle=color;ctx.stroke();
      }
      // Axis tips and variable names are always visible, outside the plotted surface.
      for(const {a,lo,hi} of axisInfo) {
        const dir=[hi[0]-lo[0],hi[1]-lo[1]], len=Math.hypot(...dir)||1;
        const ux=dir[0]/len,uy=dir[1]/len;
        const bx=hi[0]-ux*8,by=hi[1]-uy*8;
        ctx.fillStyle=a.color;ctx.beginPath();ctx.moveTo(hi[0],hi[1]);
        ctx.lineTo(bx-uy*3.2,by+ux*3.2);ctx.lineTo(bx+uy*3.2,by-ux*3.2);
        ctx.closePath();ctx.fill();
        ctx.font="italic 600 14px system-ui,sans-serif";ctx.textAlign="center";ctx.textBaseline="middle";
        ctx.fillText(a.name,clamp(hi[0]+ux*13,9,w-9),clamp(hi[1]+uy*13,9,h-9));
      }
    }
  }

  DATA.forEach(s=>{
    const card=document.getElementById(s.slug);
    if(validSlug && s.slug!==activeSlug){card.hidden=true;return;}
    graphs.push(new Graph(s,card));
  });
  if(validSlug) {
    document.getElementById("chart-title").textContent=DATA.find(s=>s.slug===activeSlug).name;
    document.getElementById("reset-all").hidden=true;
    document.title=DATA.find(s=>s.slug===activeSlug).name+" | Quadric surfaces";
  }
  document.getElementById("reset-all").addEventListener("click",()=>graphs.forEach(g=>g.reset()));
})();
"""


def body_card(s):
    slug, name = s["slug"], s["name"]
    a,b,c = s["params"]
    eq = s["equation"].replace("<math ", f"<math aria-label=\"{escape(s['speech'])}\" ", 1)
    return f"""
    <article class="card" id="{slug}" aria-labelledby="{slug}-title">
      <div class="card-head">
        <h2 id="{slug}-title">{escape(name)}</h2>
        <div class="equation">{eq}</div>
      </div>
      <div class="plot-area">
        <canvas tabindex="0" role="img" aria-label="Interactive three-dimensional graph of {escape(name)}."
          aria-describedby="{slug}-description plot-keyboard">{escape(s['description'])}</canvas>
      </div>
      <div class="controls" aria-label="View controls for {escape(name)}">
        <button class="icon-button" data-action="left" title="Rotate left" aria-label="Rotate {escape(name)} left">↶</button>
        <button class="icon-button" data-action="right" title="Rotate right" aria-label="Rotate {escape(name)} right">↷</button>
        <button class="icon-button" data-action="up" title="Tilt up" aria-label="Tilt {escape(name)} up">↑</button>
        <button class="icon-button" data-action="down" title="Tilt down" aria-label="Tilt {escape(name)} down">↓</button>
        <div class="plot-actions">
          <button class="icon-button" data-action="out" title="Zoom out" aria-label="Zoom out on {escape(name)}">−</button>
          <button class="icon-button" data-action="in" title="Zoom in" aria-label="Zoom in on {escape(name)}">+</button>
          <button data-action="reset" aria-label="Reset view of {escape(name)}">Reset view</button>
        </div>
      </div>
      <div class="card-note" id="{slug}-description">
        <p>{escape(s['description'])}</p>
        <p class="params">Shown with <i>a</i> = {a:g}, <i>b</i> = {b:g}, <i>c</i> = {c:g}.</p>
      </div>
    </article>"""


def main():
    # Keep the page self-contained; only geometry is transmitted as JSON.
    data = [{k:v for k,v in s.items() if k in ("slug","name","parts")} for s in surfaces]
    data_json = json.dumps(data,separators=(",",":")).replace("</","<\\/")
    cards = "".join(body_card(s) for s in surfaces)
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Quadric surfaces</title>
<style>{CSS}</style>
</head>
<body>
<main>
  <header class="page-header">
    <div>
      <h1 id="chart-title">Quadric Surfaces Chart</h1>
      <p>Drag a surface to rotate it. Use the controls to zoom or reset the view. All constants are positive.</p>
    </div>
    <button class="reset-all" id="reset-all">Reset all views</button>
  </header>
  <p class="sr-only" id="plot-keyboard">Focus the graph and use the arrow keys to rotate. Plus and minus zoom. Home resets the view.</p>
  <section class="grid" aria-label="Six standard quadric surfaces">{cards}
  </section>
  <p class="footer">The unbounded surfaces are shown over finite plotting ranges.</p>
  <noscript><p>The equations and descriptions are available above. Enable JavaScript to see and rotate the graphs.</p></noscript>
</main>
<script type="application/json" id="surface-data">{data_json}</script>
<script>{JS}</script>
</body>
</html>"""
    OUT.write_text(html,encoding="utf-8")
    print(f"Generated {OUT} ({OUT.stat().st_size:,} bytes). Verified all mesh vertices against their equations.")


if __name__ == "__main__":
    main()
