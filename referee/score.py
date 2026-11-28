#!/usr/bin/env python3
"""Apply referee/VETTING.md to the main agent's top-50 list.

Usage: python3 -I referee/score.py results/top50.csv referee/data > out.md
Inputs in referee/data/ were fetched from the ARI Heidelberg Gaia DR3 TAP mirror
(queries listed in referee/REVIEW.md). Stdlib only.
"""
import csv, math, sys

TOP, D = sys.argv[1], sys.argv[2]
rows = lambda p: list(csv.DictReader(open(p)))
by_id = lambda p: {r['source_id']: r for r in rows(p)}
top, nss, gs, ap = rows(TOP), by_id(D + '/nss.csv'), by_id(D + '/gs.csv'), by_id(D + '/ap.csv')
bm = {r['source_id']: r for r in rows(D + '/bm.csv')
      if r['m1_ref'] == 'IsocLum' and r['combination_method'] in ('Orbital+M1', 'AstroSpectroSB1+M1')}

TH = 2.4  # BH threshold, Shahaf+2023 §6.1
FAILABLE = {'1b', '1g', '1h', '2c', '3a', '3b', '3c', '4b', '4d', '5a', '5b', '6a'}
# VETTING.md §8. Only dynamical / follow-up verdicts; 6588211521163024640 ("raises suspicions") is info.
KNOWN = {
    '4373465352415301632': ('confirmed', 'Gaia BH1, RV-confirmed (El-Badry+2023a)'),
    '5870569352746779008': ('confirmed', 'Gaia BH2, confirmed (El-Badry+2023b)'),
    '6281177228434199296': ('refuted', 'refuted by RV follow-up (El-Badry+2023a App. E; Shahaf+2023 Table 2)'),
    '3509370326763016704': ('refuted', 'refuted by El-Badry RV follow-up (Shahaf+2023 §4.3)'),
    '6802561484797464832': ('refuted', 'refuted by El-Badry RV follow-up (Shahaf+2023 §4.3)'),
    '3640889032890567040': ('refuted', 'ruled out: low rv_amplitude_robust, implausible mass (El-Badry+2023a App. E)'),
    '3664684869697065984': ('refuted', 'ruled out by APOGEE RVs (El-Badry+2023a App. E)'),
    '4467000291193143808': ('refuted', 'P = 1647 d, implausible mass, poor GoF: not credible (El-Badry+2023a App. E)'),
    '6328149636482597888': ('refuted', 'orbit real but metal-poor primary, M2 ≈ 2.2 M☉: "A BH seems unlikely" (El-Badry+2023a §9.3)'),
}
INFO = {
    '6588211521163024640': 'Shahaf+2023 §6.1: P ≈ 943 d with exceptionally high e "raises suspicions"',
    '3263804373319076480': 'Shahaf+2023 Table 2 class-III BH candidate (M2 ≈ 2.75); follow-up outcome unknown to referee',
    '6601396177408279040': 'Shahaf+2023 Table 2 class-III BH candidate (M2 ≈ 2.57); follow-up outcome unknown to referee',
}


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def m2_dark(fm, m1):
    """Solve M2^3/(M1+M2)^2 = fM (monotonic in M2) by bisection."""
    if fm <= 0:
        return 0.0
    lo, hi = 0.0, 1e7
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if mid ** 3 / (m1 + mid) ** 2 < fm else (lo, mid)
    return lo


def nearest_alias(P):
    """Holl+2023b Eq. 3: 365.25/P = 5.8 m + n, m >= 0 ('continuing beyond' 4; we stop at 8), n in [-3, 5]."""
    return min((abs(P - 365.25 / nu) / (365.25 / nu), m, n, 365.25 / nu)
               for m in range(9) for n in range(-3, 6) if (nu := 5.8 * m + n) > 0)


def f_excess(x):  # Riello+2021 Eq. 6, Table 2
    if x < 0.5:
        return 1.154360 + 0.033772 * x + 0.032277 * x * x
    if x < 4.0:
        return 1.162004 + 0.011464 * x + 0.049255 * x * x - 0.005879 * x ** 3
    return 1.057572 + 0.140537 * x


