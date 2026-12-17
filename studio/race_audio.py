import numpy as np
def foley(s,n,span,wind,t):
    events={'trip':[.46,.56,.66],'reach':[.83],'lift':[.35,.85],'jump':[.13,.25,.77,.89],'start':[.09,.43,.67,.81,.95],'turn':[.21],'down':[.1,.54],'podium':[.15,.56,.8]}
    for u in events.get(s,[i*1.35/6 for i in range(5)]):
        r=t[:24000];w=wind[:len(r)]
        if s in ('podium','finish'):
            a=.047*np.sin((3288 if u<.4 else 4932)*r)*np.exp(-6*r)
        elif s=='trip' or (s=='start' and u==.09):
            a=(.71*w+.15*np.sin(535*r))*np.exp(-15*r)
        elif s in ('turn','down','lift'):
            a=.14*w*np.sin(np.pi*r*2)**2
        else:a=(.33*w+.064*np.sin(740*r))*np.exp(-36*r)
        yield n+round(u*span),a
    if s in ('finish','podium','lift','jump'):
        yield n,.12*wind*np.sin(np.pi*t/t[-1])
