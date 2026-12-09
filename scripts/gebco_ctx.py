import fsspec, h5py, numpy as np, time
B=(93.9,2.4,105.8,14.2)
url='https://dap.ceda.ac.uk/bodc/gebco/global/gebco_2026/ice_surface_elevation/netcdf/GEBCO_2026.nc'
t=time.time()
f=fsspec.open(url,block_size=4*1024*1024).open(); h=h5py.File(f,'r')
k=[x for x in h.keys() if x not in ('lat','lon','crs')][0]
d=h[k]; print(k,d.shape,d.chunks,d.dtype)
lat=h['lat'][:]; lon=h['lon'][:]
i0,i1=np.searchsorted(lat,B[1]),np.searchsorted(lat,B[3]); j0,j1=np.searchsorted(lon,B[0]),np.searchsorted(lon,B[2])
a=d[i0:i1,j0:j1]
np.savez_compressed('gebco_ctx.npz',a=a,lat=lat[i0:i1],lon=lon[j0:j1])
print(a.shape,a.min(),a.max(),round(time.time()-t),'s')
