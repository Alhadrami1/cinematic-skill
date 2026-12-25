"""The edit: 180 s, eight scenes, 24 shots, 15 text cards. All times in seconds."""
GRADE={
 'glass':dict(exp=.8,gam=1.35,sat=.7),'city':dict(exp=.55,gam=1.7,sat=.45,cy=.45),'peaks':dict(exp=1.05,gam=1.0,sat=.6,cy=.6),
 'mirror':dict(exp=.95,gam=1.0,sat=.6),'door':dict(exp=.9,gam=1.05,sat=.75),'arches':dict(exp=.66,gam=1.5,sat=.4,cy=.42),
 'stars':dict(exp=1.0,gam=1.0,sat=.72,teal=.95),'dunes':dict(exp=.62,gam=1.35,sat=.8),'summit':dict(exp=.95,gam=1.0,sat=.75),
 'tree':dict(exp=.62,gam=1.45,sat=.6,teal=.95,cy=.45),'rainveil':dict(exp=.85,gam=1.1,sat=.55),'dome':dict(exp=1.05,gam=1.0,sat=.8),
 'sea':dict(exp=.62,gam=1.25,sat=.55,cx=.68,cy=.62,fit=.74),'hall':dict(exp=.95,gam=1.05,sat=.7),
 'woods':dict(exp=1.0,gam=1.0,sat=.8),'clouds':dict(exp=.85,gam=1.15,sat=.75),
 'dusk':dict(exp=.85,gam=1.15,sat=.72),'arcade':dict(exp=.68,gam=1.4,sat=.65),'rosette':dict(exp=.55,gam=1.6,sat=.65),
 'fez':dict(exp=.95,gam=1.1,sat=.78,cy=.62),'istanbul':dict(exp=.95,gam=1.05,sat=.8),
 'deep2':dict(exp=.70,gam=1.35,sat=.75,cy=.36),'dawnhills':dict(exp=1.0,gam=1.0,sat=.52,cy=.48),'dawnmosque':dict(exp=.95,gam=1.05,sat=.62,cy=.6,teal=.35)}
