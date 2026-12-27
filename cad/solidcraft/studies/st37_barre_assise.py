# barre d'assise fixee au femur : point fixe dans le repere femur, ecart au bassin, jeu a la roue et a la patte
import sys,math; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
if __name__=="__main__":
    import numpy as np, st31_maquette as M, st31_core as c
    st=M.Study(); p=st.p; I=(0,10,20,30,40,50,60); H={}
    for i in I: m,_,_=st.rider(i); H[i]=(np.array([m["hip"][0],m["hip"][2]]),np.array([m["head"][0]-m["hip"][0],m["head"][2]-m["hip"][2]]))
    for nom,back,down in (("sous les fesses",0,130),("arriere des fesses",90,95),("derriere le bassin",135,20)):
        loc=[]
        for i in I:
            h,t=H[i]; up=t/np.linalg.norm(t); fw=np.array([up[1],-up[0]]); s=h-back*fw-down*up; f=p["fem"][i]; n=np.array([f[1],-f[0]]); v=s-p["K"][i]; loc.append((v@n,v@f))
        loc=np.array(loc); m0=(loc.max(0)+loc.min(0))/2
        print(nom,": point fixe",m0.round(),"glissement restant +/-",((loc.max(0)-loc.min(0))/2).round(1))
        for i in I:
            f=p["fem"][i]; n=np.array([f[1],-f[0]]); s=p["K"][i]+m0[0]*n+m0[1]*f
            g=lambda u: np.linalg.norm(s-c.axle(u))-c.WHEEL_R-20
            u=[w for w in np.linspace(0,.65,66) if g(w)>10]
            K,A=p["K"][i],p["A"][i]; q=K+np.linspace(.15,1,60)[:,None]*(s-K); caps=c.caps(p,i)
            print("  hanches %3.0f : roue permise %2.0f %% (barre), jeu roue a 28%% %4.0f, a 65%% %4.0f ; hauteur sur le pont %4.0f ; barre-metatarse/lames %4.0f"%(p["hip"][i],100*max(u) if u else -1,g(.28),g(.65),s[1]+276,min(np.linalg.norm(s-A),np.linalg.norm(c.blade(p,i)-s,axis=1).min())-44))
