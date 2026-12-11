#!/usr/bin/env python3
# Bygger DDBSiS från _kalla/innehall.py till arkivets rot. Kör: python3 _kalla/bygg.py
# Samma upplägg som Mattekompassen: statiska sidor, GitHub Pages från grenen main.
import os, re, json, html, unicodedata, hashlib, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from innehall import DELAR

ROT = os.environ.get('DDBSIS_UT', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KALLA = os.path.dirname(os.path.abspath(__file__))
e = html.escape

# Färger: (huvudfärg, mörk nyans för text, ljus bakgrund). Samma vintage-skala som Mattekompassen.
FARG = dict(gron=('#58A73E', '#2E6E28', '#EAF4E4'), bla=('#1A86B0', '#0F5F82', '#E3F1F7'), terra=('#E07A5F', '#9A4630', '#FBEAE4'),
            gul=('#E9B949', '#7A5A12', '#FBF1DA'), rod=('#D9483B', '#8C2219', '#FCE9E6'), lila=('#8A4A78', '#5E2E54', '#F5ECF2'),
            mint=('#63A9A6', '#2F6B69', '#E6F6F3'))

def slug(s):
    s = unicodedata.normalize('NFKD', s.lower()).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

def utan_artikel(namn):
    return re.sub(r'^(en|ett)\s+', '', namn, flags=re.I)

def bild(sida_id, namn):
    """Sökväg till begreppets bild om den finns: bilder/<undersida>/<begrepp utan en/ett>.jpg|png|webp"""
    bas = f'bilder/{sida_id}/{slug(utan_artikel(namn))}'
    for ext in ('jpg', 'jpeg', 'png', 'webp'):
        if os.path.exists(os.path.join(ROT, f'{bas}.{ext}')):
            return f'{bas}.{ext}'
    return None

def version(fil):
    return hashlib.md5(open(os.path.join(ROT, fil), 'rb').read()).hexdigest()[:8]

def sida(titel, innehall, djup=0, farg=None, aktiv=None, beskrivning=''):
    upp = '../' * djup
    m, d, l = FARG[farg] if farg else ('#9AA3AE', '#1E2B3A', '#F4F3EF')
    meny = ''.join(f'<a href="{upp}{x["id"]}.html"{" class=on aria-current=page" if aktiv == x["id"] else ""}>'
                   f'<i style="background:{FARG[x["farg"]][0]}"></i>{e(x["namn"])}</a>' for x in DELAR)
    return f'''<!doctype html>
<html lang="sv"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titel)} – DDBSiS</title>
<meta name="description" content="{e(beskrivning or 'Det digitala bildstödet i slöjden: bilder och begrepp för verktyg, redskap, material och hantverkstekniker.')}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{upp}stil.css?v={version('stil.css')}">
<style>:root{{--m:{m};--d:{d};--l:{l}}}</style></head><body>
<a class="hoppa" href="#innehall">Hoppa till innehållet</a>
<div class="rand" aria-hidden="true">{''.join(f'<i style="background:{FARG[x["farg"]][0]}"></i>' for x in DELAR)}</div>
<header><div class="wrap"><a class="logo" href="{upp}index.html"><span class="lm" aria-hidden="true">D</span><span>DDBSiS<small>Det digitala bildstödet i slöjden</small></span></a>
<form class="sok" action="{upp}begrepp.html" role="search"><label for="q" class="dold">Sök begrepp</label><input id="q" name="q" type="search" placeholder="Sök begrepp, t.ex. såg"><button aria-label="Sök">Sök</button></form></div>
<nav class="wrap" aria-label="Huvudmeny">{meny}</nav></header>
<main id="innehall" class="wrap">{innehall}</main>
<footer class="wrap"><p>DDBSiS – Det digitala bildstödet i slöjden · Örtagårdsskolan, Malmö</p></footer>
<script src="{upp}ddbsis.js?v={version('ddbsis.js')}"></script>
</body></html>
'''

def kort(sida_id, b, upp):
    namn, forkl = (b, '') if isinstance(b, str) else b
    fil = bild(sida_id, namn)
    if fil:
        bildhtml = f'<img src="{upp}{fil}" alt="{e(namn)}" loading="lazy">'
    else:
        bildhtml = f'<div class="ingen-bild" role="img" aria-label="Bild saknas: {e(namn)}"><span>{e(utan_artikel(namn)[:1].upper())}</span><small>Bild kommer</small></div>'
    return (f'<li class="kort" id="{slug(utan_artikel(namn))}">{bildhtml}<div class="kt"><h3>{e(namn)}</h3>'
            f'{f"<p>{e(forkl)}</p>" if forkl else ""}'
            f'<button class="lyssna" data-text="{e(namn)}" aria-label="Lyssna: {e(namn)}">▶ Lyssna</button></div></li>')

def main():
    alla = []
    # Undersidor
    sidor_ut = []
    for d in DELAR:
        if d['sidor']: os.makedirs(os.path.join(ROT, d['id']), exist_ok=True)
        for s in d['sidor']:
            delar = [f'<p class="sti"><a href="../index.html">Start</a> › <a href="../{d["id"]}.html">{e(d["namn"])}</a></p>',
                     f'<h1>{e(s["namn"])}</h1>']
            if s.get('text'): delar.append(f'<p class="ingress">{e(s["text"])}</p>')
            if s.get('begrepp'):
                delar.append('<ul class="kortlista">' + ''.join(kort(s['id'], b, '../') for b in s['begrepp']) + '</ul>')
                for b in s['begrepp']:
                    namn = b if isinstance(b, str) else b[0]
                    alla.append(dict(n=namn, d=d['namn'], s=s['namn'], u=f'{d["id"]}/{s["id"]}.html#{slug(utan_artikel(namn))}',
                                     b=bild(s['id'], namn) or '', f=d['farg']))
            if s.get('steg'):
                delar.append('<ol class="steg">' + ''.join(f'<li><h2>{e(t)}</h2><p>{e(p)}</p></li>' for t, p in s['steg']) + '</ol>')
            if s.get('kommer') or (not s.get('begrepp') and not s.get('steg')):
                delar.append('<p class="kommer">Den här sidan fylls på snart.</p>')
            open(os.path.join(ROT, d['id'], f'{s["id"]}.html'), 'w', encoding='utf-8').write(
                sida(s['namn'], ''.join(delar), 1, d['farg'], d['id'], s.get('text', '')))
        # Delens sida
        delar = [f'<p class="sti"><a href="index.html">Start</a></p><h1>{e(d["namn"])}</h1><p class="ingress">{e(d["text"])}</p>']
        if len(d['sidor']) == 1 and d['sidor'][0].get('begrepp'):
            s = d['sidor'][0]
            delar.append('<ul class="kortlista">' + ''.join(kort(s['id'], b, '') for b in s['begrepp']) + '</ul>')
            # rätta länkar i sökningen: begreppen visas direkt på delens sida
            for a in alla:
                if a['u'].startswith(f'{d["id"]}/{s["id"]}.html'): a['u'] = a['u'].replace(f'{d["id"]}/{s["id"]}.html', f'{d["id"]}.html')
        elif d['sidor']:
            delar.append('<ul class="rutor">' + ''.join(
                f'<li><a href="{d["id"]}/{s["id"]}.html"><b>{e(s["namn"])}</b>'
                f'<span>{len(s.get("begrepp", [])) and str(len(s["begrepp"])) + " begrepp" or (len(s.get("steg", [])) and str(len(s["steg"])) + " steg") or "Kommer snart"}</span></a></li>'
                for s in d['sidor']) + '</ul>')
        if d['id'] == 'ova':
            delar.append('<h2>Interaktiva övningar</h2><ul class="ovningar" id="ovningar"></ul><div id="ovning"></div>'
                         f'<script src="begrepp-data.js?v={{V_DATA}}"></script><script src="ova.js?v={version("ova.js")}"></script>'
                         '<h2>Quiz i Google Formulär</h2>')
        if d.get('lankar'):
            delar.append('<ul class="rutor lankar">' + ''.join(
                f'<li><a href="{e(u)}" target="_blank" rel="noopener"><b>{e(t)}</b><span>Öppnas i Google ↗</span></a></li>' for t, u in d['lankar']) + '</ul>')
        sidor_ut.append((f'{d["id"]}.html', sida(d['namn'], ''.join(delar), 0, d['farg'], d['id'], d['text'])))
    # Begreppsdata för sökningen
    open(os.path.join(ROT, 'begrepp-data.js'), 'w', encoding='utf-8').write(
        '// Byggs av _kalla/bygg.py\nwindow.BEGREPP=' + json.dumps(alla, ensure_ascii=False, separators=(',', ':')) + ';\n')
    for fil, txt in sidor_ut:
        open(os.path.join(ROT, fil), 'w', encoding='utf-8').write(txt.replace('{V_DATA}', version('begrepp-data.js')))
    # Sökning
    sok = ('<p class="sti"><a href="index.html">Start</a></p><h1>Alla begrepp</h1>'
           '<p class="ingress">Sök bland alla begrepp, eller välj en del.</p>'
           '<div class="filter" role="group" aria-label="Visa del"><button class="on" data-del="">Alla</button>'
           + ''.join(f'<button data-del="{e(d["namn"])}">{e(d["namn"])}</button>' for d in DELAR if any(a['d'] == d['namn'] for a in alla)) +
           '</div><p id="antal" aria-live="polite"></p><ul class="kortlista" id="traffar"></ul>'
           f'<script src="begrepp-data.js?v={version("begrepp-data.js")}"></script>')
    open(os.path.join(ROT, 'begrepp.html'), 'w', encoding='utf-8').write(sida('Alla begrepp', sok, 0, None, None))
    # Startsida
    start = ['<section class="hjalte"><h1>Det digitala bildstödet i slöjden</h1>'
             '<p>Bilder och begrepp som hjälper dig att välja rätt verktyg, redskap, material och hantverksteknik, '
             'och att beskriva ditt arbete när du planerar, skriver loggbok och utvärderar.</p>'
             f'<p><a class="knapp" href="begrepp.html">Sök bland alla {len(alla)} begrepp</a></p></section><ul class="delar">']
    for d in DELAR:
        m, dk, l = FARG[d['farg']]
        antal = sum(len(s.get('begrepp', [])) for s in d['sidor'])
        info = 'Interaktiva övningar' if d['id'] == 'ova' else f'{antal} begrepp' if antal else (f'{len(d["lankar"])} länkar' if d.get('lankar') else f'{len(d["sidor"])} sidor')
        start.append(f'<li><a href="{d["id"]}.html" style="--m:{m};--d:{dk};--l:{l}"><b>{e(d["namn"])}</b><span>{e(d["text"])}</span><em>{info}</em></a></li>')
    start.append('</ul>')
    open(os.path.join(ROT, 'index.html'), 'w', encoding='utf-8').write(sida('Startsida', ''.join(start), 0, None, None))
    print(f'Byggt: {len(alla)} begrepp, {sum(len(d["sidor"]) for d in DELAR)} undersidor.')

if __name__ == '__main__':
    main()
