
import matplotlib.pyplot as plt
from   scipy.io import loadmat
import numpy as np
import pandas as pd

## Custom styles
##################
plt.rcdefaults()

FS = 9

plt.rc('grid'  ,alpha=0.15)
plt.rc('grid'  ,linestyle='-.') 
plt.rc('figure',labelsize=FS+2)
plt.rc('axes'  ,titlesize=FS) 
plt.rc('axes'  ,labelsize=FS) 
plt.rc('legend',fontsize =FS-1) 
plt.rc('legend',facecolor='w')
plt.rc('lines' ,linewidth=0.5)    

plt.rcParams.update({"font.family": "serif","font.serif":  "Times New Roman"})


def get_RSS(data_y, data_fit):
    
    return np.sum(  (data_y - data_fit)**2 )


def get_RMSE(data_y, data_fit):
    
    N = data_y.size
    
    return np.sqrt(  get_RSS(data_y, data_fit) / N)

def get_AIC(data_y, data_fit, k=4):
    
    N = data_y.size
    
    return N * np.log( get_RSS(data_y, data_fit) / N ) + 2*k
    
    
def get_BIC(data_y, data_fit, k=2):
    
    N = data_y.size
     
    return N * np.log( get_RSS(data_y, data_fit) / N ) + k*np.log(N)
    

def plot_subplots(data_0_1,data_3_2,title):

    ar           = 0.8
    cm2in        = 1/2.54
    figw         = 18*cm2in
    figh         = figw*ar**-1 
    fig, ax_arr  = plt.subplots(6,2,constrained_layout=True,figsize=(figw,figh),sharex=True)
    ar           = ar**-1
    xla          = r'Time (s)'
    yla          = r'Strain (%)'

    leg    = [r'B50/70',r'10\%CR',r'3\%SBS',r'2\%SASOBIT',r'8\%CR+3\%SBS',r'8\%CR+3\%SBS+2\%SASOBIT']
    color  = ['tab:blue','tab:orange']

    for col in range(2):

        if col==0: file = data_0_1
        if col==1: file = data_3_2

        data       =  loadmat(file)
        myStruct   =  data['myStruct']
        data_y     =  myStruct['data'    ][0, 0]
        data_fit   =  myStruct['fit_data'][0, 0]
        fit_params =  myStruct['fit_params'][0, 0]
        t          =  data_y[:,0]

        for row in range(6):
            axi = ax_arr[row,col]
            axi.scatter( t,data_y[:,row+1],s=0.25,c='k',lw = 0)
            axi.plot(    t,data_fit[:,row+1],color=color[col],label=leg[row])
            axi.legend()

            if row<5:
               axi.tick_params(axis='x', length=0, direction='in', width=0)


    load = [0.1,3.2]
    
    data_dict = {0:[],1:[]}
    
    for col in range(2):

        if col==0: file = data_0_1
        if col==1: file = data_3_2

        data       =  loadmat(file)
        myStruct   =  data['myStruct']
        data_y     =  myStruct['data'      ][0, 0]
        data_fit   =  myStruct['fit_data'  ][0, 0]
        fit_params =  myStruct['fit_params'][0, 0]
        
        if file.find('damper')<0:
            
            for row in range(6):
                Z1 = fit_params[row,0]
                Z2 = fit_params[row,1]
                n1 = fit_params[row,2]
                n2 = fit_params[row,3]
                R2 = fit_params[row,4]
                
                data_yi   = data_y[:,row+1]
                data_fiti = data_fit[:,row+1]
                
                RMSE = get_RMSE(data_yi, data_fiti)
                AIC  = get_AIC( data_yi, data_fiti, k=4)
                BIC  = get_BIC( data_yi, data_fiti, k=4)
                
                data_dict[col].append({
                'Sample':f'Sample{row+1}',
                'Load': load[col],
                'E1':  Z1,
                'E2':  Z2,
                'n1':  n1,
                'n2':  n2,
                'R^2': R2,
                'RMSE': RMSE,
                'AIC':  AIC,
                'BIC':  BIC})
        else:
            
            for row in range(6):
                alfa = fit_params[row,0]
                eta  = fit_params[row,1]
                R2   = fit_params[row,2]
                
                data_yi   = data_y[:,row+1]
                data_fiti = data_fit[:,row+1]
                
                RMSE = get_RMSE(data_yi, data_fiti)
                AIC  = get_AIC( data_yi, data_fiti, k=4)
                BIC  = get_BIC( data_yi, data_fiti, k=4)
                
                data_dict[col].append({
                'Sample':f'Sample{row+1}',
                'Load':  load[col],
                'alpha': alfa,
                'eta':   eta,
                'R^2':   R2,
                'RMSE':  RMSE,
                'AIC':   AIC,
                'BIC':   BIC})
               

    fig.supxlabel(xla)
    fig.supylabel(yla)
    fig.suptitle(title)
    
    return pd.DataFrame(data_dict[0]),pd.DataFrame(data_dict[1])
                