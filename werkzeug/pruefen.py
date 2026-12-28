#!/usr/bin/env python3
"""Prueft inhalt.json (und drin.json, jahre.json) vor dem Veroeffentlichen.
Aufruf: python3 werkzeug/pruefen.py /tmp/original.json     Ende mit 0 = in Ordnung, 1 = Fehler"""
import json, os, re, sys, datetime as dt
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
F, H = [], []
def fehler(t): F.append(t)
def hinweis(t): H.append(t)
def lade(p):
    try: return json.load(open(p, encoding='utf-8'))
    except Exception as e: fehler(f'{os.path.basename(p)}: nicht lesbar ({e})')
d = lade(os.path.join(W, 'inhalt.json')); alt = lade(sys.argv[1]) if len(sys.argv) > 1 else None
def tag(s, wo):
    try: return dt.date.fromisoformat(s)
    except Exception: fehler(f'{wo}: Datum "{s}" ist nicht JJJJ-MM-TT')
def texte(x, pfad=''):
    if isinstance(x, dict):
        for k, v in x.items(): yield from texte(v, f'{pfad}.{k}')
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from texte(v, f'{pfad}[{i}]')
    elif isinstance(x, str): yield pfad.lstrip('.'), x
if d:
    PFLICHT = {'nachrichten': ['id', 'titel', 'zeile', 'passiert', 'fuerDich', 'fest', 'einschaetzung', 'quellen'],
               'beobachtet': ['id', 'thema', 'datum', 'titel', 'zeile', 'passiert', 'fuerDich', 'fest', 'einschaetzung', 'quellen'],
               'wochenthemen': ['id', 'datum', 'titel', 'zeile', 'passiert', 'warum', 'folgen', 'fuerDich', 'quellen'],
               'termine': ['id', 'datum', 'titel', 'zeile', 'heute', 'worum', 'gut', 'wenigerGut', 'betrifft', 'quellen'],
               'anlagen': ['id', 'titel', 'zeile', 'was', 'achten', 'quellen'], 'briefe': ['id', 'von', 'datum', 'titel', 'absaetze', 'gruss'], 'tagebuch': ['datum', 'lage', 'satz']}
    for k in ['stand', 'standText', 'tageslage', 'heute', 'nachrichten', 'termine', 'anlagen', 'wissen', 'weg', 'briefe']:
        if k not in d: fehler(f'Feld "{k}" fehlt')
    ids = []
    for g, felder in PFLICHT.items():
        for e in d.get(g, []) or []:
            n = e.get('id') or e.get('datum') or '?'
            if 'id' in felder: ids.append(e.get('id'))
            for f in felder:
                if e.get(f) in (None, '', []) and not (f == 'quellen' and e.get('id') == 't-kauf'): fehler(f'{g}/{n}: "{f}" fehlt oder ist leer')
    RAT = r'garantiert|sicher (steigen|fallen)|(ver)?kaufen solltest|solltest du'; eigene = {a.get('id') for a in d['anlagen']}
    # Pflicht bei nachrichten, bei beobachtet nur, wenn die Felder da sind
    for g, n in [('nachrichten', n) for n in d['nachrichten']] + [('beobachtet', n) for n in d.get('beobachtet') or []]:
        w = f'{g}/{n.get("id")}'; muss = g == 'nachrichten'
        if muss:
            x = tag(n.get('datum', ''), w + ': "datum" (Tag des Ereignisses, bei einer neuen Entwicklung deren Tag)')
            if x and x > dt.date.today(): fehler(f'{w}: Datum liegt in der Zukunft')
        l = n.get('wirkung')
        if muss or l:
            passt = isinstance(l, list) and l and all(isinstance(e, dict) and e.get('lage') in ('gut', 'schlecht', 'gemischt', 'unklar', 'klein') and isinstance(e.get('fuer'), list) and e['fuer'] and isinstance(e.get('satz'), str) and 0 < len(e['satz']) <= 180 for e in l)
            if not passt: fehler(f'{w}: "wirkung" fehlt oder passt nicht. Es ist eine Liste, die am staerksten betroffene Anlage zuerst: [{{"lage": "gut", "schlecht", "gemischt", "unklar" oder "klein" (kaum spuerbar), "fuer": ids aus anlagen, zum Beispiel ["a-nvidia"], "satz": hoechstens 180 Zeichen, warum das fuer genau diese Anlagen so ist, so einfach, dass sie es sofort versteht}}]. Jede betroffene Anlage einzeln beurteilen, jede genau einmal. Regeln stehen in README.md unter "Gut oder schlecht"')
            else:
                ids_ = [i for e in l for i in e['fuer']]
                if set(ids_) - eigene or len(set(ids_)) != len(ids_): fehler(f'{w}: wirkung.fuer kennt nur {sorted(eigene)}, jede hoechstens einmal')
                for e in l:
                    if re.search(RAT, e['satz'], re.I): fehler(f'{w}: wirkung.satz klingt nach Vorhersage oder Empfehlung')
        l = n.get('langfristig')
        if muss or l:
            if not isinstance(l, dict) or l.get('lage') not in ('ja', 'nein', 'offen') or not l.get('satz') or len(l['satz']) > 180: fehler(f'{w}: "langfristig" fehlt oder passt nicht. {{"lage": "ja" (aendert auf Dauer eher etwas), "nein" (bewegt vor allem kurz die Kurse) oder "offen", "satz": der Grund, hoechstens 180 Zeichen, nur Belegtes}}. Regeln stehen in README.md unter "Ändert das langfristig etwas?"')
            elif re.search(RAT, l['satz'], re.I): fehler(f'{w}: langfristig.satz klingt nach Vorhersage oder Empfehlung')
        if muss and 'dran' not in n: fehler(f'{w}: "dran" fehlt. Hoechstens drei andere Firmen, die dieselbe Nachricht trifft (Rivalen, Zulieferer, Kunden): [{{"name": "AMD", "satz": hoechstens 180 Zeichen, was sie damit zu tun hat}}], oder null. Regeln stehen in README.md unter "Wer hängt noch dran?"')
        l = n.get('dran')
        if l is not None:
            if not isinstance(l, list) or not 1 <= len(l) <= 3 or any(not isinstance(e, dict) or not e.get('name') or not e.get('satz') or len(e['satz']) > 180 for e in l): fehler(f'{w}: dran braucht 1 bis 3 Eintraege aus name und satz (hoechstens 180 Zeichen) oder null')
            elif any(re.search(RAT, e['satz'], re.I) for e in l): fehler(f'{w}: dran klingt nach Vorhersage oder Empfehlung')
        if muss and 'kette' not in n: fehler(f'{w}: "kette" fehlt. Aus dem schreiben, was fuer die Nachricht schon belegt ist, ohne zusaetzliche Suche. Ueberall, wo es wirklich einen Zusammenhang bis zu ihren Anlagen gibt: Liste mit 3 bis 5 Schritten {{"was": hoechstens 40 Zeichen, "warum": ein bis drei kurze Saetze, hoechstens 170 Zeichen}}. Sonst null. Unsicheres mit "koennte". Regeln stehen in README.md unter "So hängt es zusammen"')
        k = n.get('kette')
        if k is None: continue
        if not isinstance(k, list) or not 3 <= len(k) <= 5: fehler(f'{w}: kette braucht 3 bis 5 Schritte oder null'); continue
        for x in k:
            if not isinstance(x, dict) or not x.get('was') or not x.get('warum') or len(x['was']) > 40 or len(x['warum']) > 170: fehler(f'{w}: Schritt der kette ohne was oder warum, oder zu lang (40 und 170 Zeichen)')
            elif re.search(RAT, x['warum'], re.I): fehler(f'{w}: kette klingt nach Vorhersage oder Empfehlung')
    if all(n.get('kette', 0) is None for n in d['nachrichten']): hinweis('kette: bei keiner Nachricht ein Zusammenhang? Bitte noch einmal pruefen')
    namen = {a.get('titel') for a in d['anlagen']} | {'Alle deine ETFs', 'Nicht die Nvidia-Aktie'}
    for t in d['termine']:
        if set(t.get('betrifft') or []) - namen: fehler(f'termine/{t.get("id")}: betrifft kennt nur {sorted(namen)}. Danach steht der Termin bei ihren Anlagen unter "Was steht an?", die am staerksten betroffene zuerst')
    for a in d['anlagen']:
        if not a.get('name'): fehler(f'anlagen/{a.get("id")}: "name" fehlt, der Name aus ihrem Depot. Nie aendern')
    ids += [d['wissen'][x]['id'] for x in ('sturm', 'ausblick')]
    for i in {i for i in ids if ids.count(i) > 1}: fehler(f'id "{i}" kommt doppelt vor')
    if d['tageslage'] not in ('ruhig', 'bewegt'): fehler('tageslage muss ruhig oder bewegt sein')
    s = tag(d['stand'], 'stand')
    if s and abs((dt.date.today() - s).days) > 1: hinweis(f'stand ist {s}, heute ist {dt.date.today()}')
    h = d['heute']
    for k in ('ueberschrift', 'titel', 'text'):
        if not h.get(k): fehler(f'heute.{k} fehlt')
    if len(h.get('ueberschrift', '')) > 28: fehler(f'heute.ueberschrift hat {len(h["ueberschrift"])} Zeichen, erlaubt sind 28')
    if len(h.get('text', '')) > 220: hinweis('heute.text ist lang')
    st = h.get('status') or {}
    if st.get('vom') != d['stand'] or st.get('stufe') not in ('ruhig', 'wissen', 'wichtig'): fehler('heute.status fehlt oder ist vom Vortag. Jeden Abend neu setzen, ohne zusaetzliche Suche, nur aus den Nachrichten von heute: {"vom": gleich wie stand, "stufe": "ruhig" (nichts Neues, das sie lesen muss), "wissen" (eine Nachricht lohnt sich) oder "wichtig" (eine neue Nachricht betrifft eine ihrer Anlagen stark, zum Beispiel ein neues Gesetz oder ein grosser Auftrag bei Nvidia), "ziel": id der passenden Nachricht oder des Termins, bei ruhig null}. Bei ruhig sagt heute.text in einem Satz, warum. Sonst steht die Nachricht als Karte direkt darunter, dann wiederholt heute.text sie nicht. Regeln stehen in README.md unter "Tagesstatus"')
    elif st['stufe'] == 'ruhig':
        if st.get('ziel'): fehler('heute.status: bei ruhig ist ziel null')
        if d['tageslage'] == 'bewegt': fehler('heute.status: an einem bewegten Tag nicht ruhig, sondern wissen oder wichtig')
    elif st.get('ziel') not in {x['id'] for x in d['nachrichten'] + d['termine'] + (d.get('beobachtet') or [])}: fehler('heute.status.ziel zeigt auf keine Nachricht und keinen Termin')
    if st.get('stufe') == 'wichtig': hinweis('heute.status "wichtig" geht am Morgen als Mitteilung aufs Handy, mit titel und zeile des Ziels. Beides muss allein verstaendlich und ruhig sein')
    if re.search(r'(ver)?kaufen|einsteigen|aussteigen', h.get('text', ''), re.I): fehler('heute.text: der Status sagt nur, ob sich das Lesen lohnt, nicht, was sie mit dem Geld machen soll')
    if st.get('stufe') == 'wichtig' and ((alt or {}).get('heute', {}).get('status') or {}).get('stufe') == 'wichtig': hinweis('heute.status: schon gestern "wichtig". Das ist in Ordnung, wenn es heute wirklich etwas Neues gibt, sonst wissen oder ruhig')
    if h.get('hinweis'):
        if h['hinweis'].get('ziel') not in ids: fehler('heute.hinweis.ziel zeigt auf nichts')
        tag(h['hinweis'].get('bis', ''), 'heute.hinweis.bis')
    if not 2 <= len(d['nachrichten']) <= 5: fehler(f'{len(d["nachrichten"])} Nachrichten, erlaubt sind 2 bis 5')
    for t in d['termine']: tag(t['datum'], 'termine/' + t['id'])
    bt = d.get('beobachtet') or []; bk = lade(os.path.join(W, 'beobachten.json')) or {}; themen = {t.get('id') for t in bk.get('themen', [])}
    for n in bt:
        x = tag(n.get('datum', ''), f'beobachtet/{n.get("id")}')
        if x and x > dt.date.today(): fehler(f'beobachtet/{n["id"]}: Datum liegt in der Zukunft')
        if n.get('thema') not in themen: fehler(f'beobachtet/{n.get("id")}: thema "{n.get("thema")}" gibt es in beobachten.json nicht')
        for q in n.get('quellen') or []:
            if not str(q.get('url', '')).startswith('https://'): fehler(f'beobachtet/{n["id"]}: Quelle ohne https')
        if re.search(r'solltest du|lohnt sich|\b(jetzt|lieber) (ver)?kaufen|Kursziel', ' '.join(str(n.get(k, '')) for k in ('titel', 'zeile', 'passiert', 'fuerDich', 'fest', 'einschaetzung')), re.I): fehler(f'beobachtet/{n["id"]}: klingt nach einer Empfehlung')
    ez = d.get('einschaetzungen') or []
    if len({e.get('thema') for e in ez}) != len(ez) or {e.get('thema') for e in ez} != themen: fehler('einschaetzungen: genau eine je Thema aus beobachten.json')
    for e in ez:
        n = f'einschaetzungen/{e.get("thema")}'; x = tag(e.get('datum', ''), n)
        for f in ('lage', 'fazit', 'dafuer', 'dagegen', 'wende', 'quellen'):
            if not e.get(f): fehler(f'{n}: "{f}" fehlt')
        if x and x > dt.date.today(): fehler(f'{n}: Datum liegt in der Zukunft')
        if x and (dt.date.today() - x).days > 10: hinweis(f'{n}: seit ueber 10 Tagen nicht geprueft')
        if e.get('lage') not in ('Eher günstig', 'Noch unklar', 'Eher ungünstig', 'Gemischt'): fehler(f'{n}: lage unbekannt')
        if e.get('lage') != 'Eher günstig' and re.search(r'\bgünstig', e.get('fazit', ''), re.I): fehler(f'{n}: "günstig" passt nicht zur Lage "{e.get("lage")}"')
        if len(e.get('quellen') or []) < 2 or any(not str(q.get('url', '')).startswith('https://') for q in e.get('quellen') or []): fehler(f'{n}: mindestens zwei Quellen mit https')
        if re.search(r'garantiert|todsicher|(kauf|verkauf)e? jetzt|jetzt (ver)?kaufen|musst du kaufen', ' '.join(str(e.get(k, '')) for k in ('fazit', 'dafuer', 'dagegen', 'wende')), re.I): fehler(f'{n}: klingt nach einer Aufforderung')
    wt = d.get('wochenthemen') or []; wd = [w.get('datum', '') for w in wt]
    if wd != sorted(wd, reverse=True) or len(set(wd)) != len(wd): fehler('wochenthemen: neuestes zuerst, je Sonntag nur eins')
    for w in wt + [b for b in d['briefe'] if b.get('von') == 'Dein Tal']:
        x = tag(w.get('datum', ''), w.get('id'))
        if x and (x.weekday() != 6 or (x - dt.date.today()).days > 6): fehler(f'{w["id"]}: das Datum muss der naechste Sonntag sein')
    for w in wt:
        if not str(w.get('id', '')).startswith('w-woche-'): fehler(f'wochenthemen/{w.get("id")}: id beginnt mit w-woche-')
        for q in w.get('quellen') or []:
            if not str(q.get('url', '')).startswith('https://'): fehler(f'{w["id"]}: Quelle ohne https')
    if len({n.get('thema') for n in bt}) != len(bt): fehler('beobachtet: je Thema nur eine Nachricht, die neue ersetzt die alte')
    if s:
        k = [t for t in d['termine'] if t['datum'] > str(s)]
        if len(k) < 5: fehler(f'nur {len(k)} kommende Termine, noetig sind 5')
        for t in d['termine']:
            if t['datum'] < str(s) and t['id'] != 't-kauf': fehler(f'termine/{t["id"]} liegt in der Vergangenheit')
    rb = d.get('rueckblick') or []; an = {a['id'] for a in d['anlagen']}
    if [e.get('datum', '') for e in rb] != sorted((e.get('datum', '') for e in rb), reverse=True): fehler('rueckblick: neueste zuerst')
    if len(rb) > 60: fehler('rueckblick: hoechstens 60 Eintraege, die aeltesten unten entfernen')
    for e in rb:
        n = f'rueckblick/{e.get("datum", "?")}'; x = tag(e.get('datum', ''), n); t = str(e.get('satz', '')); q = e.get('quelle') or {}
        if x and x > dt.date.today(): fehler(f'{n}: Datum liegt in der Zukunft')
        if not t or len(t) > 140: fehler(f'{n}: satz fehlt oder ist zu lang ({len(t)}, erlaubt sind 140)')
        if not isinstance(e.get('fuer'), list) or not e['fuer'] or set(e['fuer']) - an: fehler(f'{n}: fuer braucht ids aus anlagen')
        if not q.get('name') or not str(q.get('url', '')).startswith('https://'): fehler(f'{n}: Quelle mit name und https-Adresse fehlt')
        if re.search(r'solltest du|lohnt sich|\b(jetzt|lieber) (ver)?kaufen|Kursziel', t, re.I): fehler(f'{n}: klingt nach einer Empfehlung')
    tb = d.get('tagebuch') or []; td = [e.get('datum', '') for e in tb]
    if td != sorted(td, reverse=True) or len(set(td)) != len(td): fehler('tagebuch: neueste zuerst, jedes Datum nur einmal')
    for e in tb:
        x = tag(e.get('datum', ''), 'tagebuch')
        if x and x.weekday() > 4: fehler(f'tagebuch {x}: kein Boersentag')
        if e.get('lage') not in ('ruhig', 'bewegt'): fehler(f'tagebuch {x}: lage falsch')
        if len(e.get('satz', '')) > 160: fehler(f'tagebuch {x}: satz zu lang ({len(e["satz"])})')
    for g in d.get('geaendert') or []:
        for f in ('datum', 'ziel', 'titel', 'vorher', 'jetzt', 'warum'):
            if not g.get(f): fehler(f'geaendert: "{f}" fehlt')
        tag(g.get('datum', ''), 'geaendert')
        if g.get('ziel') not in ids: fehler(f'geaendert: ziel "{g.get("ziel")}" zeigt auf nichts')
        if len(g.get('vorher', '')) > 40 or len(g.get('jetzt', '')) > 40: hinweis('geaendert: vorher und jetzt kurz halten')
    for p, t in texte(d):
        if p.endswith('.url'):
            if not re.match(r'https://[^\s]+\.[^\s]+', t): fehler(f'{p}: keine https-Adresse')
            continue
        if re.search(r'€|\b\d[\d.]*\s?(Euro|EUR)\b', t): hinweis(f'{p}: Betrag in Euro? "{t[:70]}"')
        if re.search(r'[—–]', t): hinweis(f'{p}: Gedankenstrich')
        if 'Mein Depot' in t: fehler(f'{p}: die App heisst "Mein Tal"')
        if re.search(r'\bDE\d{2}\s?\d{4}|\bIBAN\b|Depotnummer|Kontonummer', t): fehler(f'{p}: Kontodaten')
        if re.match(r'(nachrichten|beobachtet|einschaetzungen|wochenthemen|anlagen|rueckblick|tagebuch|briefe)', p) and re.search(r'\b(gestern|vorgestern|heute früh|am (Montag|Dienstag|Mittwoch|Donnerstag|Freitag))\b', t, re.I): hinweis(f'{p}: lieber ein genaues Datum: "{t[:70]}"')
    # Jede Kursbewegung nennt ihren Vergleich, sonst haelt sie die Zahl fuer ihr eigenes Plus oder Minus
    kurz = [('heute.text', h.get('text', ''))] + [(f'{g}/{e.get("id") or e.get("datum")}.{f}', e.get(f, '')) for g, felder in (('nachrichten', ('zeile', 'passiert', 'fuerDich')), ('beobachtet', ('zeile', 'passiert')), ('anlagen', ('zeile', 'achten'))) for e in d.get(g) or [] for f in felder] + [(f'tagebuch/{e.get("datum")}', e.get('satz', '')) for e in tb[:1]]
    for p, t in kurz:
        if re.search(r'Prozent im (Plus|Minus)|(Plus|Minus) von [\d,]+ Prozent|\b(stieg|stiegen|gestiegen|fiel|fielen|gefallen|gewann|gewannen|verlor|verloren)\b[^.]*\d Prozent|\d Prozent (gestiegen|gefallen|gewonnen|verloren)', t) and not re.search(r'Vortag|Vorwoche|Handelstag davor|\b(als|seit|seitdem|zu Beginn|im Jahr|im (Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember))\b', t, re.I): fehler(f'{p}: womit wird verglichen? Zum Beispiel "0,7 Prozent höher als am Vortag": "{t[:70]}"')
    if alt:
        def nach(x, g): return {e['id']: e for e in x.get(g, [])}
        if d['weg'] != alt['weg']: fehler('weg wurde veraendert')
        if nach(d, 'termine').get('t-kauf') != nach(alt, 'termine').get('t-kauf'): fehler('t-kauf wurde veraendert')
        for i, b in nach(alt, 'briefe').items():
            if b['von'] == 'Ian' and nach(d, 'briefe').get(i) != b: fehler(f'Brief von Ian ({i}) wurde veraendert')
        if sum(nach(alt, 'beobachtet').get(i) != n for i, n in nach(d, 'beobachtet').items()) > 1: fehler('beobachtet: hoechstens eine neue Nachricht am Tag')
        for i in nach(alt, 'anlagen'):
            if i not in nach(d, 'anlagen'): fehler(f'Anlage {i} fehlt')
        for i, a in nach(d, 'anlagen').items():
            if i not in nach(alt, 'anlagen'): fehler(f'Anlage {i} ist neu. Ihre Anlagen aendert nur Ian')
            elif any(nach(alt, 'anlagen')[i].get(f, a.get(f)) != a.get(f) for f in ('titel', 'name', 'imDepot')): fehler(f'Anlage {i}: titel, name oder imDepot wurde veraendert')
        if alt.get('rueckblick') and sum(e not in alt['rueckblick'] for e in rb) > 2: fehler('rueckblick: hoechstens zwei neue Eintraege am Tag')
        neu = {e['datum']: e for e in tb}
        for e in (alt.get('tagebuch') or [])[:250]:
            if neu.get(e['datum']) != e: fehler(f'tagebuch {e["datum"]} wurde veraendert')
        def felder(a, b, p=''):
            for k in a:
                if k not in b: fehler(f'Feld {p}{k} ist verschwunden')
                elif isinstance(a[k], dict) and isinstance(b[k], dict): felder(a[k], b[k], p + k + '.')
        felder({k: v for k, v in alt.items() if k != 'heute'}, d)
