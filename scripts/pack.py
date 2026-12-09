# บีบอัดกริดความสูงและรหัสจังหวัดเป็น data.json (รันหลัง prep.py)
import numpy as np, json, gzip, base64, math
h=np.load('h.npy'); pid=np.load('pid.npy'); g=json.load(open('grid.json'))
v=np.where(np.isnan(h),-32768,np.round(h*10)).astype('<i2')
R=6378137.0; yc=g['y1']-g['H']*g['cell']/2; latc=math.degrees(math.atan(math.sinh(yc/R)))
g['k']=math.cos(math.radians(latc)); g['latc']=latc
json.dump(dict(grid=g,h=base64.b64encode(gzip.compress(v.tobytes(),9)).decode(),pid=base64.b64encode(gzip.compress(pid.tobytes(),9)).decode()),open('data.json','w'))
