import adsk.core, adsk.fusion, math, random

PARAMS = [
    # ---- entrees ----
    ('nb_tl', '100', '', 'Nombre de toploaders'),
    ('tl_e', '1.6 mm', 'mm', 'Epaisseur toploader (mesurer 10 empiles / 10)'),
    ('tl_w', '77 mm', 'mm', 'Largeur toploader'),
    ('tl_h', '101 mm', 'mm', 'Hauteur toploader'),
    ('foison', '1.2', '', 'Foisonnement pour feuilleter'),
    ('jeu_lat', '0.5 mm', 'mm', 'Jeu lateral par cote'),
    ('deg_haut', '2 mm', 'mm', 'Degagement sous couvercle'),
    ('h_ratio', '0.55', '', 'Hauteur murs / hauteur toploader'),
    ('ep_mur', '1.6 mm', 'mm', 'Epaisseur murs'),
    ('ep_fond', '1.2 mm', 'mm', 'Epaisseur fond'),
    ('ep_couv', '1.2 mm', 'mm', 'Epaisseur dessus couvercle'),
    ('jeu_couv', '0.3 mm', 'mm', 'Jeu couvercle / bac'),
    ('recouv', '12 mm', 'mm', 'Recouvrement couvercle sur bac'),
    ('h_col', '2 mm', 'mm', 'Partie droite collerette'),
    ('hex_d', '6 mm', 'mm', 'Hexagone entre plats'),
    ('hex_gap', '1.5 mm', 'mm', 'Matiere entre hexagones'),
    ('r_hex', '0.8 mm', 'mm', 'Arrondi des coins des hexagones'),
    ('hex_var', '0.4', '', 'Reduction max de taille des alveoles (bruit doux) - relancer le script'),
    ('hex_bruit', '35 mm', 'mm', 'Echelle du bruit (taille des vagues) - relancer le script'),
    ('graine', '1', '', 'Graine aleatoire du bruit - relancer le script'),
    ('bord', '2.5 mm', 'mm', 'Cadre plein (> ep_mur)'),
    ('r_coin', '6 mm', 'mm', 'Rayon des coins verticaux exterieurs du bac (> ep_mur)'),
    ('r_arete', '1.5 mm', 'mm', 'Arrondi du pourtour: dessous du bac, dessus du couvercle'),
    ('biseau', '0.8 mm', 'mm', 'Biseau haut du bac (ext.) et bas du couvercle (int.)'),
    # ---- calcules ----
    ('int_L', 'nb_tl * tl_e * foison', 'mm', 'calc'),
    ('int_l', 'tl_w + 2 * jeu_lat', 'mm', 'calc'),
    ('ext_L', 'int_L + 2 * ep_mur', 'mm', 'calc'),
    ('ext_l', 'int_l + 2 * ep_mur', 'mm', 'calc'),
    ('h_mur', 'tl_h * h_ratio', 'mm', 'calc'),
    ('z_top', 'ep_fond + h_mur', 'mm', 'calc'),
    ('z_col', 'z_top - recouv', 'mm', 'calc'),
    ('larg_col', 'jeu_couv + ep_mur', 'mm', 'calc'),
    ('z_colb', 'z_col - h_col - larg_col', 'mm', 'calc'),
    ('z_ceil', 'ep_fond + tl_h + deg_haut', 'mm', 'calc'),
    ('cint_L', 'ext_L + 2 * jeu_couv', 'mm', 'calc'),
    ('cint_l', 'ext_l + 2 * jeu_couv', 'mm', 'calc'),
    ('cext_L', 'cint_L + 2 * ep_mur', 'mm', 'calc'),
    ('cext_l', 'cint_l + 2 * ep_mur', 'mm', 'calc'),
    ('h_couv', 'z_ceil + ep_couv - z_col', 'mm', 'calc'),
    ('p_v', 'hex_d + hex_gap', 'mm', 'calc pas vertical'),
    ('p_h', 'p_v * sqrt(3) / 2', 'mm', 'calc pas horizontal'),
    ('hex_w', 'hex_d * 2 / sqrt(3)', 'mm', 'calc largeur pointe a pointe'),
    ('ref_k', 'cext_L + z_ceil + 10 mm', 'mm', 'calc point de reference esquisses'),
    # zones alveolees: largeur W, hauteur H, centre vertical C
    ('bL_W', 'ext_L - 2 * (r_coin + bord)', 'mm', 'zone bac long (hors coins arrondis)'),
    ('bl_W', 'ext_l - 2 * (r_coin + bord)', 'mm', 'zone bac court (hors coins arrondis)'),
    ('bz_H', 'z_top + p_v - ep_fond - bord', 'mm', 'zone bac: cadre en bas seulement, collerette perforee, creneaux en haut'),
    ('bz_C', '(ep_fond + bord + z_top + p_v) / 2', 'mm', 'zone bac centre'),
    ('cL_W', 'cext_L - 2 * (r_coin + larg_col + bord)', 'mm', 'zone couvercle long'),
    ('tL_W', 'cext_L - 2 * bord', 'mm', 'zone dessus long'),
    ('cl_W', 'cext_l - 2 * (r_coin + larg_col + bord)', 'mm', 'zone couvercle court'),
    ('tl_W', 'cext_l - 2 * bord', 'mm', 'zone dessus court'),
    ('c_H', 'z_ceil - bord - z_col + p_v', 'mm', 'zone couvercle: pas de cadre en bas (creneaux)'),
    ('c_C', '(z_col - p_v + z_ceil - bord) / 2', 'mm', 'zone couvercle centre'),
    ('l_H', 'z_ceil + p_v - ep_fond', 'mm', 'etendue de la grille laterale'),
    ('l_C', '(ep_fond + z_ceil) / 2', 'mm', 'ancrage de la grille laterale'),
]

