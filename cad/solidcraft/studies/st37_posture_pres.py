# posture au pres : tout le pied (mat + pilote) tourne en lacet puis gite ; pieds sur la planche. Pied avant devant le mat.
import sys,math; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
if __name__=="__main__":
    import numpy as np, st31_maquette as M, st31_mannequin as H, st31_core as c, st26_core as s
    st=M.Study(); Lmax=s.Z["thigh"]+s.Z["shank"]; print("jambe",round(Lmax),"cheville au-dessus du pont",round(s.Z["ankle"]))
    print("A. mat droit, pied avant devant : ecart aux plages / jeu au siege, hanches 930 842 665 577 400")
    for x in (180,250,320):
        for y in (0,60):
            for toe in (-15,-45,-75):
                H.STANCE["l"]=(float(x),float(y),float(toe)); r=[]
                for i in (0,10,30,40,60): st.rider(i); r.append(st.fit["jambe-g"])
                print("  pied (%d,%d) %d deg :"%(x,y,toe)," ".join("%2.0f"%a for a,_ in r),"|"," ".join("%4.0f"%b for _,b in r),flush=True)
    print("B. mat gite (gauche +) apres lacet : jambes, % de la longueur ; tete / pont mm ; bassin y")
    for i in (10,40,60):
        m,_,_=st.rider(i)
        for ps in (10,-10,30,-30):
            for ph in (20,40,55,-20,-40,-55):
                a,b=math.radians(ps),math.radians(ph)
                def T(v):
                    v=np.array(v,float)-[0,0,-90]; v=np.array([v[0],v[1]*math.cos(b)-v[2]*math.sin(b)*1.0,v[1]*math.sin(b)+v[2]*math.cos(b)])
                    v=np.array([v[0],v[1],v[2]]); return np.array([v[0]*math.cos(a)-v[1]*math.sin(a),v[0]*math.sin(a)+v[1]*math.cos(a),v[2]-90])
                hl,hr,hd,hp=T(m["hipl"]),T(m["hipr"]),T(m["head"]),T(m["hip"]); z=s.DECK+s.Z["ankle"]
                f=[np.linalg.norm(hl-np.array([x,y,z]))/Lmax*100 for x,y in((110,175),(250,0))]; r=[np.linalg.norm(hr-np.array([x,y,z]))/Lmax*100 for x,y in((-700,-245),(-700,150))]
                print("  hanches %3.0f lacet %3d gite %3d : avant (110,175) %3.0f, devant mat %3.0f | arriere droite %3.0f, gauche %3.0f | tete %4.0f bassin y %4.0f z %4.0f"%(st.p["hip"][i],ps,ph,*f,*r,hd[2]-s.DECK,hp[1],hp[2]-s.DECK))
