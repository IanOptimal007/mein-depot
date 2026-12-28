#!/usr/bin/env python3
"""Mitteilungen aufs Handy fuer "Mein Tal".
  python3 werkzeug/melden.py sammeln            neue Anmeldungen abholen (verschluesselt, braucht keinen Schluessel)
  MEINTAL_KEY=... python3 werkzeug/melden.py morgen [--probe]    entscheidet, ob es heute etwas zu melden gibt, und schickt es
  MEINTAL_KEY=... python3 werkzeug/melden.py test "Titel" "Text" schickt eine Probe an alle Geraete
Braucht: pip install --break-system-packages pywebpush cryptography requests
Die Anmeldungen in mitteilungen/geraete.json sind verschluesselt. Lesen und senden kann nur, wer den Schluessel hat. Der gehoert NIE ins Repository."""
import base64, datetime as dt, hashlib, json, os, re, sys
from zoneinfo import ZoneInfo
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); M = os.path.join(W, 'mitteilungen')
KANAELE = [x + '/meintal-post-7c19e2f4b8a6' for x in ('https://ntfy.adminforge.de', 'https://ntfy.hostux.net')]; SEITE = 'https://ianoptimal007.github.io/mein-depot/'; ORDNUNG = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551
b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b'=').decode()
un = lambda s: base64.urlsafe_b64decode(s + '=' * (-len(s) % 4))
kdf = lambda k, info: HKDF(hashes.SHA256(), 32, b'mein-tal', info).derive(k)
def schluessel(zweck):
    s = os.environ.get('MEINTAL_KEY', '').strip()
    if not s: sys.exit('MEINTAL_KEY fehlt')
    return ec.derive_private_key(int.from_bytes(kdf(un(s), zweck), 'big') % (ORDNUNG - 1) + 1, ec.SECP256R1())
punkt = lambda k: k.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
def lies(n, sonst):
    try: return json.load(open(os.path.join(M, n), encoding='utf-8'))
    except FileNotFoundError: return sonst
def schreib(n, d): json.dump(d, open(os.path.join(M, n), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
def sammeln():
    import requests
    g = lies('geraete.json', []); da = {x['id'] for x in g}; neu = 0
    zeilen, gut = [], 0
    for kanal in KANAELE:
        try: r = requests.get(kanal + '/json?poll=1&since=12h', timeout=30); r.raise_for_status(); zeilen += r.text.splitlines(); gut += 1
        except requests.RequestException as e: print('Abgabestelle nicht erreichbar:', kanal.split('/')[2], type(e).__name__)
    if not gut: sys.exit('Keine Abgabestelle erreichbar')
    for z in zeilen:
        try: x = json.loads(json.loads(z).get('message') or '{}')
        except ValueError: continue
        if not (isinstance(x, dict) and re.fullmatch(r'[0-9a-f]{64}', str(x.get('id'))) and all(re.fullmatch(r'[\w-]{10,3000}', str(x.get(f))) for f in ('k', 'n', 'c'))): continue
        if x['id'] in da: continue
        g.append({f: x[f] for f in ('id', 'k', 'n', 'c')}); da.add(x['id']); neu += 1
    g = g[-12:]
    if neu: schreib('geraete.json', g)
    print(f'{neu} neue Anmeldungen, {len(g)} Geraete'); return g
def oeffne(x, box):
    p = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), un(x['k'])); s = json.loads(AESGCM(kdf(box.exchange(ec.ECDH(), p), b'geraet')).decrypt(un(x['n']), un(x['c']), None))
    if not re.match(r'https://([\w-]+\.)*(push\.apple\.com|googleapis\.com|mozilla\.com|windows\.com)/', s['endpoint']): raise ValueError('unbekannter Push-Dienst')
    if hashlib.sha256(s['endpoint'].encode()).hexdigest() != x['id']: raise ValueError('id passt nicht')
    return s
