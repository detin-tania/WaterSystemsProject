# -*- coding: utf-8 -*-
"""
Created on Tue Nov 17 11:32:38 2026

@author: jwerfvander
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

## Import rainfall and ET0 ##

rainfall = [0, 0, 0, 0, 0, 1, 2, 4, 6, 10, 10, 10.5, 10.5, 10, 5, 4, 3, 3, 3, 2, 1.2, 1.2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, ]
dt = 5 #min
evap = [0.5, 0.5, 0.5, 0.5, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0] + [0.5]*16

plt.plot(rainfall)

roof_param = {'vmin': 0,
              'vmax':2,
              'qmax':100,
              'area':50}

garden_paved_param = {'vmin':0,
                      'vmax':1.5,
                      'area':25}

unpaved_param = {'vmin': 0,
                 'infil_cap': 40,
                 'area': 25}

sewer_param = {'vmin': 0,
               'vmax': 8, 
               'qmax_pump': 0.7,
               'qmax_cso': 25}

sewer_flooding = np.zeros(len(rainfall))
sewer_volume = np.zeros(len(rainfall))
cso_outfall = np.zeros(len(rainfall))
pump_volume = np.zeros(len(rainfall))


infiltration = np.zeros(len(rainfall))
unpaved_runoff = np.zeros(len(rainfall))
unpaved_storage = np.zeros(len(rainfall))

roof_storage = np.zeros(len(rainfall))
roof_runoff = np.zeros(len(rainfall))

garden_paved_storage = np.zeros(len(rainfall))
garden_paved_runoff = np.zeros(len(rainfall))


for i, rain in enumerate(rainfall[:-1], start=1):
    print(i)
   
    ## Roof ##
    qin_roof = (rain/1000/12)*roof_param['area'] # First we calculate the total inflow. Check units!
        
    if qin_roof + roof_storage[i-1] - evap[i]/1000/(60/dt) <= (roof_param['area']*
                                                               roof_param['vmax']/1000):
        roof_runoff[i] = 0
        roof_storage[i] = max(0, roof_storage[i-1]+qin_roof - evap[i]/1000/12)
        
    else:
        roof_storage[i] = roof_param['area']*roof_param['vmax']/1000
        roof_runoff[i] = (qin_roof - evap[i]/1000/12 -
                          (roof_param['area']*roof_param['vmax']/1000-
                           roof_storage[i-1]))
        
    
    ## Garden Paved ##
    
    qin_garden_paved = (rain/1000/12)*garden_paved_param['area']
        
    if qin_garden_paved + garden_paved_storage[i-1] - evap[i]/1000/(60/dt) <= (garden_paved_param['area']*
                                                               garden_paved_param['vmax']/1000):
        garden_paved_runoff[i] = 0
        garden_paved_storage[i] = max(0, garden_paved_storage[i-1]+qin_garden_paved - evap[i]/1000/12)
        
    else:
        garden_paved_storage[i] = garden_paved_param['area']*garden_paved_param['vmax']/1000
        garden_paved_runoff[i] = (qin_garden_paved - evap[i]/1000/12 -
                          (garden_paved_param['area']*garden_paved_param['vmax']/1000-
                           garden_paved_storage[i-1]))
    
    
    ## Unpaved ##
    
    qin_unpaved = (rain/1000/12)*unpaved_param['area']
    
    if qin_unpaved > 0:
        
        infiltration[i] = min(qin_unpaved, (unpaved_param['infil_cap']/1000/12)*unpaved_param['area'])
        
        qin_unpaved -= infiltration[i]
        
        
    if qin_unpaved > 0 :
        
        qin_unpaved -= max(0,(evap[i]/1000/12)*unpaved_param['area'])
        
    if qin_unpaved > 0:
        
        unpaved_runoff[i] = qin_unpaved
    

    ## Sewer ##
    
    qin_sewer = unpaved_runoff[i] + garden_paved_runoff[i] + roof_runoff[i]
    sewer_volume[i] = sewer_volume[i-1] + qin_sewer
    
    if sewer_volume[i] > 0:
        pump_volume[i] = min((sewer_param['qmax_pump']/1000/12)*100,
                             sewer_volume[i])
        sewer_volume[i] -= pump_volume[i]
    if sewer_volume[i] > sewer_param['vmax']*100/1000:
        cso_outfall[i] = min((sewer_param['qmax_cso']/1000/12)*12, 
                             sewer_volume[i]*100/1000-sewer_param['vmax']*100/1000)
        sewer_volume[i] -= cso_outfall[i]
    if sewer_volume[i] > sewer_param['vmax']*100/1000:
        sewer_flooding[i] = sewer_volume[i]-sewer_param['vmax']*100/1000
        sewer_volume[i] = sewer_param['vmax']*100/1000