VI = adsk.core.ValueInput.createByString
P3 = adsk.core.Point3D.create
F = adsk.fusion.FeatureOperations
HOR = adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation
VER = adsk.fusion.DimensionOrientations.VerticalDimensionOrientation


def run(_context: str):
    app = adsk.core.Application.get()
    gp = app.preferences.generalPreferences
    if gp.defaultModelingOrientation != adsk.core.DefaultModelingOrientations.ZUpModelingOrientation:
        gp.defaultModelingOrientation = adsk.core.DefaultModelingOrientations.ZUpModelingOrientation
        print('Preference: orientation Z vers le haut activee')
    for d in list(app.documents):
        if not d.isSaved:
            ds = adsk.fusion.Design.cast(d.products.itemByProductType('DesignProductType'))
            if ds and ds.userParameters.itemByName('nb_tl'):
                d.close(False)
    doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    des = adsk.fusion.Design.cast(app.activeProduct)
    des.designType = adsk.fusion.DesignTypes.ParametricDesignType
    root = des.rootComponent
    up = des.userParameters
    for n, e, u, c in PARAMS:
        up.add(n, VI(e), u, c)
    um = des.unitsManager
    ev = lambda e: um.evaluateExpression(e, 'cm')

    sketches = root.sketches
    planes = root.constructionPlanes
    extrudes = root.features.extrudeFeatures
    combines = root.features.combineFeatures
    patterns = root.features.rectangularPatternFeatures

    def oplane(expr, name):
        pi = planes.createInput()
        pi.setByOffset(root.xYConstructionPlane, VI(expr))
        pl = planes.add(pi)
        pl.name = name
        return pl

    class Frame:
        """Maps model (h, v) coordinates on a sketch plane: model point = o + h*hdir + v*vdir."""
        def __init__(self, sk, hdir, vdir, o=(0, 0, 0)):
            self.sk, self.hdir, self.vdir, self.o = sk, hdir, vdir, o
            a = sk.modelToSketchSpace(self.m(0, 0)); b = sk.modelToSketchSpace(self.m(1, 0))
            self.h_is_x = abs(b.x - a.x) > abs(b.y - a.y)
            self.hor = HOR if self.h_is_x else VER
            self.ver = VER if self.h_is_x else HOR
        def m(self, h, v):
            hd, vd, o = self.hdir, self.vdir, self.o
            return P3(o[0] + hd[0] * h + vd[0] * v, o[1] + hd[1] * h + vd[1] * v, o[2] + hd[2] * h + vd[2] * v)
        def s(self, h, v):
            return self.sk.modelToSketchSpace(self.m(h, v))
        def par_h(self, line):
            cons = self.sk.geometricConstraints
            (cons.addHorizontal if self.h_is_x else cons.addVertical)(line)
        def par_v(self, line):
            cons = self.sk.geometricConstraints
            (cons.addVertical if self.h_is_x else cons.addHorizontal)(line)
        def dim(self, p1, p2, horiz, expr):
            g1, g2 = p1.geometry, p2.geometry
            tp = P3((g1.x + g2.x) / 2 + 0.3, (g1.y + g2.y) / 2 + 0.3, 0)
            d = self.sk.sketchDimensions.addDistanceDimension(p1, p2, self.hor if horiz else self.ver, tp)
            d.parameter.expression = expr
            return d

    def rect(fr, w_expr, h_expr, cv_expr='0 mm', r_expr=None):
        """Rectangle (coins arrondis si r_expr) centre en h=0 et v=cv, totalement contraint. Renvoie son profil."""
        sk = fr.sk
        w, h, cv = ev(w_expr), ev(h_expr), ev(cv_expr)
        L = sk.sketchCurves.sketchLines
        pts = [fr.s(-w / 2, cv - h / 2), fr.s(w / 2, cv - h / 2), fr.s(w / 2, cv + h / 2), fr.s(-w / 2, cv + h / 2)]
        l0 = L.addByTwoPoints(pts[0], pts[1])
        l1 = L.addByTwoPoints(l0.endSketchPoint, pts[2])
        l2 = L.addByTwoPoints(l1.endSketchPoint, pts[3])
        l3 = L.addByTwoPoints(l2.endSketchPoint, l0.startSketchPoint)
        fr.par_h(l0); fr.par_h(l2); fr.par_v(l1); fr.par_v(l3)
        fr.dim(l0.startSketchPoint, l0.endSketchPoint, True, w_expr)
        fr.dim(l1.startSketchPoint, l1.endSketchPoint, False, h_expr)
        corner = l1.endSketchPoint  # (+w/2, cv+h/2)
        fr.dim(sk.originPoint, corner, True, '(' + w_expr + ') / 2')
        fr.dim(sk.originPoint, corner, False, 'abs(' + cv_expr + ' + (' + h_expr + ') / 2)')
        if r_expr:
            r0 = min(ev(r_expr), w / 3, h / 3)
            arcs = [sk.sketchCurves.sketchArcs.addFillet(a, a.startSketchPoint.geometry, b, b.endSketchPoint.geometry, r0)
                    for a, b in [(l0, l1), (l1, l2), (l2, l3), (l3, l0)]]
            c0 = arcs[0].centerSketchPoint.geometry
            sk.sketchDimensions.addRadialDimension(arcs[0], P3(c0.x + 0.37, c0.y + 0.29, 0)).parameter.expression = r_expr
            for a in arcs[1:]:
                sk.geometricConstraints.addEqual(arcs[0], a)
        best = None
        for i in range(sk.profiles.count):
            p = sk.profiles.item(i)
            a = p.areaProperties().area
            if best is None or a > best[0]:
                best = (a, p)
        return best[1]

    def extrude(profiles, op, dist, neg=False, bodies=None, taper=None, sym=False):
        inp = extrudes.createInput(profiles, op)
        if sym:
            inp.setSymmetricExtent(VI(dist), True)
        else:
            ed = adsk.fusion.DistanceExtentDefinition.create(VI(dist))
            dirn = adsk.fusion.ExtentDirections.NegativeExtentDirection if neg else adsk.fusion.ExtentDirections.PositiveExtentDirection
            if taper:
                inp.setOneSideExtent(ed, dirn, VI(taper))
            else:
                inp.setOneSideExtent(ed, dirn)
        if bodies is not None:
            inp.participantBodies = bodies
        return extrudes.add(inp)

    def combine(target, tool, op, keep=True, name=None):
        tools = adsk.core.ObjectCollection.create(); tools.add(tool)
        ci = combines.createInput(target, tools)
        ci.operation = op
        ci.isKeepToolBodies = keep
        f = combines.add(ci)
        if name: f.name = name
        return f

    ex, ey, ez = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    xy = root.xYConstructionPlane

    # ================= BAC =================
    sk = sketches.add(xy); sk.name = 'Bac_contour'
    f = extrude(rect(Frame(sk, ex, ey), 'ext_L', 'ext_l', r_expr='r_coin'), F.NewBodyFeatureOperation, 'z_top'); f.name = 'Bac_bloc'
    bac = f.bodies.item(0); bac.name = 'Bac'

    pl = oplane('z_colb', 'Plan_collerette_bas')
    sk = sketches.add(pl); sk.name = 'Collerette_chanfrein'
    prof = rect(Frame(sk, ex, ey, (0, 0, ev('z_colb'))), 'ext_L', 'ext_l', r_expr='r_coin')
    f = extrude(prof, F.JoinFeatureOperation, 'larg_col', taper='-45 deg')
    if bac.boundingBox.maxPoint.x < ev('cext_L') / 2 - 1e-4:
        f.deleteMe()
        f = extrude(prof, F.JoinFeatureOperation, 'larg_col', taper='45 deg')
    f.name = 'Collerette_chanfrein'
    pl = oplane('z_colb + larg_col', 'Plan_collerette_haut')
    sk = sketches.add(pl); sk.name = 'Collerette_droite'
    f = extrude(rect(Frame(sk, ex, ey, (0, 0, ev('z_colb + larg_col'))), 'cext_L', 'cext_l', r_expr='r_coin + larg_col'), F.JoinFeatureOperation, 'h_col')
    f.name = 'Collerette_droite'

    pl = oplane('z_top', 'Plan_haut_bac')
    sk = sketches.add(pl); sk.name = 'Bac_interieur'
    f = extrude(rect(Frame(sk, ex, ey, (0, 0, ev('z_top'))), 'int_L', 'int_l', r_expr='r_coin - ep_mur'), F.CutFeatureOperation, 'h_mur', neg=True, bodies=[bac])
    f.name = 'Bac_evidement'

    # ================= COUVERCLE =================
    plc = oplane('z_col', 'Plan_appui_couvercle')
    sk = sketches.add(plc); sk.name = 'Couvercle_contour'
    f = extrude(rect(Frame(sk, ex, ey, (0, 0, ev('z_col'))), 'cext_L', 'cext_l', r_expr='r_coin + larg_col'), F.NewBodyFeatureOperation, 'h_couv')
    f.name = 'Couvercle_bloc'
    couv = f.bodies.item(0); couv.name = 'Couvercle'
    sk = sketches.add(plc); sk.name = 'Couvercle_interieur'
    f = extrude(rect(Frame(sk, ex, ey, (0, 0, ev('z_col'))), 'cint_L', 'cint_l', r_expr='r_coin + jeu_couv'), F.CutFeatureOperation, 'z_ceil - z_col', bodies=[couv])
    f.name = 'Couvercle_evidement'

    # ================= BISEAUX D'EMBOITEMENT + ARRONDIS DE POURTOUR =================
    def loop_edge(body, z, hy):
        """Une arete droite (le long de X) du contour a la hauteur z, sur |y| = hy ; la chaine tangente fait le reste."""
        col = adsk.core.ObjectCollection.create()
        for e in body.edges:
            a, b = e.startVertex.geometry, e.endVertex.geometry
            if (abs(a.z - z) < 1e-5 and abs(b.z - z) < 1e-5 and abs(abs(a.y) - hy) < 1e-5 and abs(a.y - b.y) < 1e-5
                    and abs(a.x - b.x) > 1e-3):
                col.add(e)
                return col
        raise RuntimeError('arete introuvable z=%.2f' % (z * 10))
    chamfers = root.features.chamferFeatures
    for nm, body, z, hy in [('Biseau_haut_bac', bac, ev('z_top'), ev('ext_l') / 2),
                            ('Biseau_bas_couvercle', couv, ev('z_col'), ev('cint_l') / 2)]:
        ci = chamfers.createInput2()
        ci.chamferEdgeSets.addEqualDistanceChamferEdgeSet(loop_edge(body, z, hy), VI('biseau'), True)
        f = chamfers.add(ci)
        f.name = nm
    fillets = root.features.filletFeatures
    for nm, body, z, hy in [('Arrondi_dessous_bac', bac, 0.0, ev('ext_l') / 2),
                            ('Arrondi_dessus_couvercle', couv, ev('z_ceil + ep_couv'), ev('cext_l') / 2)]:
        fi = fillets.createInput()
        try:
            fi.edgeSetInputs.addConstantRadiusEdgeSet(loop_edge(body, z, hy), VI('r_arete'), True)
        except AttributeError:
            fi.addConstantRadiusEdgeSet(loop_edge(body, z, hy), VI('r_arete'), True)
        f = fillets.add(fi)
        f.name = nm

    # ================= ALVEOLES =================
    # ---------- bruit doux (value noise 3D, 2 octaves), deterministe via la graine ----------
    rnd = random.Random(int(um.evaluateExpression('graine', '')))
    table = [rnd.random() for _ in range(256)]
    perm = list(range(256)); rnd.shuffle(perm)
    def lat(ix, iy, iz):
        return table[perm[(perm[(perm[ix & 255] + iy) & 255] + iz) & 255]]
    def vnoise(x, y, z):
        ix, iy, iz = math.floor(x), math.floor(y), math.floor(z)
        fx, fy, fz = x - ix, y - iy, z - iz
        sx, sy, sz = [t * t * (3 - 2 * t) for t in (fx, fy, fz)]
        def l(a, b, t): return a + (b - a) * t
        c = [[[lat(ix + i, iy + j, iz + k) for k in (0, 1)] for j in (0, 1)] for i in (0, 1)]
        return l(l(l(c[0][0][0], c[0][0][1], sz), l(c[0][1][0], c[0][1][1], sz), sy),
                 l(l(c[1][0][0], c[1][0][1], sz), l(c[1][1][0], c[1][1][1], sz), sy), sx)
    sc = ev('hex_bruit')
    def bruit(p):
        n = 0.65 * vnoise(p.x / sc, p.y / sc, p.z / sc) + 0.35 * vnoise(p.x / sc * 2.3 + 17, p.y / sc * 2.3 + 5, p.z / sc * 2.3 + 11)
        return min(1.0, max(0.0, (n - 0.5) * 2.2 + 0.5))

    def rounded_hex(fr, h, v, d, r):
        """Hexagone cote plat parallele a h, entre plats d, coins arrondis r (geometrie figee)."""
        sk = fr.sk
        ri = (d - 2 * r) / math.sqrt(3)  # rayon des sommets de l'hexagone interieur
        S = lambda a, rr, cx, cy: fr.s(cx + rr * math.cos(math.radians(a)), cy + rr * math.sin(math.radians(a)))
        arcs = []
        for k in range(6):
            th = 60 * k
            cx, cy = h + ri * math.cos(math.radians(th)), v + ri * math.sin(math.radians(th))
            arcs.append(sk.sketchCurves.sketchArcs.addByThreePoints(S(th - 30, r, cx, cy), S(th, r, cx, cy), S(th + 30, r, cx, cy)))
        # extremites: start = th-30, end = th+30 (ou inverse selon orientation de l'esquisse)
        def ends(arc, th, cx, cy):
            pa, pb = arc.startSketchPoint, arc.endSketchPoint
            target = S(th + 30, r, cx, cy)
            return (pa, pb) if pb.geometry.distanceTo(target) < pa.geometry.distanceTo(target) else (pb, pa)
        E = []
        for k in range(6):
            th = 60 * k
            cx, cy = h + ri * math.cos(math.radians(th)), v + ri * math.sin(math.radians(th))
            E.append(ends(arcs[k], th, cx, cy))
        for k in range(6):
            sk.sketchCurves.sketchLines.addByTwoPoints(E[k][1], E[(k + 1) % 6][0])

    def hexface(name, plane, hdir, vdir, o, W, H, C, targets, ax1, ax2, zr='r_coin'):
        """Grille d'hexagones (reseau centre en h=0, v=C, couvrant la zone W x H), appliquee a chaque
        cible (corps, Wz, Hz, Cz): les alveoles sont rognees net par le cadre plein de la zone cible."""
        T = '((%s) / 2 + hex_w / 2)' % W
        S = '((%s) / 2 + hex_d / 2)' % H
        kA = '(ceil(%s / (2 * p_h)) - 1)' % T
        kB = '(ceil((%s / p_h - 1) / 2) - 1)' % T
        iA = '(ceil(%s / p_v) - 1)' % S
        mB = '(ceil(%s / p_v - 0.5) - 1)' % S
        seeds = [
            ('A', 'ref_k - 2 * %s * p_h' % kA, 'ref_k + (%s) - %s * p_v' % (C, iA),
             '2 * %s + 1' % kA, '2 * %s + 1' % iA),
            ('B', 'ref_k - (2 * %s + 1) * p_h' % kB, 'ref_k + (%s) - (%s + 0.5) * p_v' % (C, mB),
             'max(1; 2 * (%s + 1))' % kB, 'max(1; 2 * (%s + 1))' % mB),
        ]
        # grands blocs (couvrent tout le modele) : un bloc a percer + un bloc pour le cadre, par cible
        sk = sketches.add(plane); sk.name = name + '_bloc'
        big = rect(Frame(sk, hdir, vdir, o), '2 * ref_k', '2 * ref_k')
        blocs = []
        for i, t in enumerate(targets):
            f = extrude(big, F.NewBodyFeatureOperation, '2 * ref_k', sym=True)
            f.name = '%s_bloc%d' % (name, i)
            blocs.append(f.bodies.item(0))
        # alveoles de tailles variables (bruit doux), dessinees une a une puis percees dans les blocs
        sk = sketches.add(plane); sk.name = name + '_hex'
        fr = Frame(sk, hdir, vdir, o)
        sk.isComputeDeferred = True
        Wv, Hv, Cv = ev(W), ev(H), ev(C)
        hd, rh, var = ev('hex_d'), ev('r_hex'), um.evaluateExpression('hex_var', '')
        pv = hd + ev('hex_gap'); ph = pv * math.sqrt(3) / 2; hw = hd * 2 / math.sqrt(3)
        T, Sv = Wv / 2 + hw / 2, Hv / 2 + hd / 2
        nh, nv = int(T / ph) + 2, int(Sv / pv) + 2
        count = 0
        for j in range(-nh, nh + 1):
            h = j * ph
            if abs(h) >= T:
                continue
            off = pv / 2 if j % 2 else 0.0
            for i in range(-nv, nv + 1):
                v = Cv + off + i * pv
                if abs(v - Cv) >= Sv:
                    continue
                d = hd * (1 - var * bruit(fr.m(h, v)))
                rounded_hex(fr, h, v, d, min(rh, d * 0.25))
                count += 1
        sk.isComputeDeferred = False
        profs = adsk.core.ObjectCollection.create()
        for i in range(sk.profiles.count):
            profs.add(sk.profiles.item(i))
        cf = extrude(profs, F.CutFeatureOperation, '2 * ref_k', bodies=blocs, sym=True)
        cf.name = name + '_alveoles'
        print(name, count, 'alveoles', profs.count, 'profils')
        # par cible : bloc perce + cadre plein -> masque ; corps = corps INTER masque
        for i, (body, Wz, Hz, Cz) in enumerate(targets):
            f = extrude(big, F.NewBodyFeatureOperation, '2 * ref_k', sym=True)
            f.name = '%s_cadre%d' % (name, i)
            cadre = f.bodies.item(0)
            sk = sketches.add(plane); sk.name = '%s_zone%d' % (name, i)
            f = extrude(rect(Frame(sk, hdir, vdir, o), Wz, Hz, Cz, r_expr=zr), F.NewBodyFeatureOperation, '2 * ref_k', sym=True)
            f.name = '%s_zone%d' % (name, i)
            zone = f.bodies.item(0)
            combine(cadre, zone, F.CutFeatureOperation, False, '%s_cadre%d_evide' % (name, i))
            combine(blocs[i], cadre, F.JoinFeatureOperation, False, '%s_masque%d' % (name, i))
            combine(body, blocs[i], F.IntersectFeatureOperation, False, '%s_applique%d' % (name, i))

    X, Y, Z = root.xConstructionAxis, root.yConstructionAxis, root.zConstructionAxis
    XZ, YZ = root.xZConstructionPlane, root.yZConstructionPlane
    # une seule grille par face laterale, partagee par le bac et le couvercle ; seuls les cadres changent
    hexface('Alv_long', XZ, ex, ez, (0, 0, 0), 'cL_W', 'l_H', 'l_C',
            [(bac, 'bL_W', 'bz_H', 'bz_C'), (couv, 'cL_W', 'c_H', 'c_C')], X, Z)
    hexface('Alv_court', YZ, ey, ez, (0, 0, 0), 'cl_W', 'l_H', 'l_C',
            [(bac, 'bl_W', 'bz_H', 'bz_C'), (couv, 'cl_W', 'c_H', 'c_C')], Y, Z)
    pltop = oplane('z_ceil', 'Plan_plafond')
    hexface('Alv_dessus', pltop, ex, ey, (0, 0, ev('z_ceil')), 'tL_W', 'tl_W', '0 mm',
            [(couv, 'tL_W', 'tl_W', '0 mm')], X, Y, zr='r_coin + larg_col - bord')

    bad = []
    for i in range(des.timeline.count):
        it = des.timeline.item(i)
        if it.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState:
            bad.append((it.name, it.errorOrWarningMessage))
    print('PB', bad)
    for b in root.bRepBodies:
        bb = b.boundingBox
        print(b.name, 'vol cm3 %.1f' % b.volume, [round(10 * v, 1) for v in bb.minPoint.asArray()], [round(10 * v, 1) for v in bb.maxPoint.asArray()])
    unf = [s.name for s in root.sketches if not s.isFullyConstrained]
    print('esquisses non totalement contraintes:', unf)
    app.activeViewport.viewOrientation = adsk.core.ViewOrientations.IsoTopRightViewOrientation
    app.activeViewport.fit()