def score(t):
    sid = t['source_id']
    o, g, a = nss[sid], gs[sid], ap.get(sid, {})
    c = []
    add = lambda k, r, s='': c.append((k, r, s))

    typ = o['nss_solution_type']
    P, e, se = num(o['period']), num(o['eccentricity']), num(o['eccentricity_error'])
    A, B, F, G_ = (num(o[k + '_thiele_innes']) for k in 'abfg')
    sA, sB, sF, sG = (num(o[k + '_thiele_innes_error']) for k in 'abfg')
    u, v = (A * A + B * B + F * F + G_ * G_) / 2, A * G_ - B * F
    a0 = math.sqrt(u + math.sqrt(u * u - v * v))
    plx, splx = num(o['parallax']), num(o['parallax_error'])
    poe = plx / splx
    s, gof, Gmag = num(o['significance']), num(o['goodness_of_fit']), num(g['phot_g_mean_mag'])
    fM = (a0 / plx) ** 3 / (P / 365.25) ** 2
    ffe = num(t['f_frac_err'])

    # Cross-check against the main agent's columns (independent fetch).
    for k, mine in (('period_d', P), ('parallax', plx), ('a0_mas', a0), ('f_Msun', fM)):
        if abs(num(t[k]) - mine) > 1e-6 * abs(mine):
            add('xcheck', 'INFO', f'{k} differs: main {t[k]} vs referee {mine:.6g}')

    # M1: binary_masses IsocLum, else FLAME [REFEREE CHOICE], else none.
    if sid in bm:
        m1, m1src = num(bm[sid]['m1']), 'binary_masses (IsocLum)'
    elif num(a.get('mass_flame')):
        m1, m1src = num(a['mass_flame']), 'FLAME mass_flame [REFEREE CHOICE]'
    else:
        m1, m1src = None, 'none'
    M2 = m2_dark(fM, m1) if m1 else None

    # ---- F1 spurious solution
    add('1a', 'PASS' if typ in ('Orbital', 'AstroSpectroSB1') else 'FLAG', typ)
    bad = []
    if not s > max(5, 158 / math.sqrt(P)):
        bad.append(f's={s:.1f} ≤ max(5,158/√P)={max(5, 158 / math.sqrt(P)):.1f}')
    if not poe > 20000 / P:
        bad.append(f'ϖ/σϖ={poe:.1f} ≤ 20000/P={20000 / P:.0f}')
    lim = 0.079 * math.log(P) - 0.244
    if se is None:
        bad.append('σe missing')
    elif not se < lim:
        bad.append(f'σe={se:.3f} ≥ {lim:.3f}')
    add('1b', 'FAIL' if bad else 'PASS', '; '.join(bad))
    thr = 5 if Gmag >= 13 else 10
    add('1c', 'FLAG' if gof > thr else 'PASS', f'GoF={gof:.2f} (limit {thr} at G={Gmag:.1f})')
    ti = sum((sx / x) ** 2 for sx, x in ((sA, A), (sB, B), (sF, F), (sG, G_)))
    add('1d', 'FLAG' if ti > 36 else 'PASS', f'Σ(σ/X)²={ti:.1f}')
    d, m, n, pa = nearest_alias(P)
    add('1e', 'FLAG' if d < 0.02 else 'PASS', f'P={P:.2f} d is {100 * d:.1f}% from scan-law {pa:.1f} d (m={m}, n={n})')
    add('1f', 'FLAG' if P < 100 else 'PASS', f'P={P:.1f} d')
    rvamp = num(g['rv_amplitude_robust'])
    if rvamp is None:
        add('1g', 'N/A', 'no rv_amplitude_robust')
    else:
        sini = math.sqrt(max(0.0, 1 - (v / a0 ** 2) ** 2))
        K = 2 * math.pi * (a0 / plx) * sini / ((P / 365.25) * math.sqrt(1 - e * e)) * 4.74047
        add('1g', 'FAIL' if rvamp < 0.5 * 2 * K else 'PASS', f'rv_amplitude_robust={rvamp:.1f} vs predicted 2K1={2 * K:.1f} km/s (e={e:.2f})')
    big = M2 if M2 is not None else fM
    add('1h', 'FAIL' if big > 100 else 'PASS', f'{"M2" if M2 is not None else "fM"}={big:.3g} M☉')
    if typ == 'AstroSpectroSB1':
        add('1i', 'INFO', 'AstroSpectroSB1: positive evidence')

    # ---- F2 period
    add('2a', 'FLAG' if abs(P - 365.25) / 365.25 < 0.15 else 'PASS', f'P={P:.0f} d')
    add('2b', 'FLAG' if P > 1000 else 'PASS', f'P={P:.0f} d')
    if P > 1500:
        add('2c', 'PASS' if typ == 'AstroSpectroSB1' else 'FAIL', f'P={P:.0f} d > 1500, {typ}')

    # ---- F3 blending
    mp, gh = num(g['ipd_frac_multi_peak']), num(g['ipd_gof_harmonic_amplitude'])
    add('3a', 'PASS' if mp <= 2 and gh < 0.1 else 'FAIL', f'ipd_frac_multi_peak={mp:.0f}, ipd_gof_harmonic_amplitude={gh:.3f}')
    vp = num(g['visibility_periods_used'])
    add('3b', 'PASS' if vp > 12 else 'FAIL', f'visibility_periods_used={vp:.0f}')
    C, x = num(g['phot_bp_rp_excess_factor']), num(g['bp_rp'])
    if C is None or x is None:
        add('3c', 'NO-DATA', 'no BP/RP')
    else:
        cs, sig = C - f_excess(x), 0.0059898 + 8.817481e-12 * Gmag ** 7.618399
        add('3c', 'FAIL' if abs(cs) >= 1.645 * sig else 'PASS', f'C*={cs:+.3f}, 1.645σC*={1.645 * sig:.3f} ({abs(cs) / sig:.1f}σ)')
    add('3d', 'FLAG' if g['duplicated_source'] in ('1', 'true', 'True') else 'PASS', f'duplicated_source={g["duplicated_source"]}')
    ow = num(g['ipd_frac_odd_win'])
    add('3e', 'FLAG' if ow > 10 else 'PASS', f'ipd_frac_odd_win={ow:.0f}%')
    add('3f', 'NO-DATA', 'not applied: no main-sequence locus from an opened paper')
    nb = sum(num(g[k]) or 0 for k in ('phot_bp_n_blended_transits', 'phot_rp_n_blended_transits'))
    no = sum(num(g[k]) or 0 for k in ('phot_bp_n_obs', 'phot_rp_n_obs'))
    add('3g', 'INFO', f'BP+RP blended transits {nb:.0f}/{no:.0f}')

    # ---- F4 luminous companion
    logg = num(g['logg_gspphot'])
    if m1 is None:
        add('4a', 'NO-DATA', 'no M1')
        add('4b', 'NO-DATA', 'no M1')
    else:
        q = M2 / m1
        add('4a', 'FLAG' if q < 1 else 'PASS', f'q={q:.2f}')
        Aamrf = (fM / m1) ** (1 / 3)
        add('4b', 'PASS' if Aamrf >= 0.9 else 'NO-DATA',
            f'A={Aamrf:.2f}' + ('' if Aamrf >= 0.9 else ' < 0.9: cannot place vs A_tr without the lookup table'))
    if sid in bm:
        add('4c', 'PASS', f'binary_masses {bm[sid]["combination_method"]}, IsocLum')
    elif logg is not None and logg < 3.5:
        add('4c', 'FLAG', f'logg_gspphot={logg:.2f} < 3.5: giant/subgiant, M1 unreliable')
    else:
        add('4c', 'NO-DATA', f'no binary_masses row (logg_gspphot={logg})')
    if m1 and m1 > 5:
        add('4d', 'PASS' if Aamrf > 0.6 else 'FAIL', f'M1={m1:.1f}, A={Aamrf:.2f}')
    if m1 is None:
        add('4e', 'NO-DATA', 'no M1')
    else:
        m2lo = m2_dark(fM, 0.65 * m1)
        add('4e', 'FLAG' if m2lo < TH else 'PASS', f'M1×0.65 → M2={m2lo:.2f}')

    # ---- F5 parallax
    add('5a', 'FAIL' if plx <= 0 else 'PASS', f'ϖ={plx:.3f}')
    add('5b', 'FAIL' if poe < 20000 / P else 'PASS', f'ϖ/σϖ={poe:.1f} vs 20000/P={20000 / P:.0f}')
    add('5c', 'FLAG' if poe < 20 else 'PASS', f'ϖ/σϖ={poe:.1f}')
    pg = num(g['parallax'])
    if pg is None:
        add('5d', 'NO-DATA', 'no gaia_source parallax')
    else:
        dd = abs(plx - pg) / plx
        add('5d', 'FLAG' if dd > 0.05 else 'PASS', f'NSS ϖ={plx:.3f} vs single-star {pg:.3f} ({100 * dd:.0f}%)')

    def m2_at(fm):  # M2 for a perturbed fM; fM >= TH already implies M2 >= TH
        if fm >= TH:
            return fm, 'PASS'
        if m1 is None:
            return None, 'NO-DATA'
        mm = m2_dark(fm, m1)
        return mm, 'PASS' if mm >= TH else None

    for k, fm, lab in (('5e', fM * (1 - 6 * ffe), 'σ×3, fM−2σ'), ('5f', fM * (plx / (plx + 0.017)) ** 3, 'ϖ+17 µas'),
                       ('6b', fM * (1 - 2 * ffe), 'fM−2σ')):
        mm, r = m2_at(fm)
        add(k, r or 'FLAG', f'{lab}: fM={fm:.2f}' + (f', M2={mm:.2f}' if mm is not None and fm < TH else ''))

    # ---- F6 BH mass
    if fM >= TH:
        add('6a', 'PASS', f'fM={fM:.2f} ≥ 2.4 so M2 ≥ 2.4 for any M1')
    elif M2 is None:
        add('6a', 'NO-DATA', f'fM={fM:.2f} < 2.4 and no M1 (needs M1 ≥ {math.sqrt(TH ** 3 / fM) - TH:.2f} for M2 ≥ 2.4)')
    else:
        add('6a', 'PASS' if M2 >= TH else 'FAIL', f'M2={M2:.2f} (M1={m1:.2f})')

    # ---- verdict (VETTING.md §1)
    fails = [x for x in c if x[1] == 'FAIL']
    flags = [x for x in c if x[1] == 'FLAG']
    modes = sorted({'F' + x[0][0] for x in flags})
    nd = [x for x in c if x[1] == 'NO-DATA' and x[0] in FAILABLE]
    verdict = 'fail' if fails or len(modes) >= 2 else 'unsure' if modes or nd else 'pass'
    rule = verdict
    if sid in KNOWN:
        kind, why = KNOWN[sid]
        if kind == 'refuted':
            verdict = 'fail'
        elif kind == 'confirmed' and not fails:
            verdict = 'pass'
        rule += f' → {verdict} (published: {why})'
    return dict(t=t, typ=typ, P=P, fM=fM, m1=m1, m1src=m1src, M2=M2, checks=c, fails=fails, flags=flags,
                modes=modes, nd=nd, checklist=rule.split(' ')[0], verdict=verdict, known=KNOWN.get(sid), info=INFO.get(sid))


