# กริดพื้นที่รอบนอก (context) จาก GEBCO_2026: จัตุรัสขยายจากพื้นที่ศึกษาด้านละครึ่งหนึ่ง
import numpy as np, json, gzip, base64, math, rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin, from_bounds
from scipy import ndimage
g=json.load(open('grid.json')); R=6378137.0
h=np.load('h.npy')
Ws,Hs=g['W']*g['cell'],g['H']*g['cell']; cx=g['x0']+Ws/2; cy=g['y1']-Hs/2
S=2*max(Ws,Hs); CELL=1250.0; N=int(round(S/CELL)); S=N*CELL
X0=cx-S/2; Y1=cy+S/2; T=from_origin(X0,Y1,CELL,CELL)
z=np.load('gebco_ctx.npz'); a=z['a'].astype(np.float32); lat=z['lat']; lon=z['lon']
dl=lon[1]-lon[0]
src_T=from_bounds(lon[0]-dl/2,lat[0]-dl/2,lon[-1]+dl/2,lat[-1]+dl/2,a.shape[1],a.shape[0])
ctx=np.zeros((N,N),np.float32)
reproject(a[::-1],ctx,src_transform=src_T,src_crs='EPSG:4326',dst_transform=T,dst_crs='EPSG:3857',resampling=Resampling.average)
# ค่าพื้นที่ศึกษา (500 ม.) เฉลี่ยลงกริด 1,250 ม. เพื่อให้รอยต่อเรียบ
sT=from_origin(g['x0'],g['y1'],g['cell'],g['cell'])
valid=(~np.isnan(h)).astype(np.float32); hz=np.nan_to_num(h)
sv=np.zeros((N,N),np.float32); sc=np.zeros((N,N),np.float32)
reproject(hz*valid,sv,src_transform=sT,src_crs='EPSG:3857',dst_transform=T,dst_crs='EPSG:3857',resampling=Resampling.average)
reproject(valid,sc,src_transform=sT,src_crs='EPSG:3857',dst_transform=T,dst_crs='EPSG:3857',resampling=Resampling.average)
use=sc>=0.5; ctx[use]=sv[use]/sc[use]
# เซลล์ที่อยู่ในพื้นที่ศึกษาลึกเข้าไป (กัดขอบ 3 ช่องศึกษา) จะไม่วาดใน mesh รอบนอก
er=ndimage.binary_erosion(~np.isnan(h),iterations=3).astype(np.float32)
ec=np.zeros((N,N),np.float32)
reproject(er,ec,src_transform=sT,src_crs='EPSG:3857',dst_transform=T,dst_crs='EPSG:3857',resampling=Resampling.min)
inner=(ec>=0.999).astype(np.uint8)
print('N',N,'S km merc',S/1000,'min/max',ctx.min(),ctx.max(),'inner',inner.sum())
v=np.clip(np.round(ctx),-32767,32767).astype('<i2')
b64=lambda x: base64.b64encode(gzip.compress(x.tobytes(),9)).decode()
c=dict(N=N,cell=CELL,x0=X0,y1=Y1,h=b64(v),inner=b64(inner))
json.dump(c,open('ctx.json','w')); print('ctx.json MB',len(c['h'])/1e6+len(c['inner'])/1e6)
# ป้ายบริบท
def m(lo,la): return [(lo*math.pi/180*R-g['x0'])/g['cell'],(g['y1']-R*math.log(math.tan(math.pi/4+la*math.pi/360)))/g['cell']]
L=[('เมียนมา',98.75,11.6,'land'),('มาเลเซีย',101.8,4.4,'land'),('อินโดนีเซีย (สุมาตรา)',96.9,4.3,'land'),('กัมพูชา',104.2,11.9,'land'),
   ('เวียดนาม',104.95,9.3,'land'),('ประจวบคีรีขันธ์',99.6,12.0,'land'),('เพชรบุรี',99.6,12.95,'land'),
   ('ทะเลอันดามัน',96.2,9.0,'sea'),('อ่าวไทย',101.9,11.0,'sea'),('ช่องแคบมะละกา',99.4,3.6,'sea')]
json.dump([dict(th=t,c=[round(x,1) for x in m(lo,la)],k=k) for t,lo,la,k in L],open('ctx_labels.json','w'),ensure_ascii=False)
