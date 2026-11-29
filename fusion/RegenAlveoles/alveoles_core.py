"""Regeneration des alveoles a taille variable (bruit doux) de la boite a toploaders.

Pour chaque face (Alv_long, Alv_court, Alv_dessus) : on remonte la timeline juste avant
l'esquisse <face>_hex, on supprime l'esquisse et la coupe <face>_alveoles, on redessine les
hexagones avec les parametres actuels puis on recoupe les blocs <face>_bloc0..n.
Les operations suivantes (cadres, masques, intersections) se recalculent seules.
"""
import adsk.core, adsk.fusion, math, random

P3 = adsk.core.Point3D.create

FACES = [
    # nom, plan, dir h, dir v, decalage z de l'origine du repere, largeur, hauteur, centre de la zone
    ('Alv_long', 'XZ', (1, 0, 0), (0, 0, 1), None, 'cL_W', 'l_H', 'l_C'),
    ('Alv_court', 'YZ', (0, 1, 0), (0, 0, 1), None, 'cl_W', 'l_H', 'l_C'),
    ('Alv_dessus', 'Plan_plafond', (1, 0, 0), (0, 1, 0), 'z_ceil', 'tL_W', 'tl_W', '0 mm'),
]


class Frame:
    """Repere (h, v) d'une esquisse : point modele = o + h*hdir + v*vdir."""
    def __init__(self, sk, hdir, vdir, o):
        self.sk, self.hdir, self.vdir, self.o = sk, hdir, vdir, o

    def m(self, h, v):
        hd, vd, o = self.hdir, self.vdir, self.o
        return P3(o[0] + hd[0] * h + vd[0] * v, o[1] + hd[1] * h + vd[1] * v, o[2] + hd[2] * h + vd[2] * v)

    def s(self, h, v):
        return self.sk.modelToSketchSpace(self.m(h, v))


def make_noise(seed, scale):
    rnd = random.Random(int(seed))
    table = [rnd.random() for _ in range(256)]
    perm = list(range(256))
    rnd.shuffle(perm)

    def lat(ix, iy, iz):
        return table[perm[(perm[(perm[ix & 255] + iy) & 255] + iz) & 255]]

    def vnoise(x, y, z):
        ix, iy, iz = math.floor(x), math.floor(y), math.floor(z)
        fx, fy, fz = x - ix, y - iy, z - iz
        sx, sy, sz = [t * t * (3 - 2 * t) for t in (fx, fy, fz)]

        def l(a, b, t):
            return a + (b - a) * t
        c = [[[lat(ix + i, iy + j, iz + k) for k in (0, 1)] for j in (0, 1)] for i in (0, 1)]
        return l(l(l(c[0][0][0], c[0][0][1], sz), l(c[0][1][0], c[0][1][1], sz), sy),
                 l(l(c[1][0][0], c[1][0][1], sz), l(c[1][1][0], c[1][1][1], sz), sy), sx)

    def bruit(p):
        n = (0.65 * vnoise(p.x / scale, p.y / scale, p.z / scale)
             + 0.35 * vnoise(p.x / scale * 2.3 + 17, p.y / scale * 2.3 + 5, p.z / scale * 2.3 + 11))
        return min(1.0, max(0.0, (n - 0.5) * 2.2 + 0.5))
    return bruit


def rounded_hex(fr, h, v, d, r):
    """Hexagone cote plat parallele a h, entre plats d, coins arrondis r (geometrie figee)."""
    sk = fr.sk
    ri = (d - 2 * r) / math.sqrt(3)

    def S(a, rr, cx, cy):
        return fr.s(cx + rr * math.cos(math.radians(a)), cy + rr * math.sin(math.radians(a)))
    arcs, centres = [], []
    for k in range(6):
        th = 60 * k
        cx, cy = h + ri * math.cos(math.radians(th)), v + ri * math.sin(math.radians(th))
        centres.append((th, cx, cy))
        arcs.append(sk.sketchCurves.sketchArcs.addByThreePoints(S(th - 30, r, cx, cy), S(th, r, cx, cy), S(th + 30, r, cx, cy)))
    E = []
    for arc, (th, cx, cy) in zip(arcs, centres):
        pa, pb = arc.startSketchPoint, arc.endSketchPoint
        target = S(th + 30, r, cx, cy)
        E.append((pa, pb) if pb.geometry.distanceTo(target) < pa.geometry.distanceTo(target) else (pb, pa))
    for k in range(6):
        sk.sketchCurves.sketchLines.addByTwoPoints(E[k][1], E[(k + 1) % 6][0])


