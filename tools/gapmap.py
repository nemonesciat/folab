"""gapmap.py OUT [--build DIR] [--north Y]: where Waikiki's walked ways have nothing on them. Every road piece,
ridge-trail cairn and shore point of a built Waikiki.esp, measured to the nearest place worth stopping at (map marker,
door into somewhere, a person); finds (containers) counted apart. Writes OUT/gaps.png and OUT/gaps.json; with --north,
the json also counts the way points north of that y (the land grown over the Ko'olau: 102400). Needs PIL (the
developer's Python). The picture is the built Pip-Boy map under DIR."""
import collections, json, math, os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'app'))
import tes4, dds, gamedata
from PIL import Image, ImageDraw, ImageFont

ARGS = sys.argv[1:]
OUT = ARGS[0]
BUILD = ARGS[ARGS.index('--build') + 1] if '--build' in ARGS else r'C:\Users\AMD RYZEN\Claude Code Projects\FOLab\packaging\out\FOLab\build'
NORTH = float(ARGS[ARGS.index('--north') + 1]) if '--north' in ARGS else None
MAP = os.path.join(BUILD, r'Waikiki assets\textures\interface\worldmap\folab_folabwaikiki.dds')
EDID_TAGS = {'STAT', 'CONT', 'DOOR', 'ACTI', 'NPC_', 'CREA', 'LVLN', 'LVLC', 'SCOL', 'FURN', 'MSTT', 'TACT', 'TERM', 'LIGH', 'MISC'}
ROAD_WORDS = ('WastelandRoadStraightLong', 'WastelandRoadEndCap', 'FOLabRoadLong', 'FOLabRoadEnd')
CAIRN = 'NVDLC02RockCanyon13'
TRAILSIGN = 'NVDLC02signPostTall'
ANIMAL_WORDS = ('CaneToad', 'CoconutCrab', 'Mongoose', 'Sharklurk', 'Bird', 'Vespid', 'Gecko', 'Rat', 'Dog', 'Coyote', 'Cazador',
                'Lurk', 'Radscorp', 'Bighorn', 'Brahmin', 'Ant', 'Fly', 'Mantis', 'Deathclaw', 'Nightstalker', 'Roach', 'Mole')


def edids_of(path, idx, out):
    pf = tes4.PluginFile(path)
    for r, g in pf.walk():
        if r.tag in EDID_TAGS:
            e = tes4.zstr(pf.fields(r).get('EDID', b''))
            if e:
                out[(idx, r.formid & 0xFFFFFF)] = (r.tag, e)
    pf.close()


