import numpy as np, rasterio, geopandas as gpd, json, gzip, base64, math
from rasterio.warp import reproject, Resampling
from rasterio.features import rasterize
from rasterio.transform import from_origin
from shapely.geometry import Polygon, MultiPolygon, LineString, MultiLineString
from shapely.ops import unary_union, linemerge
B="/mnt/user-data/uploads/ผังภูมินิเวศภาคใต้ SSD/GIS/"
SB=B+"01_ขอบเขตการปกครอง/south_boundaries.gpkg"
G=B+"03_ความสูงและความลึก/02_ความลึกท้องทะเล_GEBCO2026/"
land=gpd.read_file(SB,layer='prov_land').to_crs(3857)
ls=gpd.read_file(SB,layer='prov_land_sea').to_crs(3857)
study=gpd.read_file(SB,layer='study_area_land_sea').to_crs(3857)
def fill(g):
    if g.geom_type=='Polygon': return Polygon(g.exterior)
    return MultiPolygon([Polygon(p.exterior) for p in g.geoms])
sg=study.geometry.iloc[0]
print('study parts',len(getattr(sg,'geoms',[sg])),'holes',sum(len(p.interiors) for p in getattr(sg,'geoms',[sg])))
sfill=fill(sg)
CELL=500.0
minx,miny,maxx,maxy=sfill.bounds
x0=math.floor(minx/CELL)*CELL-CELL*2; y1=math.ceil(maxy/CELL)*CELL+CELL*2
W=int(math.ceil((maxx-x0)/CELL))+3; H=int(math.ceil((y1-miny)/CELL))+3
T=from_origin(x0,y1,CELL,CELL); print('grid',W,H,W*H)
def warp(f,res):
    with rasterio.open(f) as r:
        dst=np.full((H,W),np.nan,np.float32)
        reproject(rasterio.band(r,1),dst,src_nodata=r.nodata,dst_nodata=np.nan,dst_transform=T,dst_crs='EPSG:3857',resampling=res)
    return dst
dem=warp(B+"03_ความสูงและความลึก/01_DEM_บก_Copernicus_GLO30/DEM90m_14จังหวัดภาคใต้_ภาพรวม_UTM47.tif",Resampling.average)
bat=warp(G+"Bathymetry450m_เขตทะเล12จังหวัด_GEBCO2026_UTM47.tif",Resampling.bilinear)
tb=warp(G+"TopoBathy450m_พื้นที่ศึกษา_GEBCO2026_UTM47.tif",Resampling.bilinear)
lm=rasterize([(g,1) for g in land.geometry],out_shape=(H,W),transform=T,all_touched=False).astype(bool)
pid=rasterize([(g,i+1) for i,g in enumerate(ls.geometry)],out_shape=(H,W),transform=T).astype(np.uint8)
inside=rasterize([(sfill,1)],out_shape=(H,W),transform=T).astype(bool)
h=np.full((H,W),np.nan,np.float32)
use_land=lm&~np.isnan(dem); h[use_land]=np.maximum(dem[use_land],0)
m=np.isnan(h)&~np.isnan(bat)&inside; h[m]=bat[m]
m=np.isnan(h)&~np.isnan(dem)&inside; h[m]=np.maximum(dem[m],0)
hole=np.isnan(h)&inside&~np.isnan(tb)
print('hole cells',hole.sum(),'tb stats', np.nanpercentile(tb[hole],[0,10,50,90,100]) if hole.any() else None)
h[hole]=np.minimum(tb[hole],-1.5)  # ทะเลสาบสงขลา/ช่องว่าง: GEBCO ไม่มีความลึกที่เชื่อได้ ใช้ค่าตื้นคงที่
print('remaining nan inside',(np.isnan(h)&inside).sum())
h[~inside]=np.nan
print('min max',np.nanmin(h),np.nanmax(h),'valid',(~np.isnan(h)).sum())
# province id: name the hole as lake
pid[~inside]=0
np.save('h.npy',h); np.save('pid.npy',pid); np.save('hole.npy',hole)
json.dump(dict(x0=x0,y1=y1,cell=CELL,W=W,H=H),open('grid.json','w'))
# boundaries
geoms=[g.buffer(0) for g in ls.geometry]
bd=unary_union([g.boundary for g in geoms])
bd=linemerge(bd) if bd.geom_type!='LineString' else bd
lines=list(getattr(bd,'geoms',[bd]))
print('lines',len(lines),'total km',sum(l.length for l in lines)/1000*math.cos(math.radians(8.5)))
lines=[l.simplify(80) for l in lines if l.length>3000]
print('kept',len(lines), sum(len(l.coords) for l in lines))
json.dump([[[round((x-x0)/CELL,2),round((y1-y)/CELL,2)] for x,y in l.coords] for l in lines],open('lines.json','w'))
# labels
lab=[]
for i,r in ls.iterrows():
    lg=land[land.prov_code==r.prov_code].geometry.iloc[0]
    big=max(getattr(lg,'geoms',[lg]),key=lambda p:p.area)
    p=big.representative_point()
    lab.append(dict(code=r.prov_code,th=r.prov_th,en=r.prov_en,c=[round((p.x-x0)/CELL,1),round((y1-p.y)/CELL,1)]))
json.dump(lab,open('labels.json','w'),ensure_ascii=False)
