import sys,math; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
if __name__=="__main__":
    import numpy as np, st31_maquette as M, st31_core as c, st31_pied_contraint as pq
    st=M.Study(); p=st.p
    print("hanches | genou->bassin mm, angle | cheville->bassin, angle/tibia | bras(femur): position bassin repere femur | distance bassin-axe lacet")
    for i in (0,10,20,30,40,50,60):
        m,w,_=st.rider(i); h=np.array([m["hip"][0],m["hip"][2]]); K,A=p["K"][i],p["A"][i]; v,a=h-K,h-A; t=p["tib"][i]; f=p["fem"][i]
        P=np.array([K[0],0,K[1]]); leg=[]
        for y in (0,-105,105,-150,150):
            B0,B1=np.array([K[0],y,K[1]]),np.array([h[0]+0,y,h[1]-130]); s=[]
            for z in "lr":
                for q0,q1,r in((m["hip"+z],m["kn"+z],75),(m["kn"+z],m["ank"+z],52)):
                    u=np.linspace(0,1,60)[:,None]; X=B0*(1-u)+B1*u; X=X[u[:,0]<.85] ; Y=q0*(1-u)+q1*u; s.append(np.linalg.norm(X[:,None]-Y[None],axis=2).min()-r-15)
            leg.append(round(min(s)))
        print("%4.0f | %4.0f %4.0f deg | %4.0f %4.0f deg | (%4.0f,%4.0f) | %4.0f | jeu poutre genou-assise a y 0/-105/105/-150/150 :"%(p["hip"][i],np.hypot(*v),math.degrees(math.atan2(v[1],-v[0])),np.hypot(*a),math.degrees(math.atan2(*a[::-1])-math.atan2(*t[::-1]))%360,v[0]*f[1]-v[1]*f[0],v@f,-h[0]),leg)
    for y in (2.5,5,10): print("lacet",y,"rappel",[round(float(pq.torque(p["S"][i],y))) for i in(10,60)],"N.m ; force au bassin",[round(float(pq.torque(p["S"][i],y))/abs(st.rider(i)[0]["hip"][0])*1e3) for i in(10,60)])