if os.path.exists(os.path.join(W, 'drin.json')):
    x = lade(os.path.join(W, 'drin.json'))
    for i, a in (x or {}).get('anlagen', {}).items():
        su = sum(t[1] for t in a['teile'])
        if abs(su - 100) > .05: fehler(f'drin.json/{i}: zusammen {su:.2f} statt 100')
        if not a['quelle']['url'].startswith('https://') or not a.get('stand'): fehler(f'drin.json/{i}: Quelle oder Stand fehlt')
    for i, z in (x or {}).get('zusammenhang', {}).items():
        if i not in {a['id'] for a in (d or {}).get('anlagen', [])}: fehler(f'drin.json/zusammenhang: Anlage {i} gibt es nicht')
        if not z.get('text') or not isinstance(z.get('mehr'), list) or not z.get('quellen') or any(not q['url'].startswith('https://') for q in z['quellen']): fehler(f'drin.json/zusammenhang/{i}: text, mehr oder Quellen mit https fehlen')
if os.path.exists(os.path.join(W, 'jahre.json')):
    x = lade(os.path.join(W, 'jahre.json'))
    if x and (x['von'] != 1970 or x['von'] + len(x['jahre']) > dt.date.today().year or any(abs(v) > 60 for v in x['jahre'])): fehler('jahre.json: Anzahl oder Werte passen nicht')
