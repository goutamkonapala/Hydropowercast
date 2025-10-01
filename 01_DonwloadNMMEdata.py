import numpy as np
from pydap.client import open_url
from netCDF4 import Dataset    

varlist=["prec","tmax","tmin","ugrd","vgrd"]
varunits=["mm/day","Kelvin","Kelvin","m/s","m/s"]
varnames=["Total Precipitation","Temperature Max","Temperature Min","U-wind Speed","V-wind speed"]


for i in range(3,len(varlist)):
    url = "http://iridl.ldeo.columbia.edu/SOURCES/.Models/.NMME/.CanCM4i/.HINDCAST/.MONTHLY/." + varlist[i] + "/dods"
    dataset = open_url(url)
    voi = dataset[varlist[i]]
    lat = dataset['Y']
    lon = dataset['X']
    time = dataset['S']
    longitude = lon[:].data
    latitude = lat[:].data
    timestamps = time[:].data
    latmask = (latitude>=20) & (latitude<=60)
    latidx = np.where(latmask)[0]
    lonmask = (longitude>=230) & (longitude<=300)
    lonidx = np.where(lonmask)[0]
    data = voi[:,0,:,0,latidx[0]:(latidx[-1]+1),lonidx[0]:(lonidx[-1]+1)].array[:]
    data = np.squeeze(data)
    print(data.shape,flush=True)
    datax = np.flip(data,axis=2)
    del voi
    try: ncfile.close()  # just to be safe, make sure dataset is not already open.
    except: pass
    ncfile = Dataset('/rcfs/projects/naerm/EMU/DL/downscaling/' + varlist[i] + '.nc',mode='w',format='NETCDF4_CLASSIC') 
    print(ncfile)
    lat_dim = ncfile.createDimension('lat', 41)     # latitude axis
    lon_dim = ncfile.createDimension('lon', 71)    # longitude axis
    time_dim = ncfile.createDimension('time', 456) # unlimited axis (can be appended to).
    ens_dim = ncfile.createDimension('ens', 10) # unlimited axis (can be appended to).
    
    ncfile.title='CanCM4i'
    lat = ncfile.createVariable('lat', np.float32, ('lat',))
    lat.units = 'degrees_north'
    lat.long_name = 'latitude'
    lon = ncfile.createVariable('lon', np.float32, ('lon',))
    lon.units = 'degrees_east'
    lon.long_name = 'longitude'
    time = ncfile.createVariable('time', np.float32, ('time',))
    time.units = 'months since 1960-01-01'
    time.long_name = 'time'
    ens = ncfile.createVariable('ensemble', np.float32, ('time',))
    ens.units = 'members'
    ens.long_name = 'ensemble'
    # Define a 3D variable to hold the data
    ncdata = ncfile.createVariable(varlist[i],np.float32,('time','ens','lat','lon')) # note: unlimited dimension is leftmost
    ncdata.units = varunits[i] # degrees Kelvin
    ncdata.standard_name = varnames[i] # this is a CF standard name
    print(ncdata,flush=True)
    lat[:] = np.flip(latitude[latidx[0]:(latidx[-1]+1)])
    lon[:] = longitude[lonidx[0]:lonidx[-1]+1]-360
    ncdata[:,:,:,:] = datax 
    time[:] = timestamps
    print(ncfile)
    # close the Dataset.
    ncfile.close()
