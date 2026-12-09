import asyncio, sys, math, json
from playwright.async_api import async_playwright
PKG='/tmp/package/'
# usage: vid.py test  |  vid.py frames start end outdir
MODE=sys.argv[1]

import os
P=json.load(open(os.environ.get('VIDPARAMS','vidparams.json')))  # ฉบับรอบนอก: VIDPARAMS=vidparams_ctx.json
def cam(t):  # t 0..1, ease in-out sine -> (az,dist,tx,ty)
    e=0.5-0.5*math.cos(math.pi*t); L=lambda a,b:a+(b-a)*e
    az=L(P['az0'],P['az1']); o=P.get('toff',0); r=math.radians(az)   # เลื่อนจุดมองเข้าหากล้อง → โมเดลขึ้นในกรอบ
    return (az,L(P['d0'],P['d1']),L(P['tx0'],P['tx1'])+o*math.sin(r),L(P['ty0'],P['ty1'])+o*math.cos(r))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':1920,'height':1080},device_scale_factor=1)
        async def route(r):
            u=r.request.url
            if 'cdn.jsdelivr.net/npm/three@0.160.0/' in u:
                await r.fulfill(path=PKG+u.split('three@0.160.0/')[1],headers={'content-type':'application/javascript','access-control-allow-origin':'*'})
            elif u.startswith('file:') or 'fonts.googleapis.com' in u or 'fonts.gstatic.com' in u: await r.continue_()
            else: await r.abort()
        await pg.route('**/*',route)
        await pg.goto('file:///home/claude/m3d/'+P.get('src','render_src.html'))
        await pg.wait_for_function('window.__ready===true',timeout=120000)
        await pg.evaluate("document.fonts.ready")
        ok=await pg.evaluate("Promise.all(['400','500','600'].map(w=>document.fonts.load(w+' 16px Sarabun','ก'))).then(()=>document.fonts.check('600 16px Sarabun','ก'))")
        print('Sarabun loaded:',ok)
        if not ok: raise SystemExit('ฟอนต์ Sarabun โหลดไม่ได้')
        await pg.evaluate("document.getElementById('toggle').click();for(const id of ['toggle','readout'])document.getElementById(id).style.display='none';")
        await pg.wait_for_timeout(1500)
        async def shot(t,path):
            az,d,tx,ty=cam(t)
            await pg.evaluate(f"window.__cam({az},{P['el']},{d},{tx},{ty})")
            await pg.wait_for_timeout(60)
            await pg.screenshot(path=path,type='jpeg',quality=92)
        if MODE=='test':
            for t in (0,0.5,1): await shot(t,f"{P.get('tag','test')}_{t}.jpg")
        else:
            s,e,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; n=P['n']
            for i in range(s,e):
                await shot(i/(n-1),f'{out}/f{i:04d}.jpg')
        await b.close()
asyncio.run(main())