def regenerate(design, progress=None, new_params=None):
    """Redessine les alveoles des 3 faces en une seule passe de recalcul.
    new_params : {nom: expression} appliques timeline remontee (pas de recalcul inutile).
    Renvoie un resume texte."""
    root = design.rootComponent
    um = design.unitsManager
    ev = lambda e: um.evaluateExpression(e, 'cm')
    evu = lambda e: um.evaluateExpression(e, '')
    for n in ('hex_d', 'hex_gap', 'r_hex', 'hex_var', 'hex_bruit', 'graine'):
        if not design.userParameters.itemByName(n):
            raise RuntimeError("Ce design n'est pas une boite a toploaders a alveoles variables (parametre %s absent)." % n)

    timeline = design.timeline
    timeline.moveToEnd()
    # references prises a l'etat final (apres un retour arriere, les elements suivants sont masques)
    refs = {}
    for name, *_ in FACES:
        sk_old = root.sketches.itemByName(name + '_hex')
        cut_old = root.features.extrudeFeatures.itemByName(name + '_alveoles')
        if sk_old is None or cut_old is None:
            raise RuntimeError('Elements %s_hex / %s_alveoles introuvables dans la timeline.' % (name, name))
        refs[name] = (sk_old, cut_old)
    # on remonte avant la premiere esquisse d'alveoles, puis on applique les nouveaux parametres :
    # Fusion ne recalcule que le debut de la timeline (rapide)
    first = min(refs.values(), key=lambda r: r[0].timelineObject.index)[0]
    first.timelineObject.rollTo(True)
    if new_params:
        for n, e in new_params.items():
            design.userParameters.itemByName(n).expression = e

    bruit = make_noise(evu('graine'), ev('hex_bruit'))
    hd, rh, var = ev('hex_d'), ev('r_hex'), evu('hex_var')
    pv = hd + ev('hex_gap')
    ph = pv * math.sqrt(3) / 2
    hw = hd * 2 / math.sqrt(3)

    # liste des alveoles par face (calcul avant de toucher au modele)
    plans = []
    total = 0
    for name, plane_name, hdir, vdir, oz, W, H, C in FACES:
        Wv, Hv, Cv = ev(W), ev(H), ev(C)
        o = (0, 0, ev(oz) if oz else 0)
        T, Sv = Wv / 2 + hw / 2, Hv / 2 + hd / 2
        nh, nv = int(T / ph) + 2, int(Sv / pv) + 2
        cells = []
        for j in range(-nh, nh + 1):
            h = j * ph
            if abs(h) >= T:
                continue
            off = pv / 2 if j % 2 else 0.0
            for i in range(-nv, nv + 1):
                v = Cv + off + i * pv
                if abs(v - Cv) < Sv:
                    cells.append((h, v))
        plans.append((name, plane_name, hdir, vdir, o, cells))
        total += len(cells)

    if progress:
        progress.maximumValue = total
    done = 0
    out = []
    try:
        # faces dans l'ordre de la timeline : le marqueur ne fait qu'avancer, les anciennes coupes
        # sont supprimees avant d'etre recalculees -> une seule passe de recalcul au total
        order = sorted(plans, key=lambda p: refs[p[0]][0].timelineObject.index)
        for name, plane_name, hdir, vdir, o, cells in order:
            sk_old, cut_old = refs[name]
            sk_old.timelineObject.rollTo(True)  # marqueur juste avant l'ancienne esquisse
            blocs = []
            i = 0
            while True:
                f = root.features.extrudeFeatures.itemByName('%s_bloc%d' % (name, i))
                if f is None:
                    break
                blocs.append(f.bodies.item(0))
                i += 1
            cut_old.deleteMe()
            sk_old.deleteMe()
            if plane_name == 'XZ':
                plane = root.xZConstructionPlane
            elif plane_name == 'YZ':
                plane = root.yZConstructionPlane
            else:
                plane = root.constructionPlanes.itemByName(plane_name)
            sk = root.sketches.add(plane)
            sk.name = name + '_hex'
            fr = Frame(sk, hdir, vdir, o)
            sk.isComputeDeferred = True
            for (h, v) in cells:
                d = hd * (1 - var * bruit(fr.m(h, v)))
                rounded_hex(fr, h, v, d, min(rh, d * 0.25))
                done += 1
                if progress and done % 25 == 0:
                    if progress.wasCancelled:
                        raise RuntimeError('Annule par l\'utilisateur.')
                    progress.progressValue = done
                    adsk.doEvents()
            sk.isComputeDeferred = False
            profs = adsk.core.ObjectCollection.create()
            for k in range(sk.profiles.count):
                profs.add(sk.profiles.item(k))
            ei = root.features.extrudeFeatures.createInput(profs, adsk.fusion.FeatureOperations.CutFeatureOperation)
            ei.setSymmetricExtent(adsk.core.ValueInput.createByString('2 * ref_k'), True)
            ei.participantBodies = blocs
            cut = root.features.extrudeFeatures.add(ei)
            cut.name = name + '_alveoles'
            out.append('%s : %d alveoles' % (name, len(cells)))
    finally:
        timeline.moveToEnd()
    bad = [timeline.item(i).name for i in range(timeline.count)
           if timeline.item(i).healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState]
    if bad:
        out.append('ATTENTION, elements en erreur : ' + ', '.join(bad))
    return '\n'.join(out)
