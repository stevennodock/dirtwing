# DirtWing — étude st66 : raideur de la patte avec les cames ovales (st64) ET le puits à galets (st62), selle basse et roue comprimée (calcul seul).
# Usage, depuis studies/ : py -3.13 st66_raideur_puits.py . <avant|apres> <mm de brin, séparés par des virgules>      (avant = gorges rondes, après = cames ovales)
# Résultat du 2026-12-27 : mât tenu dans le puits, genou et cheville gardent au moins 200 N.m/rad partout (hanches 450 à 840 mm, brin 0 à +60 mm).
import sys, math; sys.path[:0]=[sys.argv[1]+"/..",sys.argv[1]]
import numpy as np, st31_core as c, st36_double_gorge as g, st64_gorge_durcie as z, st62_puits_galets as w62
from scipy.optimize import minimize
# mât tenu à l'angle th : raideur interne genou/cheville qui reste, et moment (N.m) que le pilote doit fournir, puits compris
def at(leg,i,pay,th,W,q0):
    r=math.radians(th); leg.pay=pay+W(th)
    f=lambda v:leg.energy(np.array([v[0],v[1],r]),i); ln=lambda v:leg.strand(np.array([v[0],v[1],r]),i,leg.p["hook"][i])
    l0=ref[i]; m=minimize(lambda v:f(v)/100,q0,method="SLSQP",constraints={"type":"eq","fun":lambda v:(ln(v)-l0)/100},options={"maxiter":300,"ftol":1e-11}); v=m.x; h=1e-3
    d=lambda F:np.array([(F(v+e)-F(v-e))/2/h for e in np.eye(2)*h]); df,dl=d(f),d(ln); lam=-float(df@dl/(dl@dl))
    L=lambda u:f(u)+lam*ln(u); t=np.array([-dl[1],dl[0]]); t/=np.linalg.norm(t); k=(L(v+4*h*t)-2*L(v)+L(v-4*h*t))/(4*h)**2
    def full(r_): leg.pay=pay+W(math.degrees(r_)); q=np.array([v[0],v[1],r_]); return leg.energy(q,i)+lam*leg.strand(q,i,leg.p["hook"][i])
    M=(full(r+h)-full(r-h))/2/h; x=leg.x(np.array([v[0],v[1],r]),i); leg.pay=0.
    return k,M,x,m.success,v
if __name__=="__main__":
    import st24_lames_base as s4
    want=z.Law(); cs,r=z.fitted(want,s4.Pack(2)); law=z.RealLaw(r,want.x0); pk,old,p=z.posture(law)
    a,_,lev,_,_=w62.law(); y=np.concatenate(([0],np.cumsum((lev[1:]+lev[:-1])/2*np.diff(np.radians(a))))); y-=np.interp(0,a,y); W=lambda t:float(np.interp(t,a,y))
    l=(z.BASE(old,pk) if sys.argv[2]=="avant" else z.Leg(p,pk)); 
    for pay in [float(v) for v in sys.argv[3].split(",")]:
        for i in (10,30,40,50,54):
            ref={i:l.strand(l.q[i],i,l.p["hook"][i])}; out=[]; q=l.q[i][:2]
            for th in (-10,-5,0,5,10,15):
                k,M,x,ok,v=at(l,i,pay,th,W,l.q[i][:2]); out.append("%d:%.0f/%.0f%s"%(th,k,M,"" if ok else "?"))
            print(sys.argv[2],"brin +%d hanches %d lames ~%d | angle:raideur/moment "%(pay,l.p["hip"][i],x)," ".join(out),flush=True)
