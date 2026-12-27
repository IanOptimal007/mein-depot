"""Trachten der Arbeiter fuer alle Jahreszeiten. tracht(name) liefert (Koerper, Stoffe, Hut, Bart, Schnitt).
Nach arbeiter.py laden. Farben als lineare Werte. Bemalt wird mit Stoff (arbeiter.py): Karo, Naehte, Taschen, Knoepfe, Flecken."""
def _haut(c,c2):
    m=mat('haut',c,.48,0,col2=c2,noise_scale=9);b=m.node_tree.nodes['Principled BSDF'];b.inputs['Subsurface Weight'].default_value=.12;b.inputs['Subsurface Radius'].default_value=(.02,.008,.004);return m
def einf(name,c,rau=.9,bump=((60,.4),(9,.25)),c2=None,skala=20):return mat(name,c,rau,0,bump=list(bump),col2=c2 or tuple(v*1.45 for v in c),noise_scale=skala)
AUGW=mat('auge',(.72,.70,.67),.25);AUGI=mat('iris',(.030,.022,.016),.12)
HAUT=lambda:_haut((.52,.275,.195),(.62,.33,.25));SOHLE=mat('sohle',(.022,.018,.015),.8);LEDER=lambda c=(.115,.052,.022):einf('leder',c,.5,((34,.35),(7,.2)),skala=11)
STRICK=lambda c:einf('strick',c,.95,((75,.6),(30,.3)),skala=34);FELL=lambda c:einf('fell',c,.95,((38,1.),(90,.8)),skala=24)
def knoepfe(S_,z0,z1,n,c,x=0.):
    for i in range(n):S_.misch(S_.rund(x,z0+(z1-z0)*i/(n-1),.0095),c,.005)
def leiste(S_,z0,z1,b=.022,ton=.62):S_.misch(S_.recht(-b,b,z0,z1),None,.003);S_.naht(-b-.004,-b,z0,z1,ton=ton);S_.naht(b,b+.004,z0,z1,ton=ton)
def hose(c,flicken=None,cord=False,schmutz=(.16,.12,.085)):
    S_=Stoff(c);S_.fleck(.12,.18,.15,schmutz,.5,1).fleck(-.13,.20,.16,schmutz,.5,2).fleck(-.12,.50,.09,schmutz,.35,3).fleck(.12,.52,.09,schmutz,.35,4)
    if cord:S_.h+=.0014*np.sin(S_.X/.0085*2*math.pi)
    if flicken:
        for q in(-1,1):S_.misch(S_.recht(q*.135-.055,q*.135+.055,.42,.60),flicken,.004);S_.naht(q*.135-.060,q*.135-.055,.42,.60);S_.naht(q*.135+.055,q*.135+.060,.42,.60);S_.naht(q*.135-.055,q*.135+.055,.415,.42);S_.naht(q*.135-.055,q*.135+.055,.60,.605)
    for q in(-1,1):S_.naht(q*.205-.002,q*.205+.002,.1,.95);S_.naht(q*.185-.002,q*.185+.002,.80,.94,1)
    return S_
def hemd(c,dunkel=None,hell=(.7,.65,.55),g=.05,zk=None):
    S_=Stoff(c)
    if dunkel:S_.karo(dunkel,hell,g)
    leiste(S_,.80,1.46,.016);knoepfe(S_,.86,1.40,6,(.62,.58,.50));S_.tasche(.095,1.27,.085,.095,None,True,(.62,.58,.50));S_.naht(-.25,.25,1.335,1.339,0);return S_
def traeger(S_,c):
    for q in(-1,1):S_.misch(S_.recht(q*.095-.018,q*.095+.018,.95,1.47),c,.005);S_.naht(q*.095-.021,q*.095-.018,.95,1.47);S_.naht(q*.095+.018,q*.095+.021,.95,1.47)
    S_.misch(S_.recht(-.10,.10,1.16,1.185,0),c,.005)
    for q in(-1,1):S_.misch(S_.recht(q*.095-.018,q*.095+.018,.95,1.47,0),c,.005)
    return S_