if os.path.exists(os.path.join(W, 'beobachten.json')):
    x = lade(os.path.join(W, 'beobachten.json')); da = set(ids) if d else set()
    for t in (x or {}).get('themen', []):
        n = f'beobachten.json/{t.get("id", "?")}'
        for f in ('id', 'titel', 'zeile', 'einleitung', 'hinweis', 'stand', 'quellen'):
            if not t.get(f): fehler(f'{n}: "{f}" fehlt oder ist leer')
        if not t.get('firmen') and not t.get('abschnitte'): fehler(f'{n}: firmen oder abschnitte fehlt')
        for a in t.get('abschnitte') or []:
            if not a.get('titel') or not (a.get('text') or a.get('punkte')): fehler(f'{n}: Abschnitt ohne titel oder Inhalt')
        if t.get('id') in da: fehler(f'{n}: id kommt doppelt vor')
        da.add(t.get('id'))
        for f in (t.get('firmen') or []) + (t.get('boerse') or []) + [x for a in t.get('abschnitte') or [] for x in a.get('punkte') or []]:
            if not f.get('name') or not f.get('was'): fehler(f'{n}: Eintrag ohne name oder was')
            if f.get('zahlen'): tag(f.get('bis', ''), f'{n}/{f.get("name")}: bis')
        for q in t.get('quellen', []):
            if not q['url'].startswith('https://'): fehler(f'{n}: Quelle ohne https')
        for p, s_ in texte(t):
            if re.search(r'€|\b\d[\d.]*\s?(Euro|EUR)\b', s_): hinweis(f'{n}.{p}: Betrag in Euro?')
# Der Hinweis steht einmal unter Wissen (app.js), sonst nirgends
for wo, x in (('inhalt.json', d), ('beobachten.json', lade(os.path.join(W, 'beobachten.json')))):
    for p, t in texte(x or {}):
        if not p.endswith('.url') and re.search(r'kein\w* (Kauf|Anlage)(empfehlung|beratung)|(mit|von) (einer |künstlicher |Hilfe von )?(KI|Intelligenz) (erstellt|geschrieben|gemacht)', t, re.I): fehler(f'{wo}/{p}: Hinweis weglassen. Er steht schon klein unten bei Wissen: "{t[:70]}"')
for t in F: print('FEHLER  ', t)
for t in H: print('Hinweis ', t)
print(f'{len(F)} Fehler, {len(H)} Hinweise'); sys.exit(1 if F else 0)
