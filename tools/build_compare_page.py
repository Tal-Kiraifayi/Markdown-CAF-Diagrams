"""Build a self-contained HTML page that converts Visio masters with the prototype
converter and finds, by pixels, the best-matching SVG in Microsoft's SVG download.

Usage: python -I tools/build_compare_page.py <inventory.csv> <m365-visio dir> <m365-svg dir> <out.html>

Run it headless, for example
  msedge --headless --virtual-time-budget=600000 --dump-dom out.html > out.txt
and read the TSV in <pre id="result">: per master, the best and second-best SVG
in the same colour family (all shades), each with mask IoU and mean colour
difference after both images are cropped to their art and scaled to 64 px.
IoU 1.0 = identical silhouette; colour difference 0 = identical colours (0-255).
"""
import base64
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import visio_master_to_svg as conv  # noqa: E402

FAMILY_FOLDERS = {
    "msftblue": ["Microsoft Blue"],
    "teamspurple": ["Teams Purple"],
    "productcolors": ["Microsoft Purple", "Planner Green", "Project Green", "SharePoint Teal"],
}

JS = r"""
const N = 64;
function load(src){return new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>r(null);i.src=src;});}
function raster(img){
  const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');
  const s=Math.min(256/img.width,256/img.height);g.drawImage(img,0,0,img.width*s,img.height*s);
  const d=g.getImageData(0,0,256,256).data;let x0=256,y0=256,x1=-1,y1=-1;
  for(let y=0;y<256;y++)for(let x=0;x<256;x++)if(d[(y*256+x)*4+3]>16){if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y;}
  if(x1<0)return null;
  const o=document.createElement('canvas');o.width=o.height=N;const og=o.getContext('2d');
  const w=x1-x0+1,h=y1-y0+1,k=Math.min(N/w,N/h);
  og.drawImage(c,x0,y0,w,h,(N-w*k)/2,(N-h*k)/2,w*k,h*k);
  return og.getImageData(0,0,N,N).data;}
function score(A,B){let inter=0,uni=0,diff=0,n=0;
  for(let i=0;i<N*N;i++){const ia=A[i*4+3]>128,ib=B[i*4+3]>128;if(ia&&ib)inter++;if(ia||ib)uni++;
    if(ia&&ib){diff+=(Math.abs(A[i*4]-B[i*4])+Math.abs(A[i*4+1]-B[i*4+1])+Math.abs(A[i*4+2]-B[i*4+2]))/3;n++;}}
  return [uni?inter/uni:0, n?diff/n:255];}
(async()=>{
  const sv={};for(const [k,src] of Object.entries(SVGS)){const i=await load(src);sv[k]=i&&raster(i);}
  const out=[];
  for(const m of MASTERS){
    const i=await load(m.src);const A=i&&raster(i);
    if(!A){out.push([m.id,'render-failed'].join('\t'));continue;}
    const res=[];for(const k of m.cands){if(!sv[k])continue;const [iou,cd]=score(A,sv[k]);res.push([k,iou,cd]);}
    // rank: silhouette first, colour as tie-break (colour diff scaled to an IoU-like penalty)
    res.sort((p,q)=>(q[1]-q[2]/255)-(p[1]-p[2]/255));
    const f=r=>r?[r[0],r[1].toFixed(3),r[2].toFixed(1)].join('\t'):'\t\t';
    out.push([m.id,'ok',f(res[0]),f(res[1])].join('\t'));}
  document.getElementById('result').textContent=out.join('\n');})();
"""


def data_uri(svg_bytes):
    return "data:image/svg+xml;base64," + base64.b64encode(svg_bytes).decode()


def main(inventory, visio_dir, svg_dir, out_html):
    svg_root = Path(svg_dir)
    rows = [r for r in csv.DictReader(open(inventory, encoding="utf-8"))
            if r["colour_theme"] in FAMILY_FOLDERS
            and (r["role"] == "icon" or r["helper_kind"].startswith("artifact"))]
    svgs, family_keys = {}, {}
    for fam, folders in FAMILY_FOLDERS.items():
        keys = []
        for folder in folders:
            for f in sorted((svg_root / folder).rglob("*.svg")):
                key = f.relative_to(svg_root).as_posix()
                svgs[key] = data_uri(f.read_bytes())
                keys.append(key)
        family_keys[fam] = keys
    stencils, masters = {}, []
    for r in rows:
        if r["stencil"] not in stencils:
            styles, ms = conv.load_stencil(Path(visio_dir) / f"{r['stencil']}.vssx")
            stencils[r["stencil"]] = (styles, {n: (w, h, x) for n, w, h, x in ms})
        styles, ms = stencils[r["stencil"]]
        w, h, xml = ms[r["master"]]
        svg, _ = conv.master_to_svg(xml, w, h, styles)
        masters.append({"id": f"{r['stencil']}|{r['master_id']}", "src": data_uri(svg.encode()),
                        "cands": family_keys[r["colour_theme"]]})
    html = ("<html><body><pre id='result'>running</pre><script>const SVGS=" + json.dumps(svgs)
            + ";const MASTERS=" + json.dumps(masters) + ";" + JS + "</script></body></html>")
    Path(out_html).write_text(html, encoding="utf-8")
    print(f"{len(masters)} masters, {len(svgs)} candidate SVGs")


if __name__ == "__main__":
    main(*sys.argv[1:5])