X=1.4  # dissolve inside a scene; scene changes dip through black instead
def S(src,t0,t1,cam,**k): return dict(src=src,t0=t0,t1=t1,cam=cam,**k)
def C(layer,t0,t1,i=1.8,p=.62): return {'layer':layer,'t0':t0,'t1':t1,'in':i,'plate':p}
TL=dict(shots=[
 # 1  the question
 S('glass',0,6.6,[(.50,.47,1.06),(.50,.52,1.20)],xout=X,exp=(.8,1),bloom=.3,par=(.004,.01)),
 S('city',6.6,13.6,[(.46,.53,1.04),(.54,.50,1.16)],xin=X,xout=X,rain=.55,haze=.35),
 S('peaks',13.6,20,[(.50,.52,1.18),(.50,.48,1.04)],xin=X,haze=.35,rays=(.44,.72,.10),dust=.25),
 # 2  not a sign of anger
 S('mirror',20,26.4,[(.46,.50,1.05),(.54,.50,1.14)],xout=X,rain=.5,haze=.3),
 S('door',26.4,31.6,[(.47,.50,1.16),(.53,.48,1.04)],xin=X,xout=X,dust=.5,par=(.018,0)),
 S('arches',31.6,40,[(.40,.52,1.34),(.41,.48,1.46)],xin=X,dust=.6,dolly=.05),
 # 3  the prophets, raising of ranks (landscape only)
 S('stars',40,47.2,[(.50,.55,1.12),(.50,.47,1.06)],xout=X,haze=.2,dust=.25),
 S('dunes',47.2,53.4,[(.45,.50,1.05),(.55,.50,1.13)],xin=X,xout=X,haze=.5,hazec=(.26,.42,.52),wind=2,par=(.02,0)),
 S('summit',53.4,60,[(.52,.55,1.15),(.51,.46,1.04)],xin=X,rays=(.52,.40,.20),haze=.35,hazec=(.2,.34,.45),dust=.3),
 # 4  expiation
 S('tree',60,66.8,[(.57,.50,1.16),(.50,.48,1.04)],xout=X,haze=.4,hazec=(.26,.40,.48),wind=2,dust=.3),
 S('rainveil',66.8,76.2,[(.45,.52,1.05),(.54,.47,1.15)],xin=X,xout=X,rays=(.58,-.1,.45),haze=.35,rain=.18),
 S('dome',76.2,85,[(.50,.50,1.22),(.50,.50,1.04)],xin=X,rays=(.5,.5,.22),dust=.6),
 # 5  the test
 S('sea',85,91.6,[(.46,.48,1.06),(.54,.52,1.15)],xout=X,haze=.45,wind=2.5),
 S('hall',91.6,105,[(.50,.56,1.05),(.50,.45,1.20)],xin=X,rays=(.5,.12,.45),dust=.7,dolly=.05),
 # 6  hidden wisdom
 S('woods',105,113.2,[(.44,.52,1.06),(.56,.49,1.15)],xout=X,dust=.8,par=(.018,0)),
 S('clouds',113.2,125,[(.55,.52,1.18),(.50,.48,1.04)],xin=X,haze=.6,hazec=(.36,.46,.48),rays=(.15,-.05,.3)),
 # 7  istighfar and good opinion of Allah
 S('dusk',125,130.6,[(.42,.48,1.10),(.48,.46,1.22)],xout=X,haze=.25,dust=.2),
 S('arcade',130.6,136.4,[(.45,.50,1.04),(.55,.52,1.14)],xin=X,xout=X,rays=(.98,-.1,.30),dust=.7,par=(.016,0)),
 S('rosette',136.4,144.2,[(.50,.50,1.05),(.50,.50,1.24)],xin=X,xout=X,dust=.5),
 S('fez',144.2,149.2,[(.50,.54,1.14),(.50,.48,1.04)],xin=X,xout=X,dust=.4,haze=.2,hazec=(.2,.36,.5)),
 S('istanbul',149.2,155,[(.61,.50,1.31),(.62,.50,1.40)],xin=X,rays=(.1,-.1,.25),haze=.25,hazec=(.24,.42,.56)),
 # 8  the supplication of Yunus (empty night water only), then ease
 S('deep2',155,166.3,[(.44,.53,1.08),(.56,.47,1.24)],xout=2.0,haze=.3,exp=(.42,1.0),rays=(.62,-.1,.14)),
 S('dawnhills',166.3,174.1,[(.50,.55,1.14),(.50,.47,1.05)],xin=2.0,xout=1.8,rays=(.62,-.12,.24),haze=.3,hazec=(.28,.42,.52),exp=(.8,1.05)),
 S('dawnmosque',174.1,180,[(.50,.50,1.05),(.51,.46,1.15)],xin=1.8,haze=.4,hazec=(.16,.42,.70),rays=(1.0,.35,.20),dust=.7,exp=(.86,1.02))],
 dips=[(20,.55),(40,.55),(60,.55),(85,.55),(105,.55),(125,.55),(155,.75)],
 texts=[C('title',14.9,19.6),C('h2',21,25.6),C('hadith2',29.3,39.5),
 C('hadith3',47.8,54.3,p=.8),C('h3',55,59.5),C('hadith4',68.3,84.4,p=.8),C('h5',86.4,91.6),C('ayah5',93.0,104.4,p=.8),C('ayah6',115.2,124.3,p=.8),
 C('h7',126.3,131.2),C('ayah7',136.6,145.0,p=.8),C('hadith7',149.8,154.6,p=.8),C('ayah8',155.5,166.2),C('ayah94',166.5,174.7),C('final',174.8,180.5,i=1.5,p=.52)])
