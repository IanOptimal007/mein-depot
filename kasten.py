"""Briefkasten mit geschlossener Klappe (MB+FLZU) und mit Brief und Fahne oben (MB+FLAUF). Aus tal_h.py."""
# Briefkasten
bpx,bpy_=-.42,-3.95;bz=gh(bpx,bpy_)
BK=bpy.data.objects.new('bk',None);C.objects.link(BK);BK.location=(bpx,bpy_,bz-.05);BK.rotation_euler=(0,0,-.42)
BRED=mat('briefrot',(.40,.030,.022),.42,.0);PAP=mat('papier',(.93,.89,.80),.75);SIE=mat('siegel',(.55,.02,.02),.4)
MB=[box((.085,.085,.80),(0,0,.40),LOG,BK)]
bm=bmesh.new();L_=.50;pts=[(-.135,0),(-.135,.15)]+[(-.135*math.cos(t),.15+.135*math.sin(t)) for t in np.linspace(.15,2.99,14)]+[(.135,.15),(.135,0)]
f=[bm.verts.new((x,-L_/2,z)) for x,z in pts];g=[bm.verts.new((x,L_/2,z)) for x,z in pts];bm.faces.new(f);bm.faces.new(g[::-1])
for i in range(len(pts)):k=(i+1)%len(pts);bm.faces.new((f[i],g[i],g[k],f[k]))
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
MB.append(add(bm2(bm),'kasten',BRED,(0,0,.80),(0,0,0),BK,False));md=MB[-1].modifiers.new('b','BEVEL');md.width=.016;md.segments=3;md.limit_method='ANGLE'
MB.append(box((.30,.035,.03),(0,-.262,.80),TRIM,BK));MB.append(ball(.018,(0,-.275,1.04),IRON,BK))
MB.append(snowmesh([('s',(.135,.27,.075),(0,0,1.10),(0,0,0)),('s',(.10,.16,.06),(.02,-.10,1.14),(0,0,0))],.012,4,.012,BK,dscale=.12));MB.append(snowmesh([('s',(.16,.15,.10),(0,0,.05),(0,0,0))],.014,4,.02,BK,dscale=.12))
FLZU=[box((.016,.20,.03),(.150,.02,.90),TRIM,BK),box((.018,.07,.075),(.150,.10,.905),TRIM,BK)]
FLAUF=[box((.018,.032,.30),(.150,-.08,1.03),TRIM,BK),box((.020,.12,.085),(.150,-.03,1.15),RED,BK),box((.215,.30,.016),(-.005,-.30,.935),PAP,BK,rot=(.42,0,.10),bev=.004),ball(.026,(-.005,-.335,.932),SIE,BK,(1,1,.35))]
def zeig(l,an):
    for o_ in l:o_.hide_render=not an