def main():
    os.makedirs(OUT, exist_ok=True)
    data = gamedata.find_data_dir()
    pf = tes4.PluginFile(os.path.join(BUILD, 'Waikiki.esp'))
    masters = pf.header['masters']
    names = {}
    for i, m in enumerate(masters):
        edids_of(os.path.join(data, m), i, names)
    me = len(masters)
    wrld = None; mnam = None; water = 0.0
    ways = {'road': [], 'trail': [], 'shore': []}
    stops = {'place': [], 'door': [], 'person': []}
    finds = []
    markers = []
    for r, g in pf.walk():
        if r.tag in EDID_TAGS:
            e = tes4.zstr(pf.fields(r).get('EDID', b''))
            if e:
                names[(me, r.formid & 0xFFFFFF)] = (r.tag, e)
            continue
        if r.tag == 'WRLD':
            f = pf.fields(r)
            if tes4.zstr(f.get('EDID', b'')) == 'FOLabWaikiki':
                wrld = r.formid
                mnam = struct.unpack('<iihhhh', f['MNAM'][:16])
                water = struct.unpack('<f', f['DNAM'][4:8])[0]      # (DNAM: default land, then default water)
                print('world water', water)
            continue
        if wrld is None or not any(x[0] == 1 and x[1] == wrld for x in g):
            continue
        if r.tag == 'LAND':
            f = pf.fields(r)
            if 'VHGT' not in f:
                continue
            cell = [x for x in g if x[0] == 9]       # the cell's children group label is the CELL's id; position from XCLC needed
            continue
        if r.tag not in ('REFR', 'ACHR', 'ACRE') or r.flags & 0x20:
            continue
        f = pf.fields(r)
        if 'DATA' not in f or 'NAME' not in f:
            continue
        x, y, z = struct.unpack_from('<3f', f['DATA'], 0)
        if z < -20000 or (r.flags & 0x800):            # sunk, or initially disabled
            continue
        b = struct.unpack('<I', f['NAME'][:4])[0]
        tag, e = names.get((b >> 24, b & 0xFFFFFF), ('?', ''))
        if r.tag == 'REFR':
            if 'XMRK' in f:
                n = tes4.zstr(f.get('FULL', b''))
                stops['place'].append((x, y)); markers.append((n, x, y))
            elif 'XTEL' in f:
                stops['door'].append((x, y))
            elif any(e.startswith(w) for w in ROAD_WORDS):
                ways['road'].append((x, y))
            elif e in (CAIRN, TRAILSIGN):
                ways['trail'].append((x, y))
            elif tag == 'CONT':
                finds.append((x, y))
        else:
            if tag in ('NPC_', 'LVLN') and not any(w.lower() in e.lower() for w in ANIMAL_WORDS):
                stops['person'].append((x, y))
    pf.close()
    # shore: from the land, a cell at a time (cell position from its CELL record's XCLC)
    pf = tes4.PluginFile(os.path.join(BUILD, 'Waikiki.esp'))
    cellxy = {}
    for r, g in pf.walk():
        if r.tag == 'CELL' and any(x[0] == 1 and x[1] == wrld for x in g):
            f = pf.fields(r)
            if 'XCLC' in f:
                wl = struct.unpack('<f', f['XCLW'][:4])[0] if 'XCLW' in f else water
                if wl > 1e30 or wl < -100000:
                    wl = water
                cellxy[r.formid] = struct.unpack_from('<ii', f['XCLC'], 0) + (wl,)
        elif r.tag == 'LAND' and any(x[0] == 1 and x[1] == wrld for x in g):
            owner = [x[1] for x in g if x[0] == 6]
            if not owner or owner[-1] not in cellxy:
                continue
            cx, cy, wl = cellxy[owner[-1]]
            if wl < water - 500:    # a cell kept dry (its water far under the land): no shore
                continue
            d = pf.fields(r).get('VHGT')
            if not d:
                continue
            off = struct.unpack('<f', d[:4])[0]
            H = [[0.0] * 33 for _ in range(33)]
            rs = off
            for j in range(33):
                h = rs
                for i in range(33):
                    v = d[4 + j * 33 + i]; v = v - 256 if v > 127 else v
                    h += v
                    if i == 0:
                        rs = h
                    H[j][i] = h * 8
            for j in range(0, 33, 4):
                for i in range(0, 33, 4):
                    up = H[j][i] > wl
                    near = [H[jj][ii] > wl for jj, ii in ((j, min(i + 4, 32)), (min(j + 4, 32), i), (j, max(i - 4, 0)), (max(j - 4, 0), i))]
                    if up and not all(near):
                        ways['shore'].append((cx * 4096 + i * 128, cy * 4096 + j * 128))
    pf.close()

    # nearest stop, on a hash grid
    STEP = 2048.0
    grid = collections.defaultdict(list)
    for kind, pts in stops.items():
        for p in pts:
            grid[(int(p[0] // STEP), int(p[1] // STEP))].append(p)
    fgrid = collections.defaultdict(list)
    for p in finds:
        fgrid[(int(p[0] // STEP), int(p[1] // STEP))].append(p)

    def nearest(gr, x, y, most=16384.0):
        gx, gy = int(x // STEP), int(y // STEP)
        best = most
        for ring in range(0, int(most // STEP) + 2):
            if ring * STEP - STEP > best:
                break
            for i in range(gx - ring, gx + ring + 1):
                for j in range(gy - ring, gy + ring + 1):
                    if max(abs(i - gx), abs(j - gy)) != ring:
                        continue
                    for px, py in gr.get((i, j), ()):
                        dd = math.hypot(px - x, py - y)
                        if dd < best:
                            best = dd
        return best

    pts = []
    for kind, ps in ways.items():
        # thin to one point per 512 units so dense pieces don't dominate
        seen = set()
        for x, y in ps:
            k = (int(x // 512), int(y // 512))
            if k in seen:
                continue
            seen.add(k)
            pts.append((kind, x, y, nearest(grid, x, y), nearest(fgrid, x, y)))

    # ----- picture -----
    S = 2048
    w, h, px = dds.decode(open(MAP, 'rb').read(), want=1024)[:3]
    base = Image.frombytes('RGBA', (w, h), bytes(px)).resize((S, S), Image.LANCZOS)
    base = Image.alpha_composite(base, Image.new('RGBA', base.size, (0, 0, 0, 120)))
    _, _, nwx, nwy, sex, sey = mnam
    n = sex - nwx + 1

    def to_px(x, y):
        return ((x / 4096.0 - nwx) / n * S, (nwy + 1 - y / 4096.0) / n * S)

    BANDS = [(2048, (70, 200, 90), 'something within 2 cells'), (4096, (240, 220, 60), '2-4 cells to anything'),
             (8192, (255, 140, 30), '4-8 cells to anything'), (1e9, (235, 50, 50), 'over 8 cells: empty')]
    BANDS = [(2048 * 1.0, (70, 200, 90), 'something within half a cell'), (4096, (240, 220, 60), 'half to 1 cell'),
             (8192, (255, 140, 30), '1 to 2 cells'), (1e9, (235, 50, 50), 'over 2 cells: empty')]

    def band(dd):
        for i, (lim, c, _) in enumerate(BANDS):
            if dd < lim:
                return i

    lay = Image.new('RGBA', base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for kind, x, y, dd, fd in sorted(pts, key=lambda p: p[3]):
        X, Y = to_px(x, y)
        c = BANDS[band(dd)][1]
        r = 4 if kind != 'trail' else 7
        if kind == 'shore':
            d.rectangle([X - 3, Y - 3, X + 3, Y + 3], fill=c + (200,))
        elif kind == 'trail':
            d.polygon([(X, Y - r), (X + r, Y + r), (X - r, Y + r)], fill=c + (255,), outline=(0, 0, 0))
        else:
            d.ellipse([X - r, Y - r, X + r, Y + r], fill=c + (230,))
    base = Image.alpha_composite(base, lay)
    d = ImageDraw.Draw(base)
    try:
        font = ImageFont.truetype('segoeui.ttf', 22); big = ImageFont.truetype('segoeuib.ttf', 32); fb = ImageFont.truetype('segoeuib.ttf', 21)
    except OSError:
        font = big = fb = ImageFont.load_default()

    # ----- stretches: empty way points joined when within 1,100 units -----
    empty = [p for p in pts if p[3] >= 8192]
    parent = list(range(len(empty)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    eg = collections.defaultdict(list)
    for i, p in enumerate(empty):
        eg[(int(p[1] // 1100), int(p[2] // 1100))].append(i)
    for i, p in enumerate(empty):
        gx, gy = int(p[1] // 1100), int(p[2] // 1100)
        for a in (-1, 0, 1):
            for b2 in (-1, 0, 1):
                for j in eg.get((gx + a, gy + b2), ()):
                    if math.hypot(empty[j][1] - p[1], empty[j][2] - p[2]) <= 1100:
                        parent[find(i)] = find(j)
    groups = collections.defaultdict(list)
    for i in range(len(empty)):
        groups[find(i)].append(empty[i])

    def where(x, y):
        best = min(markers, key=lambda m: math.hypot(m[1] - x, m[2] - y))
        dist = math.hypot(best[1] - x, best[2] - y)
        ang = math.degrees(math.atan2(y - best[2], x - best[1]))
        comp = ['E', 'NE', 'N', 'NW', 'W', 'SW', 'S', 'SE'][int(((ang + 22.5) % 360) // 45)]
        return '%.1f cells %s of %s' % (dist / 4096, comp, best[0] or '(unnamed marker)'), best[0]

    stretches = []
    for gpts in groups.values():
        if len(gpts) < 4:
            continue
        xs = [p[1] for p in gpts]; ys = [p[2] for p in gpts]
        cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
        span = max(math.hypot(a[1] - b2[1], a[2] - b2[2]) for a in gpts[:200] for b2 in gpts[:200])
        kinds = collections.Counter(p[0] for p in gpts)
        txt, near = where(cx, cy)
        stretches.append({'cell': [int(cx // 4096), int(cy // 4096)], 'x': round(cx), 'y': round(cy), 'points': len(gpts),
                          'across_cells': round(span / 4096, 1), 'kind': kinds.most_common(1)[0][0], 'kinds': dict(kinds),
                          'finds_near': sum(1 for p in gpts if p[4] < 2048), 'where': txt,
                          'worst_cells_to_anything': round(max(p[3] for p in gpts) / 4096, 1)})
    stretches.sort(key=lambda s: -s['points'])
    for i, s in enumerate(stretches[:20]):
        X, Y = to_px(s['x'], s['y'])
        d.ellipse([X - 17, Y - 17, X + 17, Y + 17], fill=(0, 0, 0), outline=(255, 255, 255), width=3)
        t = str(i + 1)
        d.text((X - (6 if i < 9 else 12), Y - 15), t, font=fb, fill=(255, 255, 255))
    # legend, upper right over the sea
    L, y = S - 640, 230
    d.rectangle([L - 16, y - 10, L + 600, y + 40 + 40 * 8], fill=(0, 0, 0, 190))
    d.text((L, y), 'How far to the nearest stop', font=big, fill=(255, 255, 255)); y += 50
    d.text((L, y), 'stop = map marker, door in, or a person', font=font, fill=(200, 200, 200)); y += 40
    for lim, c, label in BANDS:
        d.ellipse([L + 4, y + 6, L + 26, y + 28], fill=c); d.text((L + 40, y), label, font=font, fill=(255, 255, 255)); y += 36
    d.ellipse([L + 4, y + 6, L + 26, y + 28], fill=c); d.text((L + 40, y), 'dots: roads   squares: shore', font=font, fill=(255, 255, 255)); y += 36
    d.polygon([(L + 15, y + 4), (L + 27, y + 28), (L + 3, y + 28)], fill=(255, 255, 255)); d.text((L + 40, y), 'triangles: ridge trail cairns', font=font, fill=(255, 255, 255)); y += 36
    d.ellipse([L + 2, y + 2, L + 30, y + 30], fill=(0, 0, 0), outline=(255, 255, 255), width=3); d.text((L + 40, y), 'numbered: biggest empty stretches', font=font, fill=(255, 255, 255))
    base.convert('RGB').save(os.path.join(OUT, 'gaps.png'))

    # ----- numbers -----
    tot = collections.Counter(); bad = collections.Counter()
    for kind, x, y, dd, fd in pts:
        tot[kind] += 1
        if dd >= 8192:
            bad[kind] += 1
    summary = {'stops': {k: len(v) for k, v in stops.items()}, 'finds': len(finds),
               'way_points': dict(tot), 'empty_over_2_cells': dict(bad),
               'share_empty': {k: round(bad[k] / tot[k], 3) for k in tot},
               'stretches': stretches[:20]}
    if NORTH is not None:
        nt, nb, bands = collections.Counter(), collections.Counter(), collections.Counter()
        for kind, x, y, dd, fd in pts:
            if y >= NORTH:
                nt[kind] += 1
                bands[BANDS[band(dd)][2]] += 1
                if dd >= 8192:
                    nb[kind] += 1
        summary['north'] = {'from_y': NORTH, 'way_points': dict(nt), 'empty_over_2_cells': dict(nb), 'bands': dict(bands),
                            'share_green': round(bands[BANDS[0][2]] / max(1, sum(bands.values())), 3)}
    json.dump(summary, open(os.path.join(OUT, 'gaps.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in summary.items() if k != 'stretches'}, ensure_ascii=False))
    for i, s in enumerate(stretches[:20]):
        print(i + 1, s['kind'], s['points'], 'pts', s['across_cells'], 'cells', s['cell'], s['where'], s['kinds'], 'finds', s['finds_near'])


main()
