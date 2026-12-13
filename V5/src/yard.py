"""Longitudinal keel, sponsons, double skin, utility spine, dock and engine bells.
Loaded into orbit.py. +X aft, -Y port, +Z dorsal. Dimensions in metres.
"""
def bolts(g,x,y,z,w,h,n=5):
    for s in (-1,1):
        for j in range(n):
            u=x+w*(j/(n-1)-.5);v=z+s*h*.5
            g.pipe((u,y+.3,v),(u,y-.32,v),1.08,dark,6)
            g.pipe((u,y-.32,v),(u,y-.81,v),.61,tin,6)

def rail(g,x,y,z,l,n):
    g.box(x,y,z,l,5,.9,steel)
    for k in (.9,1.7):g.pipe((x-l/2,y-2,z+k),(x+l/2,y-2,z+k),.11,rust,5)
    for j in range(n+1):
        u=x-l/2+l*j/n
        g.pipe((u,y-2,z),(u,y-2,z+1.7),.14,steel,5)
        if j%3==0:g.pipe((u,y+4,z-5),(u,y-2,z),.47,dark,5)

def windows(g,x,y,z,count,pitch,h):
    # Back wall, bulkheads, ceiling lamps and consoles sit BEHIND the glass.
    width=count*pitch
    g.box(x,y+10,z,width+4,3,h+2,void,2)
    for s in (-1,1):
        g.box(x,y+3,z+s*(h*.5+1.5),width+12,19,3,steel,1)
        g.box(x,y-5,z+s*(h*.5+2.6),width+14,5,1.5,pearl,.5)
    for j in range(count):
        u=x+(j-(count-1)*.5)*pitch
        g.box(u,y-1,z,pitch-1,1.04,h,glass,1.4)
        g.box(u-pitch*.5,y+1,z,2 if j%4 else 4,14,h+2,dark)
        if j%4==3:g.box(u-pitch*.5,y-6,z,1.1,1.3,h+2,tin)
        if rng.random()>.17:
            m=pick([warm,warm,cold])
            g.box(u,y+7,z+h*.19,pitch*.8,1.3,h*.42,m,.57)
            g.box(u+pitch*.19,y+5,z,1.1,2,h,void)
            g.box(u,y+3,z-h*.27,pitch*.73,3,h*.28,steel)
            g.box(u-2,y+.8,z-h*.22,2.8,.5,1.3,m)
    g.box(x+width/2,y+1,z,4,14,h+2,dark)

def ribs(g,a,b,y,z,h,d,n):
    # Deep triangular lattice: two chords on the outside and one offset on the inner skin.
    for yy,zz in [(y,z-h/2),(y,z+h/2),(y+d,z)]:
        g.pipe((a,yy,zz),(b,yy,zz),5,steel,8)
    for j in range(n):
        x=a+(b-a)*j/n;l=(b-a)/n
        u=(x,y,z-h/2);v=(x+l*.5,y,z+h/2);w=(x+l,y,z-h/2)
        center=(x+l*.5,y+d,z)
        for p,q in [(u,v),(v,w),(u,center),(w,center),(v,center)]:
            g.pipe(p,q,3.3,ash if p==u else steel,5)
        for p in (u,v):
            g.box(*p,16,14,14,tin,4)
            g.box(p[0],p[1]-8,p[2],7,3,7,void,2)

def hatch(g,x,y,z):
    for r,dep,m in [(28,3,void),(24,5,steel),(21,6,tin),(19,8,void),(16,9,ash)]:
        g.pipe((x,y,z),(x,y-dep,z),r,m,16)
    g.box(x,y-9.4,z,.92,.9,31,dark)
    for j in range(12):
        a=tau*j/12
        g.box(x+24*cos(a),y-5,z+24*sin(a),5,6,5,clay if j%3==0 else steel,1)
    for i in (-1,1):g.box(x+7*i,y-10,z+4,5,1,6,glass,1)
    rail(g,x,y-12,z-27,77,13)

