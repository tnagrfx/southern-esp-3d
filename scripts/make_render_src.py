# สร้าง render_src.html จากไฟล์แบบจำลองหลัก: เพิ่มตัวควบคุมกล้อง window.__cam และปรับขนาดป้าย/เส้น/คำบรรยายสำหรับวิดีโอ 1080p
import sys
# usage: make_render_src.py <html แบบจำลอง> [ไฟล์ผลลัพธ์] [ctx]
SRC=sys.argv[1] if len(sys.argv)>1 else 'index.html'; OUT=sys.argv[2] if len(sys.argv)>2 else 'render_src.html'; CTX=len(sys.argv)>3
s=open(SRC).read()
TITLE='ภูมิประเทศและท้องทะเล พื้นที่ศึกษาแผนผังภูมินิเวศภาคใต้'+(' และพื้นที่โดยรอบ' if CTX else '')
s=s.replace("window.__ready=true;","""window.__cam=(az,el,dist,tx,ty)=>{anim=null;controls.enableDamping=false;controls.target.set(tx,ty,0);const a=az*Math.PI/180,e=el*Math.PI/180;
camera.position.set(tx+dist*Math.cos(e)*Math.sin(a),ty+dist*Math.cos(e)*Math.cos(a),dist*Math.sin(e));controls.update();renderFrame();};
window.__ready=true;""")
for a,b in [("lineMat(0xffffff,5.2,0.8,PAT.halo), coreMat=lineMat(0x161616,2.3,1,PAT.core)","lineMat(0xffffff,7,0.8,PAT.halo), coreMat=lineMat(0x161616,3.1,1,PAT.core)"),
            ("coreMat.dashSize=haloMat.dashSize=34*pw;","coreMat.dashSize=haloMat.dashSize=46*pw;"),
            ("</body>",'<div id="cap" style="position:fixed;left:36px;top:28px;z-index:9;font:600 24px/1.3 Sarabun,sans-serif;color:#e8eef3;text-shadow:0 1px 4px #000">'+TITLE+'<div style="font-weight:400;font-size:16px;color:#b8c6d2;margin-top:2px">แบบจำลอง 3 มิติ · ตัวคูณความสูง ×4 · ผิวน้ำทะเลระดับ 0.00 ม.</div></div></body>'),
            (".lbl{position:fixed;left:0;top:0;pointer-events:none;font-size:13.5px;",".lbl{position:fixed;left:0;top:0;pointer-events:none;font-size:16px;font-family:Sarabun,sans-serif;"),
            ("#attr{position:fixed;right:10px;bottom:8px;font-size:11.5px;","#attr{position:fixed;right:16px;bottom:12px;font-size:12px;font-family:Sarabun,sans-serif;background:rgba(11,22,34,.75);padding:3px 10px;border-radius:6px;")]+(
            [(".lbl.ctx{font-weight:500;font-size:13px;",".lbl.ctx{font-weight:500;font-size:15px;")] if CTX else []):
    assert a in s,a[:50]; s=s.replace(a,b)
open(OUT,'w').write(s)
