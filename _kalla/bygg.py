#!/usr/bin/env python3
# Bygger Språkkompassen från _kalla/innehall.py till arkivets rot. Kör: python3 _kalla/bygg.py
# Svenska sidor i roten, engelska i en/. Alla länkar är relativa, så sajten fungerar på vilken adress som helst.
import os, re, json, html, hashlib, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from innehall import ORD, TYPER, FRASER

ROT = os.environ.get('SK_UT', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LJUD = os.path.join(ROT, 'ljud')
e = html.escape

FARG = dict(bla=('#1A86B0', '#0F5F82', '#E3F1F7'), terra=('#E07A5F', '#9A4630', '#FBEAE4'), gul=('#E9B949', '#7A5A12', '#FBF1DA'),
            gron=('#58A73E', '#2E6E28', '#EAF4E4'), lila=('#8A4A78', '#5E2E54', '#F5ECF2'), mint=('#63A9A6', '#2F6B69', '#E6F6F3'),
            rod=('#D9483B', '#8C2219', '#FCE9E6'))

# Texter: (svenska, engelska)
T = dict(
    namn=('Språkkompassen', 'Språkkompassen'),
    under=('Engelska och svenska i skolan', 'English and Swedish at school'),
    hoppa=('Hoppa till innehållet', 'Skip to content'),
    start=('Start', 'Home'),
    engelska=('Engelska', 'English'),
    svenska=('Svenska', 'Swedish'),
    ordbank=('Ordbanken', 'Word bank'),
    ovningar=('Övningar', 'Exercises'),
    minrost=('Min röst', 'My voice'),
    larare=('För lärare', 'For teachers'),
    byt=('English', 'Svenska'),
    bytlang=('Read this page in English', 'Läs sidan på svenska'),
    fot=('Språkkompassen · Allt du skriver stannar i din egen webbläsare. Ingen inloggning, inget skickas någonstans.',
         'Språkkompassen · Everything you write stays in your own browser. No login, nothing is sent anywhere.'),
    hjalte=('Välkommen till Språkkompassen', 'Welcome to Språkkompassen'),
    hjalte_p=('Lyssna på engelska ord med både amerikanskt och brittiskt uttal, inspelade av våra lärare. '
              'Och använd svenskan på dina egna villkor, till exempel genom att skriva och låta datorn läsa upp.',
              'Listen to English words in both American and British pronunciation, recorded by our teachers. '
              'And use Swedish on your own terms, for example by writing and letting the computer read aloud.'),
    eng_text=('Ett ord, två knappar: 🇺🇸 amerikanskt och 🇬🇧 brittiskt uttal.', 'One word, two buttons: 🇺🇸 American and 🇬🇧 British pronunciation.'),
    sv_text=('Verktyg för att uttrycka dig i skrift, i din egen takt.', 'Tools to express yourself in writing, at your own pace.'),
    ordbank_text=('Ord med amerikanskt och brittiskt uttal.', 'Words with American and British pronunciation.'),
    ova_text=('Träna orden: bild, översättning, US eller UK och hörövning.', 'Practise the words: pictures, translation, US or UK and listening.'),
    rost_text=('Skriv, så läser datorn upp. Spara egna snabbfraser.', 'Write and the computer reads aloud. Save your own quick phrases.'),
    kansla=('Dagens känsla', 'Feeling of the day'),
    kansla_text=('En lugn incheckning utan ord.', 'A calm check-in without words.'),
    skriv=('Skrivstudio', 'Writing studio'),
    skriv_text=('Korta och trygga skrivuppgifter.', 'Short, safe writing tasks.'),
    inspel=('Min inspelning', 'My recording'),
    inspel_text=('Helt valfritt och privat: spela in och lyssna själv.', 'Completely optional and private: record and listen yourself.'),
    kommer=('Kommer snart', 'Coming soon'),
    ord_n=('ord', 'words'),
    klar=('Klar att använda', 'Ready to use'),
    # Ordbanken
    ob_ingress=('Tryck på 🇺🇸 för amerikanskt uttal och 🇬🇧 för brittiskt. Ibland skiljer sig också stavningen eller hela ordet.',
                'Press 🇺🇸 for American and 🇬🇧 for British pronunciation. Sometimes the spelling or the whole word is different too.'),
    sok=('Sök ord', 'Search words'), sok_ph=('Sök på engelska eller svenska', 'Search in English or Swedish'),
    alla=('Alla', 'All'),
    us_namn=('Amerikanskt', 'American'), uk_namn=('Brittiskt', 'British'),
    saknas=('Inspelning kommer', 'Recording coming'),
    lyssna=('Lyssna', 'Listen'),
    # Övningar
    ov_ingress=('Välj en övning. Varje omgång har 10 frågor.', 'Choose an exercise. Each round has 10 questions.'),
    # Min röst
    mr_ingress=('Skriv det du vill säga och tryck på Läs upp. Du bestämmer själv när och om något ska höras. '
                'Allt stannar på den här datorn.',
                'Write what you want to say and press Read aloud. You decide when, and if, anything is heard. '
                'Everything stays on this computer.'),
    # Lärare
    la_ingress=('Så lägger ni in inspelningarna. Varje ord blir en egen ljudfil.', 'How to add the recordings. Each word is its own audio file.'),
)

def t(k, l): return T[k][l]

def version(fil):
    return hashlib.md5(open(os.path.join(ROT, fil), 'rb').read()).hexdigest()[:8]

def ljudfil(id_, v):
    """Relativ sökväg (från roten) till inspelningen om den finns, annars None."""
    for ext in ('m4a', 'mp3', 'aac', 'wav'):
        if os.path.exists(os.path.join(LJUD, f'{id_}-{v}.{ext}')):
            return f'ljud/{id_}-{v}.{ext}'
    return None

FILER = ['index.html', 'ordbank.html', 'ovningar.html', 'min-rost.html', 'larare.html']

def sida(fil, titel, innehall, l, farg=None, aktiv=None, skript=()):
    """l = 0 svenska (roten), 1 engelska (en/)."""
    upp = '../' if l else ''
    m, d, lj = FARG[farg] if farg else ('#9AA3AE', '#1E2B3A', '#F4F3EF')
    andra = ('en/' if not l else '../') + fil
    meny = [('ordbank.html', 'ordbank', 'bla'), ('ovningar.html', 'ovningar', 'bla'), ('min-rost.html', 'minrost', 'terra'), ('larare.html', 'larare', 'gul')]
    nav = ''.join(f'<a href="{f}"{" class=on aria-current=page" if aktiv == f else ""}><i style="background:{FARG[c][0]}"></i>{e(t(k, l))}</a>'
                  for f, k, c in meny)
    js = ''.join(f'<script src="{upp}{s}?v={version(s)}"></script>' for s in ('sk.js',) + tuple(skript))
    return f'''<!doctype html>
<html lang="{'en' if l else 'sv'}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titel)} – Språkkompassen</title>
<meta name="description" content="{e(t('hjalte_p', l))}">
<link rel="alternate" hreflang="{'sv' if l else 'en'}" href="{andra}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{upp}stil.css?v={version('stil.css')}">
<style>:root{{--m:{m};--d:{d};--l:{lj}}}</style></head><body data-lang="{'en' if l else 'sv'}" data-upp="{upp}">
<a class="hoppa" href="#innehall">{t('hoppa', l)}</a>
<div class="rand" aria-hidden="true"><i style="background:#1A86B0"></i><i style="background:#D9483B"></i><i style="background:#E9B949"></i><i style="background:#E07A5F"></i><i style="background:#58A73E"></i></div>
<header><div class="wrap topp"><a class="logo" href="index.html"><span class="lm" aria-hidden="true">🧭</span><span>{t('namn', l)}<small>{t('under', l)}</small></span></a>
<a class="sprak" href="{andra}" hreflang="{'sv' if l else 'en'}" lang="{'sv' if l else 'en'}" aria-label="{t('bytlang', l)}">{'🇸🇪' if l else '🇬🇧'} {t('byt', l)}</a></div>
<nav class="wrap" aria-label="Meny"><a href="index.html"{" class=on aria-current=page" if aktiv == 'index.html' else ""}><i style="background:#2F2B26"></i>{t('start', l)}</a>{nav}</nav></header>
<main id="innehall" class="wrap">{innehall}</main>
<footer class="wrap"><p>{t('fot', l)}</p></footer>
{js}
</body></html>
'''

def visa_ord(o):
    return o['us'] if o['us'] == o['uk'] else f"{o['us']} / {o['uk']}"

def ljudknapp(o, v, l, upp):
    fil = ljudfil(o['id'], v)
    flagga, kod = ('🇺🇸', 'US') if v == 'us' else ('🇬🇧', 'UK')
    namn = t('us_namn' if v == 'us' else 'uk_namn', l)
    ord_ = o[v]
    if fil:
        return (f'<button class="ljud {v}" data-src="{upp}{fil}" aria-label="{e(t("lyssna", l))}: {e(ord_)} ({namn})" title="{namn}">'
                f'<span class="fl" aria-hidden="true">{flagga}</span> {kod}</button>')
    return (f'<button class="ljud {v}" disabled aria-label="{e(ord_)} ({namn}): {t("saknas", l)}" title="{t("saknas", l)}">'
            f'<span class="fl" aria-hidden="true">{flagga}</span> {kod}</button>')

def ordkort(o, l, upp):
    if o['us'] == o['uk']:
        rubrik = f'<h3 lang="en">{e(o["us"])}</h3>'
    else:
        rubrik = (f'<h3 lang="en" class="tva"><span><small>🇺🇸 US</small>{e(o["us"])}</span>'
                  f'<span><small>🇬🇧 UK</small>{e(o["uk"])}</span></h3>')
    sok = ' '.join({o['us'], o['uk'], o['sv']}).lower()
    return (f'<li class="kort ordkort" data-typ="{o["typ"]}" data-sok="{e(sok)}" id="{o["id"]}"><div class="emo" aria-hidden="true">{o["e"]}</div>'
            f'<div class="kt">{rubrik}<p class="sv" lang="sv">{"" if not l else "🇸🇪 "}{e(o["sv"])}</p>'
            f'<div class="knappar">{ljudknapp(o, "us", l, upp)}{ljudknapp(o, "uk", l, upp)}</div></div></li>')

def data_js():
    data = [dict(id=o['id'], us=o['us'], uk=o['uk'], sv=o['sv'], e=o['e'], typ=o['typ'],
                 a={v: ljudfil(o['id'], v) for v in ('us', 'uk') if ljudfil(o['id'], v)}) for o in ORD]
    open(os.path.join(ROT, 'ord-data.js'), 'w', encoding='utf-8').write(
        '// Byggs av _kalla/bygg.py från _kalla/innehall.py\nwindow.ORD=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
        'window.FRASER=' + json.dumps(FRASER, ensure_ascii=False) + ';\n')

def bygg(l):
    upp = '../' if l else ''
    ut = os.path.join(ROT, 'en') if l else ROT
    os.makedirs(ut, exist_ok=True)
    def skriv(fil, txt): open(os.path.join(ut, fil), 'w', encoding='utf-8').write(txt)
    sti = f'<p class="sti"><a href="index.html">{t("start", l)}</a></p>'
    inspelade = sum(1 for o in ORD for v in ('us', 'uk') if ljudfil(o['id'], v))

    # Startsida
    def ruta(href, k, tk, farg, em):
        m, dk, lj = FARG[farg]
        tag = f'<a href="{href}"' if href else '<div class="snart"'
        slut = '</a>' if href else '</div>'
        return f'<li>{tag} style="--m:{m};--d:{dk};--l:{lj}"><b>{t(k, l)}</b><span>{t(tk, l)}</span><em>{em}</em>{slut}</li>'
    start = (f'<section class="hjalte"><h1>{t("hjalte", l)}</h1><p>{t("hjalte_p", l)}</p></section>'
             f'<section class="del"><h2><span aria-hidden="true">🇺🇸🇬🇧</span> {t("engelska", l)}</h2><p class="ingress">{t("eng_text", l)}</p><ul class="delar">'
             + ruta('ordbank.html', 'ordbank', 'ordbank_text', 'bla', f'{len(ORD)} {t("ord_n", l)}')
             + ruta('ovningar.html', 'ovningar', 'ova_text', 'mint', '4 ' + ('övningar' if not l else 'exercises'))
             + f'</ul></section><section class="del"><h2><span aria-hidden="true">🇸🇪</span> {t("svenska", l)}</h2><p class="ingress">{t("sv_text", l)}</p><ul class="delar">'
             + ruta('min-rost.html', 'minrost', 'rost_text', 'terra', t('klar', l))
             + ruta(None, 'kansla', 'kansla_text', 'gul', t('kommer', l))
             + ruta(None, 'skriv', 'skriv_text', 'gron', t('kommer', l))
             + ruta(None, 'inspel', 'inspel_text', 'lila', t('kommer', l))
             + '</ul></section>')
    skriv('index.html', sida('index.html', t('start', l), start, l, aktiv='index.html'))

    # Ordbanken
    filter_ = (f'<div class="verktyg"><div class="filter" role="group" aria-label="Filter"><button class="on" data-typ="">{t("alla", l)}</button>'
               + ''.join(f'<button data-typ="{k}">{e(v[l])}</button>' for k, v in TYPER.items())
               + f'</div><label class="sokruta"><span class="dold">{t("sok", l)}</span><input id="sokord" type="search" placeholder="{t("sok_ph", l)}"></label></div>')
    ob = sti + f'<h1>{t("ordbank", l)}</h1><p class="ingress">{t("ob_ingress", l)}</p>' + filter_
    for k, v in TYPER.items():
        ob += (f'<section class="grupp" data-grupp="{k}"><h2>{e(v[l])}</h2><ul class="kortlista">'
               + ''.join(ordkort(o, l, upp) for o in ORD if o['typ'] == k) + '</ul></section>')
    ob += f'<p id="inga" hidden>{"Inga ord hittades." if not l else "No words found."}</p>'
    skriv('ordbank.html', sida('ordbank.html', t('ordbank', l), ob, l, 'bla', 'ordbank.html'))

    # Övningar
    ov = (sti + f'<h1>{t("ovningar", l)}</h1><p class="ingress">{t("ov_ingress", l)}</p>'
          '<ul class="ovningar" id="ovningar"></ul><div id="ovning" aria-live="polite"></div>')
    skriv('ovningar.html', sida('ovningar.html', t('ovningar', l), ov, l, 'mint', 'ovningar.html', ('ord-data.js', 'ova.js')))

    # Min röst
    if not l:
        mr = sti + f'''<h1>{t("minrost", l)}</h1><p class="ingress">{t("mr_ingress", l)}</p>
<section class="rostkort">
<label for="text" class="dold">Det jag vill säga</label>
<textarea id="text" rows="4" placeholder="Skriv här …" lang="sv"></textarea>
<div class="rad"><button class="knapp stor-knapp" id="las">🔊 Läs upp</button><button class="knapp ljus" id="stopp">■ Stopp</button>
<button class="knapp ljus" id="visa">⛶ Visa stort</button><button class="knapp ljus" id="spara">☆ Spara som snabbfras</button><button class="knapp ljus" id="rensa">Rensa</button></div>
<details class="installningar"><summary>Röst och hastighet</summary>
<div class="rad"><label>Röst <select id="rost"></select></label><label>Hastighet <input id="fart" type="range" min="0.6" max="1.4" step="0.1" value="0.9"></label></div>
<p class="liten" id="rostinfo"></p></details>
</section>
<h2>Snabbfraser</h2><p class="liten">Tryck på en fras så läses den upp direkt. Dina egna fraser sparas bara på den här datorn.</p>
<ul class="fraser" id="fraser"></ul>
<div id="storvy" class="storvy" hidden role="dialog" aria-modal="true" aria-label="Text i stort format"><p id="stortext"></p><button class="knapp" id="stang">Stäng</button></div>'''
    else:
        mr = sti + f'''<h1>{t("minrost", l)}</h1><p class="ingress">{t("mr_ingress", l)}</p>
<section class="rostkort">
<label for="text" class="dold">What I want to say</label>
<textarea id="text" rows="4" placeholder="Write here …"></textarea>
<div class="rad"><button class="knapp stor-knapp" id="las">🔊 Read aloud</button><button class="knapp ljus" id="stopp">■ Stop</button>
<button class="knapp ljus" id="visa">⛶ Show large</button><button class="knapp ljus" id="spara">☆ Save as quick phrase</button><button class="knapp ljus" id="rensa">Clear</button></div>
<details class="installningar"><summary>Voice and speed</summary>
<div class="rad"><label>Voice <select id="rost"></select></label><label>Speed <input id="fart" type="range" min="0.6" max="1.4" step="0.1" value="0.9"></label></div>
<p class="liten" id="rostinfo"></p></details>
</section>
<h2>Quick phrases</h2><p class="liten">Press a phrase to hear it straight away. Your own phrases are only saved on this computer. The ready-made phrases are in Swedish.</p>
<ul class="fraser" id="fraser"></ul>
<div id="storvy" class="storvy" hidden role="dialog" aria-modal="true" aria-label="Large text"><p id="stortext"></p><button class="knapp" id="stang">Close</button></div>'''
    skriv('min-rost.html', sida('min-rost.html', t('minrost', l), mr, l, 'terra', 'min-rost.html', ('ord-data.js', 'rost.js')))

    # För lärare
    rader = ''.join(
        f'<tr><td lang="en">{e(visa_ord(o))}</td>'
        + ''.join(f'<td><code>{o["id"]}-{v}.m4a</code> {"✅" if ljudfil(o["id"], v) else "<span class=sakn>–</span>"}</td>' for v in ('us', 'uk'))
        + '</tr>' for o in ORD)
    if not l:
        la = sti + f'''<h1>{t("larare", l)}</h1><p class="ingress">{t("la_ingress", l)}</p>
<ol class="steg">
<li><h2>Spela in</h2><p>Läs in ett ord per inspelning med telefonens röstmemo (iPhone: Röstmemon). Säg bara ordet, en gång, tydligt. Den amerikanska läraren läser kolumnen 🇺🇸 och den brittiska läraren kolumnen 🇬🇧.</p></li>
<li><h2>Döp filen</h2><p>Döp varje fil exakt enligt tabellen nedan, till exempel <code>water-us.m4a</code> och <code>water-uk.m4a</code>. Små bokstäver, inga mellanslag. Röstmemon sparar som .m4a, vilket fungerar både på Chromebook och i Safari. .mp3 går också bra.</p></li>
<li><h2>Lägg in filerna</h2><p>Filerna läggs i mappen <code>ljud/</code> på webbplatsen. Skicka dem till Nikola (eller till Claude i projektet), så läggs de in och knapparna blir aktiva.</p></li>
</ol>
<h2>Inspelningar ({inspelade} av {2 * len(ORD)})</h2>
<div class="tabell"><table><thead><tr><th>Ord</th><th>🇺🇸 Amerikanskt</th><th>🇬🇧 Brittiskt</th></tr></thead><tbody>{rader}</tbody></table></div>'''
    else:
        la = sti + f'''<h1>{t("larare", l)}</h1><p class="ingress">{t("la_ingress", l)}</p>
<ol class="steg">
<li><h2>Record</h2><p>Record one word per recording with the phone's voice memo app. Just say the word, once, clearly. The American teacher reads the 🇺🇸 column and the British teacher the 🇬🇧 column.</p></li>
<li><h2>Name the file</h2><p>Name each file exactly as in the table below, for example <code>water-us.m4a</code> and <code>water-uk.m4a</code>. Lower case, no spaces. Voice memos are saved as .m4a, which works on Chromebook and in Safari. .mp3 is fine too.</p></li>
<li><h2>Add the files</h2><p>The files go in the <code>ljud/</code> folder of the website. Send them to Nikola and the buttons become active.</p></li>
</ol>
<h2>Recordings ({inspelade} of {2 * len(ORD)})</h2>
<div class="tabell"><table><thead><tr><th>Word</th><th>🇺🇸 American</th><th>🇬🇧 British</th></tr></thead><tbody>{rader}</tbody></table></div>'''
    skriv('larare.html', sida('larare.html', t('larare', l), la, l, 'gul', 'larare.html'))

def main():
    os.makedirs(LJUD, exist_ok=True)
    data_js()
    bygg(0); bygg(1)
    n = sum(1 for o in ORD for v in ('us', 'uk') if ljudfil(o['id'], v))
    print(f'Byggt: {len(ORD)} ord, {n} inspelningar, {len(FRASER)} snabbfraser, {len(FILER)} sidor x 2 språk.')

if __name__ == '__main__':
    main()