res = [score(t) for t in top]

print('| # | source_id | type | P [d] | fM [M☉] | M1 [M☉] | M2 [M☉] | verdict | checklist alone |')
print('|---|---|---|---|---|---|---|---|---|')
for r in res:
    t = r['t']
    print(f"| {t['rank']} | {t['source_id']} | {r['typ']} | {r['P']:.1f} | {r['fM']:.3g} | "
          f"{'%.2f' % r['m1'] if r['m1'] else '—'} | {'%.3g' % r['M2'] if r['M2'] else '—'} | **{r['verdict']}** | {r['checklist']} |")
print()
for r in res:
    t = r['t']
    print(f"### {t['rank']}. {t['source_id']} — **{r['verdict']}**\n")
    if r['known']:
        print(f"- Published verdict: {r['known'][1]}.")
    if r['info']:
        print(f"- Literature note: {r['info']}.")
    print(f"- M1 source: {r['m1src']}.")
    for lab, xs in (('FAIL', r['fails']), ('FLAG', r['flags']), ('NO-DATA (fail-capable)', r['nd'])):
        if xs:
            print(f"- {lab}: " + '; '.join(f"{k} ({s})" for k, _, s in xs) + '.')
    if r['flags']:
        print(f"- Failure modes flagged: {', '.join(r['modes'])}.")
    for k, res_, s in r['checks']:
        if k in ('1i', 'xcheck'):
            print(f"- {'Note' if k == '1i' else 'Cross-check'}: {s}.")
    print()

print('Counts:', {v: sum(r['verdict'] == v for r in res) for v in ('pass', 'unsure', 'fail')},
      '| checklist alone:', {v: sum(r['checklist'] == v for r in res) for v in ('pass', 'unsure', 'fail')}, file=sys.stderr)