def tracht(n):
    H_=HAUT();DUNKEL=einf('haar',(.045,.026,.015),.75,((90,.8),),skala=40);GRAU=einf('haarg',(.33,.31,.29),.8,((80,1.),),(.50,.48,.45),40);BLOND=einf('haarb',(.26,.15,.06),.7,((90,.8),),skala=40)
    g=dict(haut=H_,sohle=SOHLE,handschuh=LEDER((.22,.115,.048)),stiefel=LEDER((.075,.036,.018)),band=mat('band',(.03,.022,.018),.7),haar=DUNKEL,bart=einf('bart',(.062,.032,.017),.8,((70,1.),),skala=40))
    if n=='holzfaeller':
        j=Stoff((.46,.036,.026)).karo((.022,.018,.020),(.60,.42,.30),.066);leiste(j,.80,1.47);knoepfe(j,.86,1.42,6,(.03,.025,.02));j.tasche(.105,1.30,.10,.105,None,True,(.03,.025,.02));j.tasche(.135,1.00,.125,.13)
        return 'stark',dict(g,jacke=j,kragen=FELL((.58,.50,.38)),buendchen=FELL((.52,.45,.34)),hose=hose((.082,.088,.075),(.050,.054,.048)),hut=STRICK((.055,.085,.125)),bommel=FELL((.55,.52,.46)),umschlag=FELL((.42,.35,.26))),'muetze',True,dict(jacke_dick=.036,jacke_lang=.12,schuh=.23)
    if n=='zimmermann':
        j=Stoff((.055,.090,.155));leiste(j,.80,1.47);j.naht(-.2,.2,1.33,1.335,0)
        w=Stoff((.125,.066,.032),rau=.6);leiste(w,.80,1.47,.012);knoepfe(w,.90,1.32,5,(.55,.40,.16));w.tasche(.10,1.22,.075,.03,None,False);w.tasche(.11,1.04,.095,.09,None,True,(.55,.40,.16))
        return 'alt',dict(g,jacke=j,buendchen=STRICK((.045,.070,.115)),weste=w,hose=hose((.052,.047,.043),None,True),schal=STRICK((.36,.040,.026)),hut=einf('filz',(.040,.032,.027),.95,((55,.5),),skala=22),haar=GRAU,bart=GRAU,guertel=LEDER((.16,.078,.034)),umschlag=LEDER((.10,.050,.026))),'filz',True,dict(jacke_dick=.032,jacke_lang=.10,schuh=.22)
    if n=='schlitten':
        j=Stoff((.40,.215,.050));
        for z in np.arange(.84,1.46,.085):
            for q in(0,1):j.naht(-.24,.24,z,z+.005,q,-.005,ton=.7)
        leiste(j,.80,1.47,.018);j.tasche(.13,1.03,.11,.12,(.30,.15,.035))
        return 'jung',dict(g,jacke=j,buendchen=STRICK((.075,.050,.030)),hose=hose((.060,.085,.125),None),schal=STRICK((.070,.150,.080)),kragen=FELL((.50,.42,.32)),hut=STRICK((.075,.16,.090)),bommel=STRICK((.60,.52,.38)),haar=BLOND,umschlag=FELL((.50,.43,.33))),'muetze',False,dict(jacke_dick=.044,jacke_lang=.11,schuh=.24)
    if n=='frau_winter':
        j=Stoff((.030,.072,.048));leiste(j,.70,1.44,.020);knoepfe(j,.84,1.36,6,(.55,.40,.16));j.tasche(.11,.98,.10,.11)
        r=Stoff((.030,.072,.048));leiste(r,.30,1.0,.020);r.misch(r.recht(-.6,.6,.415,.440,None),(.50,.42,.28),.003)
        return 'frau',dict(g,jacke=j,rock=r,buendchen=FELL((.60,.54,.44)),kragen=FELL((.60,.54,.44)),hose=hose((.10,.072,.055)),schal=STRICK((.50,.36,.20)),hut=Stoff((.42,.050,.040)).misch(np.ones((1,1),np.float32)*0),haar=BLOND,zopf=BLOND,umschlag=FELL((.55,.49,.40)),handschuh=STRICK((.42,.050,.040))),'tuch',False,dict(jacke_dick=.032,jacke_lang=.05,rock=.50,schuh=.24)
    # ---------- Fruehling
    if n=='dachdecker':
        w=Stoff((.040,.037,.040),rau=.7);w.h+=.0014*np.sin(w.X/.0085*2*math.pi);leiste(w,.80,1.47,.012);knoepfe(w,.90,1.32,4,(.62,.58,.50));w.tasche(.10,1.06,.09,.09)
        return 'alt',dict(g,jacke=hemd((.66,.62,.54)),weste=w,hose=hose((.040,.037,.040),None,True),hut=einf('filz2',(.030,.026,.024),.95,((55,.5),),skala=22),haar=GRAU,bart=GRAU,guertel=LEDER((.20,.10,.042))),'filz',True,dict(jacke_dick=.020,aermel=.62,kragen=False,schuh=.17,handschuh=False)
    if n=='zaunbauer':return 'stark',dict(g,jacke=traeger(hemd((.10,.17,.27),(.035,.055,.10),(.55,.55,.50),.052),(.17,.085,.036)),hose=hose((.19,.135,.080),(.13,.088,.050)),hut=einf('kappe',(.12,.13,.075),.9,skala=22)),'kappe',True,dict(jacke_dick=.022,aermel=.62,kragen=False,schuh=.17)
    if n=='gaertnerin':
        r=Stoff((.13,.19,.29));r.misch(r.recht(-.6,.6,.44,.455,None),(.62,.58,.50),.002)
        return 'frau',dict(g,jacke=hemd((.62,.52,.42),(.48,.22,.17),(.66,.62,.55),.030),rock=r,schuerze=Stoff((.56,.50,.38)).tasche(.09,1.0,.11,.10),hose=hose((.13,.19,.29)),hut=Stoff((.50,.36,.10)),haar=BLOND,zopf=BLOND,stiefel=einf('gummi',(.045,.105,.060),.35,((20,.1),))),'tuch',False,dict(jacke_dick=.018,aermel=.62,rock=.50,kragen=False,schuh=.28,handschuh=False)
    # ---------- Sommer
    if n=='heumacher':return 'stark',dict(g,jacke=traeger(hemd((.60,.56,.48),(.30,.36,.42),(.62,.60,.55),.026),(.13,.060,.028)),hose=hose((.22,.165,.10),(.16,.115,.066)),hut=einf('stroh',(.55,.38,.14),.85,((90,.8),(25,.4)),skala=40)),'stroh',True,dict(jacke_dick=.018,aermel=.55,kragen=False,schuh=.16,handschuh=False)
    if n=='heumacherin':
        r=Stoff((.36,.085,.070));r.misch(r.recht(-.6,.6,.46,.475,None),(.62,.55,.42),.002)
        return 'frau',dict(g,jacke=hemd((.66,.63,.56)),rock=r,schuerze=Stoff((.52,.52,.50)),weste=Stoff((.055,.075,.060)),hose=hose((.36,.085,.070)),hut=einf('stroh',(.60,.43,.17),.85,((90,.8),(25,.4)),skala=40),haar=BLOND,zopf=BLOND),'stroh',False,dict(jacke_dick=.016,aermel=.45,rock=.46,kragen=False,schuh=.16,handschuh=False)
    # ---------- Herbst
    if n=='erntehelfer':return 'jung',dict(g,jacke=hemd((.42,.17,.045),(.11,.050,.022),(.62,.45,.22),.058),weste=Stoff((.085,.080,.045)).tasche(.11,1.04,.10,.10),hose=hose((.075,.080,.085),(.050,.053,.058)),schal=STRICK((.50,.30,.080)),hut=einf('kappe',(.16,.085,.040),.9,skala=22),haar=BLOND,umschlag=LEDER((.10,.050,.026))),'kappe',False,dict(jacke_dick=.026,kragen=False,schuh=.20)
    if n=='laubharker':
        j=Stoff((.13,.115,.055));leiste(j,.80,1.47);knoepfe(j,.86,1.42,5,(.35,.22,.10));j.tasche(.12,1.02,.12,.12)
        return 'alt',dict(g,jacke=j,buendchen=STRICK((.085,.070,.035)),hose=hose((.115,.070,.040),None,True),schal=STRICK((.40,.115,.035)),hut=einf('filz3',(.095,.060,.032),.95,((55,.5),),skala=22),haar=GRAU,bart=GRAU,umschlag=LEDER((.10,.050,.026))),'filz',True,dict(jacke_dick=.030,schuh=.22)
    # ---------- Frau mit Korb in den anderen Jahreszeiten (Winter: frau_winter)
    if n=='frau_fruehling':a,g_,h,b,f=tracht('gaertnerin');g_.pop('schuerze');g_.update(weste=Stoff((.10,.15,.085)),hut=Stoff((.46,.16,.17)),stiefel=g['stiefel']);return a,g_,h,b,f
    if n=='frau_sommer':
        a,g_,h,b,f=tracht('heumacherin');g_.pop('schuerze');r=Stoff((.17,.27,.36));r.misch(r.recht(-.6,.6,.46,.475,None),(.66,.62,.54),.002);g_.update(rock=r,hose=hose((.17,.27,.36)),weste=Stoff((.13,.085,.055)));return a,g_,h,b,f
    if n=='frau_herbst':
        r=Stoff((.20,.085,.040));r.misch(r.recht(-.6,.6,.44,.455,None),(.55,.36,.13),.002);j=Stoff((.17,.11,.055));leiste(j,.80,1.44);knoepfe(j,.86,1.36,5,(.55,.40,.16))
        return 'frau',dict(g,jacke=j,rock=r,hose=hose((.10,.060,.035)),schal=STRICK((.50,.27,.055)),hut=Stoff((.36,.10,.035)),haar=BLOND,zopf=BLOND,umschlag=LEDER((.10,.050,.026))),'tuch',False,dict(jacke_dick=.028,jacke_lang=.05,rock=.50,schuh=.22,handschuh=False)
    raise KeyError(n)
def arbeiter(n,ort,dreh):a,st,hu,ba,fo=tracht(n);return Mensch(a,st,hu,ba,ort,dreh,form=fo)