def shutter(g,x,y,z,w,h,n):
    g.box(x,y+6,z,w+8,9,h+8,dark,9)
    g.box(x,y,z,w,6,h,void,6)
    for j in range(n):
        u=x+(j+.5-n*.5)*w/n
        g.span([(u-2,y-3,z-h*.45),(u+2,y-3,z-h*.45),(u+7,y-19,z-h*.45),(u+3,y-19,z-h*.45)][::-1],
               [(u-2,y-3,z+h*.45),(u+2,y-3,z+h*.45),(u+7,y-19,z+h*.45),(u+3,y-19,z+h*.45)][::-1],steel)
    for s in [-1,1]:g.box(x,y-16,z+s*h*.48,w,15,4,ash)

def keel():
    g=Yard();a=g.hull;b=g.box
    a(-1290,995,0,24,460,342,dark,80)
    a(-1530,-1270,0,46,295,193,steel,50,1.48,dz=-16)
    a(-1568,-1510,0,46,285,182,pearl,46)
    a(-1569,-1567,0,47,238,139,dark,27)
    for j in range(8):b(-1572,0,j*14-2,8,177,6,steel)
    a(-1084,739,0,192,272,158,steel,41)
    a(-760,970,44,-168,252,87,ash,24)
    a(585,1187,0,-8,595,467,dark,83)
    a(1066,1308,0,-8,570,435,ash,95,.82)
    for s in (-1,1):
        a(-1524,-1146,s*135,37,140,169,white,32,1.36,s*88,9)
        a(-1170,-533,s*207,22,205,311,steel,55)
        a(-1440,-845,s*155,-66,143,82,pearl,21,1.58,s*59,-37)
        a(-562,735,s*191,104,148,164,void,40)
        a(430,1278,s*251,-4,226,320,steel,65,1.07,s*49)
        a(459,1094,s*291,-121,214,147,pearl,34,1.16,s*25)
        a(891,1294,s*278,161,128,95,ash,27,1.1)
        for j in range(9):
            x=-1495+j*40
            a(x,x+37,s*(166+j*9),82,114,95,pick([pearl,ash,white,pearl]) if j!=3 else clay,20,1.015,7*s)
        for j in range(18):
            x=-1140+99*j
            a(x,x+93,s*114,167,199,116,pick([white,pearl,ash,pearl]),31)
            b(x+41,s*138,224,72,91,9,steel,8,'z')
            for k in range(6):b(x+17+k*9,s*133,230,5,77,6,ash if k%3 else dark)
            for k in range(5):
                b(x+R(14,76),s*R(21,88),251,R(8,32),R(9,34),R(13,68),pick([dark,ash,steel]),4,'z')
        for j in range(10):
            x=504+j*73
            a(x,x+68,s*(290+j*4),-15,200,256,clay if j in (1,8) else pick([pearl,ash,white]),42)
            b(x+31,s*(394+j*4),-25,58,11,104,steel,11)
            for k in range(3):b(x+28,s*(402+j*4),-55+k*31,47,9,21,ash,6)
    for j in range(23):
        x=-1166+j*98
        b(x,0,275,94,191,28,pick([ash,white,pearl]),13,'z')
        b(x,4,291,82,157,5,steel,12,'z')
        for k in range(4):
            b(x+(-1)**k*20,(k//2-.5)*72,296,37,67,R(5,17),pick([pearl,ash,white]),5,'z')
        if j%6==1:b(x,0,306,9,147,4,clay)
    for j in range(38):
        x=-1187+j*61
        a(x,x+57,12,-163,270,96,pick([pearl,steel,ash,white]),24)
        b(x+26,42,-217,44,155,13,dark,8,'z')
        for k in range(7):b(x+26,k*19-14,-226,36,9,15,steel)
    g.bake('K01  /  双龙骨 · 首段楔形装甲',bevel=.84)

def forward():
    g=Yard();b=g.box
    # Sloped load-bearing shoulders around a recessed observation gallery.
    g.cut([(-1273,2),(-1195,-72),(-624,-72),(-480,6),(-414,137),(-550,209),(-1095,209),(-1252,147)],-266,98,dark)
    g.cut([(-1263,23),(-1129,-1),(-1100,19),(-1100,185),(-1144,187),(-1255,126)],-318,43,pearl)
    for j in range(7):
        b(-1236+18*j,-342,73,13,8,73+j*7,ash if j!=3 else clay,4)
    g.cut([(-1132,24),(-1083,-6),(-600,-6),(-544,66),(-582,201),(-1069,201),(-1132,144)],-322,46,steel)
    b(-837,-351,100,477,39,199,pearl,23)
    b(-837,-370,100,445,4,178,white,15)
    label('registry.png',-837,-372.22,102,364,136.5)
    bolts(g,-837,-372,100,376,157,17)
    for s in [-1,1]:
        x=-837+s*204
        for j in range(6):
            b(x,-373,45+j*21,7,2,14,ash,2)
            b(x,-374.3,45+j*21,3,1,8,dark)
        b(-837+s*244,-350,99,19,24,153,clay,3)
        b(-837+s*264,-346,98,9,19,148,rust,3)
    for j in range(14):
        x=-1124+43*j
        b(x,-277,204,40,96,16,pick([white,pearl,ash]),6,'z')
        b(x,-315,211,22,41,9,steel,2)
        if j%3==0:b(x,-337,211,13,4,3,cold)
    b(-842,-306,-28,577,39,49,void,11)
    windows(g,-840,-338,-27,36,14,17)
    rail(g,-840,-350,-47,535,89)
    for s in [-1,1]:
        for j in range(4):
            x=-840+s*(283+j*39)
            b(x,-297,-74,35,56,86,white if j==2 else ash,7)
            b(x,-327,-74,25,7,38,dark,4)
    for j in range(11):
        x=-1065+j*46
        g.hull(x-21,x+21,-278,-98,136,86,clay if j in (2,3) else pick([pearl,white,ash]),18)
        b(x,-347,-95,39,5,38,steel,6)
        if j in (1,5,6,10):
            b(x,-352,-95,35,7,34,pearl,4)
            for k in range(6):b(x-13+5*k,-357,-96,2,4,24,dark,1)
        else:
            for k in range(6):b(x,-352,-110+k*6,34,9,2,ash,.66)
    g.cut([(-587,10),(-432,-24),(-276,16),(-332,165),(-539,192)],-287,62,pearl)
    b(-464,-321,91,146,13,117,white,17)
    label('hatch.png',-462,-327.7,126,114,28.5)
    hatch(g,-462,-327,65)
    for j in range(5):
        x=-360+17*j
        g.run([(x,-293,193),(x,-337,163),(x+40,-337,34),(x+78,-322,10)],5.3,tin if j!=3 else brass)
    for j in range(6):
        z=-145-j*8
        g.run([(-1243,-201,z+62),(-1145,-282,z),(-788,-305,z),(-729,-302,z+25),(-481,-292,z+25)],3.13,pick([steel,brass,tin]))
    g.bake('K01  /  舷号装甲 · 气闸 · 观测廊',bevel=.34)

def dock():
    g=Yard();b=g.box
    # Open port quay. The outer edge projects well clear of the keel.
    b(-29,-203,-45,926,53,190,void,27)
    b(-46,-304,-159,889,239,32,steel,21,'z')
    b(-49,-306,-175,796,222,11,ash,11,'z')
    b(-40,-299,62,944,190,62,dark,19)
    for j in range(23):
        x=-456+37*j
        b(x,-247,-56,33,24,116,pick([steel,dark]),6)
        b(x,-260,-49,22,5,84,void,3)
        for s in (-1,1):
            b(x+s*12,-263,-43,2,6,54,gold if j%5==1 else steel)
            b(x+s*16,-313,-141,2,171,3,brass)
        b(x,-321,18,27,127,15,steel,4)
        b(x,-359,9,18,35,4,arc if j%4==0 else warm,1)
        b(x,-422,-157,33,15,22,pearl if j%7 else clay,3)
        b(x,-431,-153,19,3,4,warm)
        b(x,-309,-190,24,146,24,pick([steel,ash]),7,'z')
        b(x,-354,-203,17,27,6,arc if j%6==1 else brass)
        for k in range(3):
            b(x+R(-12,12),-R(269,326),-132,R(6,18),17,R(8,27),pick([ash,clay,steel]),2)
    for j in range(8):
        x=-447+j*115
        if j not in (2,3,5):
            g.pipe((x,-388,7),(x+22,-306,-143),7,tin,8)
            g.pipe((x,-388,7),(x+12,-343,-75),11,dark,10)
            for k in range(6):b(x,-391,-k*7,20,22,4,steel)
        b(x,-414,-138,6,9,3,arc)
    for i,z in enumerate([39,51,66]):
        g.run([(-512,-353,z+9),(-419,-404,z),(312,-404,z),(473,-301,z+51)],4.8,[steel,tin,brass][i])
    for j in range(14):
        b(-427+j*61,-402,56,8,25,56,dark,3)
        b(-427+j*61,-416,53,6,4,33,ash)
    b(-49,-290,133,692,35,107,dark,6)
    ribs(g,-284,391,-354,135,109,59,10)
    for j in range(8):
        x=-245+j*83
        b(x,-276,206,79,132,47,pick([pearl,ash,white]),9,'x')
        b(x,-339,206,68,19,33,steel,6)
        for k in range(8):b(x+k*7-25,-350,206,4,7,27,ash)
    for j in (0,1,2):
        x=-374+j*43
        b(x,-375,59,37,44,69,white if j==0 else clay,8)
    b(-53,-412,62,171,18,56,white,9)
    label('port.png',-53,-421.3,62,141,35.25)
    for s in [-1,1]:
        x=-49+414*s
        for j in range(4):
            u=x+j*18
            g.run([(u,-278,-214),(u,-370,-193),(u+43,-397,-156),(u+43,-397,-88)],5,pick([ash,steel,tin]))
    for x in [-380,-92,209]:
        lamp((x,-422,-30),51,4160000)
        lamp((x,-395,-224),43,1850000,export=False)
    g.bake('K01  /  03 号开放船坞 · 桁架与钠灯',bevel=.36)

def crown():
    g=Yard();b=g.box
    g.cut([(-83,220),(495,212),(589,287),(370,423),(119,423)],-35,209,steel,36)
    g.cut([(-95,242),(264,257),(212,401),(123,401)],-142,41,pearl,32)
    g.cut([(269,262),(493,258),(542,291),(369,406),(236,406)],-148,33,ash)
    g.cut([(171,412),(509,412),(608,462),(63,462)],-77,242,dark)
    g.cut([(85,457),(564,457),(518,504),(140,504)],-73,252,white)
    windows(g,307,-203,441,23,14,16)
    shutter(g,382,-165,314,130,67,12)
    for k in range(9):
        x=191+16*k
        g.pipe((x,-34,502),(x,-34,533+k%3*17),2.6,steel,7)
    for i in range(3):
        x=400+i*37;y=-41+i*49
        g.pipe((x,y,498),(x-28,y,583),11,pearl,8,5)
        g.pipe((x-28,y,573),(x-42,y,610+i*19),1.31,tin,8)
        b(x-27,y,582,19,16,11,clay,2)
        b(x-42,y,611+i*19,4,5,3,cold)
    for j in range(6):
        x=-20+j*29
        g.pipe((x,-170,234),(x+180,-170,406),6,steel,6)
    b(70,205,261,489,115,107,pearl,23,'x')
    for j in range(12):
        x=-168+j*43
        g.pipe((x,214,303),(x+36,348,377),9,steel,6)
        b(x+37,339,370,33,153,13,ash,6,'z')
    label('number.png',-830,0,318,254,127,True)
    b(-830,0,310,284,152,15,white,22,'z')
    g.bake('K01  /  斜撑观测塔 · 通信桅',bevel=.54)

def engine():
    g=Yard();b=g.box
    for j in range(3):
        x=603+j*227
        shutter(g,x,-448,32,182,153,18)
        b(x,-393,146,201,122,62,white if j!=2 else pearl,10)
        b(x,-458,142,179,10,33,clay if j!=1 else white,4)
        if j==1:label('drive.png',x,-463.3,142,119,29.75)
        for i in range(4):
            u=x-73+i*48
            g.run([(u,-284,272),(u,-368,245),(u+53,-411,172)],6,pick([brass,tin,steel]))
    ribs(g,525,1204,-378,-213,72,58,9)
    for j in range(9):
        y=-317+24*j
        g.run([(509,y,-123),(608,y,-246),(1019,y,-281),(1135,y,-261),(1214,y,-194)],6,pick([brass,ash,tin]))
    for i in range(21):
        x=496+35*i
        b(x,-113,-245,23,225,33,steel,6,'z')
        b(x,-136,-265,18,136,12,ash)
    for j,(y,z,r) in enumerate([(-306,-62,119),(0,-89,156),(306,-62,119),(-159,147,104),(159,147,104)]):
        end=1506 if j==1 else (1466 if j<3 else 1411)
        g.pipe((1093,y,z),(end-33,y,z),r*1.10,dark,32,r)
        for k in range(7):
            x=end-227+32*k
            g.ring(x,y,z,r*(1.19-k*.019),16,17,pearl if k in (0,2,3) else steel,24)
        for k in range(24):
            a=tau*k/24;dy,dz=cos(a)*r,sin(a)*r
            g.pipe((end-220,y+dy*1.16,z+dz*1.16),(end-67,y+dy*1.05,z+dz*1.05),6.3,clay if k%6==0 else tin,6)
            g.pipe((end-62,y+dy,z+dz),(end+8,y+dy*1.09,z+dz*1.09),.119*r,ash if k%4 else steel,5)
        for depth,radius,m in [(32,.95,dark),(30,.83,brass),(27,.72,gold),(24,.44,arc),(21,.29,core)]:
            g.pipe((end-depth-2,y,z),(end-depth,y,z),radius*r,m,48)
        for q,m in [(.88,brass),(.78,gold),(.64,dark),(.54,brass),(.42,gold),(.29,arc)]:
            g.ring(end-16,y,z,q*r,4,6,m)
        for i in range(18):
            a=tau*i/18
            g.pipe((end-8,y+.48*r*cos(a),z+.48*r*sin(a)),(end-8,y+.89*r*cos(a),z+.89*r*sin(a)),3.25,steel,5)
        g.ring(end-7,y,z,r*.97,10,8,steel)
        g.ring(end+1,y,z,r*.94,3,4,gold)
        lamp((end+55,y,z),66,2310000,(1,.177,.025),export=j<3)
    g.bake('K01  /  五联推进机组 · 热交换列阵',bevel=.46)

def trim():
    g=Yard();b=g.box
    for j in range(380):
        x=R(-1300,1250);y=R(-193,193);z=R(197,253)
        w=R(12,52);l=R(19,104)
        b(x,y,z,l,w,R(11,39),pick([steel,steel,ash,pearl]),4,'z')
        b(x,y,z+19,l*.72,w*.68,9,pick([void,tin,steel]),2,'z')
    for j in range(94):
        x=R(-1440,-650);y=R(-274,-124);z=R(-103,-63)
        b(x,y,z,34,43,36,pick([dark,ash,steel]),6,'x')
    for j in range(18):
        x=-1304+139*j
        y=223
        g.hull(x,x+129,y,13,158,223,pick([white,pearl,ash]),26)
        for k in range(10):
            b(x+9+12*k,y+80,36,8,15,101,steel,2)
            b(x+9+12*k,y+90,67,6,5,3,warm)
    for j in range(88):
        x=-1413+28*j
        z=138+43*math.sin(.004*x)
        b(x,246,z,24,31,36,pick([steel,white,clay,ash]),4)
    for j in range(19):
        x=-1209+j*81
        y=-174 if j<9 else -113
        z=-207
        for i in range(5):
            b(x+i*15,y,z,13,34,31,pick([dark,ash,steel]),3)
            b(x+i*15,y-15,z-13,11,14,9,tin if i else warm)
    g.bake('K01  /  辅助设备 · 维护廊桥',bevel=.66)

def escort(kind):
    g=Yard();a=g.hull;b=g.box
    a(-240,187,0,2,66,60,steel,15)
    a(-298,-146,0,0,46,39,pearl,9,1.72,dz=6)
    a(-299,-297,0,1,40,24,dark,6)
    for s in (-1,1):
        a(-265,-113,s*20,-6,33,29,white,7,1.41,31*s)
        a(38,213,s*34,-7,56,59,dark,13,1.12,13*s)
        for j in range(4):
            a(62+j*34,92+j*34,s*49,2,43,62,clay if j==2 else pearl,9)
        g.pipe((194,48*s,-3),(243,48*s,-3),33,steel,12,28)
        g.pipe((243,48*s,-3),(246,48*s,-3),21,gold,12)
        g.pipe((246,48*s,-3),(247,48*s,-3),14,arc,12)
        for j in range(14):
            b(-251+j*10,s*(26+j*.94),15,6,4,3,warm if j%4 else dark)
        if kind==1:
            for j in range(3):g.pipe((-133,53*s,24-j*25),(55,53*s,24-j*25),11,white if j!=1 else ash,10)
        if kind==2:a(-160,110,s*68,-12,47,43,ash,8,.52,-13*s,6)
    for j in range(10):
        x=-144+29*j
        a(x,x+26,0,22,77,45,clay if j==2 else pick([white,ash,pearl]),8)
        b(x+12,0,46,17,52,8,steel)
    if kind!=1:
        g.cut([(13,32),(128,32),(88,76),(63,76)],-10,41,pearl)
        b(72,-12,73,67,58,8,dark)
        b(71,-12,81,61,62,8,white)
    return g

def fleet():
    positions=[(-1630,1260,337,.81),(-3150,444,195,.72),(123,2187,386,.58),
               (1190,900,679,.71),(1730,1300,-1920,.57),(428,2640,-2656,.49),
               (1673,-1500,1050,.37),(-4930,3400,350,.88)]
    for i,(x,y,z,size) in enumerate(positions):
        g=escort(i%3)
        if i%3==1:
            for s in (-1,1):
                g.pipe((-169,85*s,10),(140,85*s,10),34,pearl,12)
                for k in range(4):g.pipe((-159+k*80,85*s,10),(-149+k*80,85*s,10),36,dark,12)
        if i%3==0:
            for s in [-1,1]:
                for j in range(4):g.box(32*j,107*s,28,24,155,8,ash if j%2 else steel,4,'z')
        o=g.bake('伴航  /  %02d'%(i+1),flotilla);o.location=x,y,z
        o.rotation_euler=R(-.35,.35),R(-.27,.27),R(-.48,.49)+(.67 if i==2 else 0)
        o.scale=(size,)*3;g.register(db['groups'].pop()[0],o)
    for i,(x,y,z) in enumerate([(-218,-493,-189),(31,-573,-74),(149,-622,-237)]):
        g=Yard();g.hull(-18,14,0,0,12,9,pearl,2,1.25)
        g.hull(-15,-4,0,4,11,7,glass,1.6)
        for s in (-1,1):
            g.hull(-10,16,s*7,-1,5,6,ash,1)
            g.pipe((16,s*7,-1),(17,s*7,-1),1.7,arc,8)
            g.box(6,s*9,0,5,2,6,clay)
        o=g.bake('引航艇  /  %02d'%(i+1),flotilla);o.location=x,y,z
        o.rotation_euler=(.12,.13,-.38+i*.41)
        g.register(db['groups'].pop()[0],o)

def fittings():
    g=Yard();b=g.box
    for xx in (-1001,-937,-863,-818,-749,-662):
        for z0,z1 in [(19,64),(65,133),(134,181)]:
            b(xx,-372.36,(z0+z1)/2,.33,.17,z1-z0,steel)
            b(xx+.68,-372.44,(z0+z1)/2,.49,.13,z1-z0,tin)
    for z in [63,135]:
        b(-837,-372.37,z,414,.18,.36,steel)
        b(-837,-372.38,z+.7,414,.17,.43,tin)
    for j in range(4):
        for s in (-1,1):
            x=-837+s*(116+j*19)
            b(x,-373,23,14,1,4,steel)
            for k in range(3):b(x-5+k*5,-374,23,2,1,2,void)
    for s in (-1,1):
        z=100+s*80
        for j in range(11):
            x=-1027+j*38
            b(x,-372.6,z,34,1.3,6,pearl,1)
            b(x,-373.5,z,26,.7,1,steel)
        for j in range(8):
            x=-1037+j*58
            b(x,-350,100+94*s,26,33,9,steel,3)
            b(x,-368,100+94*s,14,6,7,tin,1)
        for j in range(4):
            x=-837+s*(222+j*16)
            b(x,-359,100,3,3,138,dark)
            b(x,-362,100,1.5,3,138,tin)
    for x in [-1075,-597]:
        for j in range(13):
            b(x,-364,40+10*j,15,4,7,steel if j%4 else dark,2)
            b(x,-367,40+10*j,7,2,4,tin,1)
    for j in range(18):
        x=-1080+j*28
        b(x,-344,-7,26,15,10,ash,2)
        b(x,-352,-6,19,4,3,dark)
        if j%5==0:b(x,-355,-8,9,3,2,warm)
    for j in range(11):
        x=-1065+j*46
        bolts(g,x,-346.6,-95,33,52,4)
        b(x,-342,-131,34,7,9,dark,1)
        for k in range(4):
            b(x+7*k-10,-348,-123,4,6,8,steel,1)
        b(x,-350,-63,24,13,6,pick([ash,white,steel]),1)
        b(x,-357,-63,14,3,1.9,void)
        for s in [-1,1]:
            b(x+s*20,-350,-96,1.3,13,43,steel)
    for j in range(14):
        x=-1130+42*j
        g.run([(x,-284,-141),(x,-318,-154),(x,-318,-188),(x,-288,-210)],2,dark)
        b(x,-321,-172,3,6,25,ash)
    for j in range(8):
        x=-377+107*j
        b(x,-416,-168,97,24,13,dark,2)
        b(x,-430,-168,83,7,9,steel,2)
        bolts(g,x,-434,-168,76,5,6)
        for k in range(6):
            u=x+14*k-35
            b(u,-418,-190,9,18,27,ash,3)
            b(u,-428,-189,6,7,17,void)
        for s in [-1,1]:
            g.run([(x+24*s,-337,-198),(x+24*s,-394,-198),(x+36*s,-414,-173)],3,brass)
        for i in range(6):
            u=x-33+i*13
            b(u,-345,3,11,41,19,steel,2)
            b(u,-368,0,6,9,7,gold if i==0 else tin)
        b(x,-408,-134,88,7,6,tin)
        for k in range(9):b(x+9*k-36,-413,-134,4,6,6,clay if k%2==0 else white)
    for i in range(6):
        z=-18-i*15
        g.run([(-379,-275,z),(52,-275,z),(112,-258,z+5),(326,-258,z+5)],2.5,brass if i%3 else tin)
    rail(g,-52,-416,-147,779,127)
    for j in range(7):
        x=590+j*89
        g.hull(x-43,x+43,-334,-157,199,83,pearl if j!=3 else clay,18)
        b(x,-436,-155,77,13,32,steel,6)
        for k in range(6):b(x+11*k-28,-445,-155,7,10,22,ash,2)
        b(x,-339,-202,64,106,8,steel,7,'z')
        b(x,-326,-208,48,51,8,tin,7,'z')
        for s in (-1,1):
            g.run([(x+s*38,-217,-239),(x+s*38,-313,-239),(x+s*38,-379,-202)],4,dark)
        b(x,-382,-215,46,9,6,arc if j%4==1 else steel)
    for j in range(8):
        x=276+j*28
        b(x,-177,287,21,19,25,steel,3)
        b(x,-189,287,15,9,17,pearl,3)
        b(x,-195,287,4,5,8,dark)
    g.bake('K01  /  检修紧固件 · 母线与线槽',bevel=.14)

keel();forward();dock();crown();engine();trim();fleet();fittings()
