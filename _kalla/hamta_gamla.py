#!/usr/bin/env python3
"""Hämtar bilderna från gamla DDBSiS (Google Sites) till bilder/gamla/<sida>/ och listan till gamla/data.json.
Körs i GitHub Actions, eftersom Googles bildserver inte nås från Claudes miljö. Nikola bad om kopieringen 2026-12-11."""
import json, os, re, urllib.request, urllib.parse, unicodedata
from html.parser import HTMLParser

BAS = 'https://ddbsis.skola.malmo.se'
SIDOR = ["/startsida/verktyg/mätverktyg", "/startsida/verktyg/slagverktyg", "/startsida/verktyg/filar-raspar",
 "/startsida/verktyg/sågar", "/startsida/verktyg/träbearbetningsverktyg", "/startsida/verktyg/mejslar",
 "/startsida/verktyg/tänger", "/startsida/verktyg/saxar", "/startsida/verktyg/elverktyg", "/startsida/verktyg/andra-verktyg",
 "/startsida/redskap", "/startsida/material/trämaterial", "/startsida/material/metalmaterial",
 "/startsida/material/spik-skruv-beslag", "/startsida/material/övriga-material", "/startsida/material/textila-material/tyger",
 "/startsida/material/textila-material/fiber", "/startsida/hantverkstekniker/sågning", "/startsida/säkerhet-och-skydd"]
VOID = {'img', 'br', 'meta', 'link', 'input', 'hr', 'source', 'area', 'base', 'col', 'embed', 'param', 'track', 'wbr'}
UA = {'User-Agent': 'Mozilla/5.0 (ddbsis-flytt)'}

def slug(s):
    s = unicodedata.normalize('NFKD', s.lower()).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-') or 'bild'

class Hand(HTMLParser):
    def __init__(self):
        super().__init__(); self.stack = []; self.skip = 0; self.ev = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'img':
            if not self.skip: self.ev.append(('I', a.get('src') or a.get('data-src') or ''))
            return
        if tag in VOID: return
        hoppa = tag in ('nav', 'script', 'style') or a.get('role') == 'navigation'
        self.stack.append((tag, hoppa))
        if hoppa: self.skip += 1
    def handle_endtag(self, tag):
        if tag in VOID: return
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                for t, h in self.stack[i:]:
                    if h: self.skip -= 1
                del self.stack[i:]; break
    def handle_data(self, d):
        t = d.strip()
        if t and not self.skip: self.ev.append(('T', t))

def hamta(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read(), r.headers.get('Content-Type', '')

def main():
    rot = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ut = {}
    for sida in SIDOR:
        html, _ = hamta(BAS + urllib.parse.quote(sida))
        p = Hand(); p.feed(html.decode('utf-8'))
        ev = p.ev
        s = next(i for i, e in enumerate(ev) if e == ('T', 'Hoppa till navigering'))
        e = next(i for i, e in enumerate(ev) if e[0] == 'T' and e[1].startswith('Örtagårdsskolan'))
        seg = ev[s + 1:e][2:]  # två logotypbilder bort
        poster, cur = [], None
        for typ, v in seg[2:]:
            if typ == 'I':
                cur = {'url': re.sub(r'=w\d+$', '', v), 'text': ''}; poster.append(cur)
            elif v != 'Tillbaka' and cur is not None:
                cur['text'] = (cur['text'] + ' ' + v).strip()
        mapp = slug(sida.replace('/startsida', ''))
        os.makedirs(os.path.join(rot, 'bilder', 'gamla', mapp), exist_ok=True)
        for n, post in enumerate(poster, 1):
            try:
                data, ct = hamta(post['url'] + '=w800')
                ext = 'png' if 'png' in ct else 'webp' if 'webp' in ct else 'gif' if 'gif' in ct else 'jpg'
                fil = f"bilder/gamla/{mapp}/{n:02d}.{ext}"
                open(os.path.join(rot, fil), 'wb').write(data); post['fil'] = fil
            except Exception as ex:
                post['fel'] = str(ex)
            del post['url']
        ut[sida] = poster
        print(sida, len(poster), 'bilder')
    os.makedirs(os.path.join(rot, 'gamla'), exist_ok=True)
    json.dump(ut, open(os.path.join(rot, 'gamla', 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
