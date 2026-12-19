# v4: выравнивание цвета по планам (лампа на фоне садилась): баланс белого по нейтральным участкам (стена, дверь, плитка)
# к общему соотношению b/r 0.835, g/r 0.937; яркость — гамма к цели (крупные планы 0.60, общие 0.645, вид сверху 0.68), не сильнее 1.25.
import numpy as np, math
M=np.load('ccs/neutral.npy',allow_pickle=True).item()
TB,TG=0.835,0.937
TGT={'A0':.60,'A1':.60,'A2':.60,'A3':.60,'A4':.645,'B0':.645,'B1':.645,'B2':.645,'B4':.645,'B3':.68,'B5':.68}
def flt(n):
    r,g,b=M[n]; gr=g/(TG*r); gb=g/(b/TB*1) ; # усиления к зелёному
    kr,kg,kb=gr,1.0,(TB*r*gr)/b
    s=max(kr,kg,kb); kr,kg,kb=kr/s,kg/s,kb/s     # не поднимаем каналы выше 1 — без пересвета
    lum=(np.array([r*kr,g*kg,b*kb])@[.2126,.7152,.0722])
    gm=min(1.25,max(0.85,math.log(lum)/math.log(TGT[n])))
    return f"colorchannelmixer=rr={kr:.4f}:gg={kg:.4f}:bb={kb:.4f}",f"eq=gamma={gm:.3f}"
if __name__=='__main__':
    for n in M: print(n,flt(n))