def schick(titel, text, ziel):
    from pywebpush import webpush, WebPushException
    from py_vapid import Vapid02
    g = lies('geraete.json', []); box = schluessel(b'box'); v = Vapid02(); v._private_key = schluessel(b'vapid'); v._public_key = v._private_key.public_key(); weg, ok = [], 0
    daten = json.dumps({'web_push': 8030, 'notification': {'title': titel, 'body': text, 'lang': 'de', 'navigate': SEITE + ziel, 'icon': SEITE + 'icon-192.png', 'tag': 'mein-tal', 'silent': False}, 'app_badge': '1'}, ensure_ascii=False)
    for x in g:
        try: s = oeffne(x, box)
        except Exception as e: print('uebersprungen:', type(e).__name__); weg.append(x['id']); continue
        try: webpush(s, daten, vapid_private_key=v, vapid_claims={'sub': 'mailto:IanOptimal007@users.noreply.github.com'}, ttl=43200, headers={'Urgency': 'normal'}, timeout=30); ok += 1
        except WebPushException as e:
            c = getattr(e.response, 'status_code', None); print('Fehler', c, (getattr(e.response, 'text', '') or '')[:160])
            if c in (404, 410) or 'BadWebPushToken' in (getattr(e.response, 'text', '') or ''): weg.append(x['id'])       # Mitteilungen wurden ausgeschaltet
    if weg: schreib('geraete.json', [x for x in g if x['id'] not in weg])
    print(f'geschickt an {ok} von {len(g)}'); return ok
# Die Titel sagen schlicht, worum es geht. Keine Bilder wie "Licht" oder "Tal", "Mein Tal" steht auf dem Handy von selbst dabei (Wunsch von Ian)
BEI = {'a-nvidia': 'bei Nvidia', 'a-world': 'zum MSCI World', 'a-sp500': 'zum S&P 500', 'a-dax': 'zum DAX', 'a-multi': 'zum Multi-Asset', 'a-dividende': 'zum Dividenden-ETF', 'a-overnight': 'zum Overnight Return',
       'b-gold': 'zu Gold', 'b-silber': 'zu Silber', 'b-oel': 'zum Öl', 'b-zinsen': 'zu den Zinsen', 'b-preise': 'zu den Preisen', 'b-rechenzentren': 'zu den Rechenzentren'}
def neues(n):
    if n.get('thema'): return 'Neues ' + BEI.get(n['thema'], 'zum Beobachten')
    w = n.get('wirkung'); fuer = w[0]['fuer'] if isinstance(w, list) and w else []      # die am staerksten betroffenen Anlagen stehen zuerst
    return 'Neues ' + (BEI.get(fuer[0], 'zu deinen Anlagen') if len(fuer) == 1 else 'zu deinen ETFs' if fuer and 'a-nvidia' not in fuer else 'zu deinen Anlagen')
MONATE = 'Januar Februar März April Mai Juni Juli August September Oktober November Dezember'.split()
def wichtiges(d, heute):
    """Stufe "wichtig" im Tagesstatus der letzten Aktualisierung. Gleich lange gueltig wie in app.js (frisch). Neuer Titel = neue Nachricht"""
    s = d['heute'].get('status') or {}; tag = lambda x: (dt.date.fromisoformat(x) - heute).days; alter = -tag(d['stand'])
    if s.get('stufe') != 'wichtig' or s.get('vom') != d['stand'] or not (0 <= alter <= 1 or (alter == 2 and heute.weekday() == 6)): return None
    satz = lambda x: x if x[-1] in '.!?' else x + '.'
    n = next((x for x in d['nachrichten'] + (d.get('beobachtet') or []) if x['id'] == s.get('ziel')), None); t = next((x for x in d['termine'] if x['id'] == s.get('ziel')), None)
    heuteWichtig = next((x for x in d['termine'] if tag(x['datum']) == 0 and x.get('wichtig')), None)
    if n: titel, text = neues(n), f"{satz(n['titel'])} {satz(n['zeile'])}" + (f" Außerdem: {satz(heuteWichtig['heute'])}" if heuteWichtig else '')
    elif t and tag(t['datum']) >= 0 and t is not heuteWichtig:
        x = dt.date.fromisoformat(t['datum']); titel, text = (f"Heute: {t['titel']}", satz(t['heute'])) if x == heute else (t['titel'], f"{'Voraussichtlich am' if t.get('unbestaetigt') else 'Am'} {x.day}. {MONATE[x.month - 1]}. {satz(t['zeile'])}")
    else: return None
    z = n or t; return (f"wichtig-{z['id']}-{hashlib.sha256(z['titel'].encode()).hexdigest()[:8]}", titel, f'{text} Schau mal rein.', '#' + z['id'])
def auswahl(d, st, heute):
    """Hoechstens eine Mitteilung am Morgen, und nur, wenn es sich lohnt"""
    tag = lambda s: (dt.date.fromisoformat(s) - heute).days; schon = set(st.get('gemeldet', [])); K = []
    if d['tageslage'] == 'bewegt' and tag(d['stand']) >= -1: K.append(('lage-' + d['stand'], 'Unruhiger Tag an der Börse', d['heute']['text'] + ' Du musst nichts tun.', '#heute'))
    for t in d['termine']:
        if tag(t['datum']) == 0 and t.get('wichtig'): K.append((f"termin-{t['id']}-{t['datum']}", f"Heute: {t['titel']}", t['heute'] + ' Schau mal rein.', '#' + t['id']))
    h = d['heute'].get('hinweis')
    if h and tag(h['bis']) in (0, 1, 2): K.append((f"hinweis-{h['ziel']}-{h['bis']}", 'Erinnerung', h['text'], '#' + h['ziel']))
    for g in d.get('geaendert') or []:
        if tag(g['datum']) >= -1: K.append((f"anders-{g['ziel']}-{g['datum']}", 'Ein Termin hat sich geändert', f"{g['titel']}. Vorher: {g['vorher']}. Jetzt: {g['jetzt']}.", '#' + g['ziel']))
    for b in (d.get('briefe') or [])[:2]:
        if -1 <= tag(b['datum']) <= 0: K.append((b['id'], *(('Dein Wochenrückblick ist da', f"{b['titel']}. Schau mal rein.") if b['von'] == 'Dein Tal' else (f"Ein Brief von {b['von']}", f"{b['titel']}. Schau mal rein.")), '#brief'))
    if heute.day == 1 and heute.month in (3, 6, 9, 12):
        L = json.load(open(os.path.join(W, 'landschaften.json'), encoding='utf-8')); L = L.get('jahreszeiten') or L
        for k, n in (('fruehling', 'Frühling'), ('sommer', 'Sommer'), ('herbst', 'Herbst'), ('winter', 'Winter')):
            if isinstance(L.get(k), dict) and L[k].get('bereit') and L[k]['monate'][0] == heute.month: K.insert(0, (f'{k}-{heute.year}', f'Neue Jahreszeit: {n}', 'Die Landschaft in deiner App hat sich geändert. Schau mal rein.', '#heute'))
    w = wichtiges(d, heute)
    if w: K.insert(0, w)
    return next((x for x in K if x[0] not in schon), None)
def morgen(probe):
    d = json.load(open(os.path.join(W, 'inhalt.json'), encoding='utf-8')); st = lies('stand.json', {'gemeldet': []}); heute = dt.datetime.now(ZoneInfo('Europe/Berlin')).date(); a = auswahl(d, st, heute)
    if not a: print('Heute gibt es nichts zu melden.'); return
    print('Mitteilung:', a[1], '|', a[2], '|', a[3])
    if probe: return
    if schick(*a[1:]): st['gemeldet'] = (st['gemeldet'] + [a[0]])[-60:]; schreib('stand.json', st)
if __name__ == '__main__':
    b = sys.argv[1] if len(sys.argv) > 1 else ''
    if b == 'sammeln': sammeln()
    elif b == 'morgen': morgen('--probe' in sys.argv)
    elif b == 'test': schick(sys.argv[2], sys.argv[3], '#heute')
    elif b == 'oeffentlich': print(json.dumps({'vapid': b64(punkt(schluessel(b'vapid'))), 'box': b64(punkt(schluessel(b'box')))}))
    else: sys.exit(__doc__)
