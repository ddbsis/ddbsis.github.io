// DDBSiS: interaktiva begreppsövningar. Läser alla begrepp från begrepp-data.js.
// Fel svar sparas i webbläsaren ('ddbsis-svara') och kan övas igen under "Mina svåra ord".
(function () {
  const yta = document.getElementById('ovning');
  if (!yta || !window.BEGREPP) return;
  const ALLA = window.BEGREPP;
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const blanda = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const utan = n => n.replace(/^(en|ett)\s+/i, '');
  const art = n => (n.match(/^(en|ett)\s/i) || [])[1];
  const stor = s => s.charAt(0).toUpperCase() + s.slice(1);
  const NYCKEL = 'ddbsis-svara';
  const svara = () => { try { return JSON.parse(localStorage.getItem(NYCKEL)) || []; } catch (e) { return []; } };
  const spara = l => { try { localStorage.setItem(NYCKEL, JSON.stringify(l.slice(-40))); } catch (e) {} };
  function sag(t) {
    if (!window.speechSynthesis) return;
    speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(t); u.lang = 'sv-SE'; u.rate = 0.9;
    const v = speechSynthesis.getVoices().find(v => /^sv/i.test(v.lang)); if (v) u.voice = v;
    speechSynthesis.speak(u);
  }
  function andra(b, n, f) { return blanda(ALLA.filter(x => x.n !== b.n && f(x))).slice(0, n); }

  // Varje övning ger en fråga: {fraga (html), alt: [text], ratt: index, begrepp, efter (html, valfritt), lyssna}
  const OVN = {
    enett: { namn: 'En eller ett?', info: 'Välj rätt artikel till ordet.',
      pool: () => ALLA.filter(b => art(b.n)),
      fraga: b => ({ fraga: '<p class="stor">… ' + esc(utan(b.n)) + '</p>', alt: ['en', 'ett'], ratt: art(b.n).toLowerCase() === 'en' ? 0 : 1, lyssna: b.n }) },
    grupp: { namn: 'Vilken grupp?', info: 'Var hör begreppet hemma?',
      pool: () => ALLA,
      fraga: b => { const g = blanda([...new Set(ALLA.map(x => x.s))].filter(s => s !== b.s)).slice(0, 3); const alt = blanda([b.s, ...g]);
        return { fraga: '<p class="stor">' + esc(b.n) + '</p><p>Var hör det hemma?</p>', alt, ratt: alt.indexOf(b.s), lyssna: b.n }; } },
    lyssna: { namn: 'Lyssna och välj', info: 'Lyssna på ordet och välj rätt.',
      pool: () => ALLA,
      fraga: b => { const o = andra(b, 3, x => x.d === b.d); const alt = blanda([b, ...o]).map(x => x.n);
        return { fraga: '<p><button class="knapp spela" type="button">▶ Lyssna igen</button></p><p>Vilket ord hörde du?</p>', alt, ratt: alt.indexOf(b.n), lyssna: b.n, auto: true }; } },
    udda: { namn: 'Vilken passar inte in?', info: 'Tre ord hör ihop. Hitta det fjärde.',
      pool: () => { const s = {}; ALLA.forEach(x => (s[x.s] = s[x.s] || []).push(x)); return ALLA.filter(x => s[x.s].length >= 4); },
      fraga: b => { const sam = andra(b, 2, x => x.s === b.s); const udda = andra(b, 1, x => x.d !== b.d)[0] || andra(b, 1, x => x.s !== b.s)[0];
        const alt = blanda([b, ...sam, udda]); return { fraga: '<p>Vilket ord passar inte in?</p>', alt: alt.map(x => x.n), ratt: alt.indexOf(udda),
          efter: esc(stor(utan(udda.n))) + ' hör till ' + esc(udda.s.toLowerCase()) + '. De andra hör till ' + esc(b.s.toLowerCase()) + '.', begrepp: udda }; } },
    bild: { namn: 'Vad heter det?', info: 'Titta på bilden och välj rätt namn.',
      pool: () => ALLA.filter(b => b.b),
      fraga: b => { const o = andra(b, 3, x => x.s === b.s || x.d === b.d); const alt = blanda([b, ...o]).map(x => x.n);
        return { fraga: '<img class="ovbild" src="' + esc(b.b) + '" alt="Bild av ett begrepp">', alt, ratt: alt.indexOf(b.n), lyssna: b.n }; } },
  };

  const meny = document.getElementById('ovningar');
  const tillgangliga = Object.entries(OVN).filter(([, o]) => o.pool().length >= 8);
  meny.innerHTML = tillgangliga.map(([id, o]) => '<li><button type="button" data-ov="' + id + '"><b>' + esc(o.namn) + '</b><span>' + esc(o.info) + '</span></button></li>').join('') +
    '<li><button type="button" data-ov="svara"><b>Mina svåra ord</b><span id="svara-antal"></span></button></li>';
  const svaraInfo = () => { const n = svara().length; document.getElementById('svara-antal').textContent = n ? n + ' ord att öva på igen' : 'Ord du svarar fel på samlas här'; };
  svaraInfo();

  let ovn, fragor, nr, poang;
  function starta(id) {
    if (id === 'svara') {
      const l = svara(); if (!l.length) { yta.innerHTML = '<p class="kommer">Du har inga svåra ord än. Gör en övning först!</p>'; return; }
      const set = ALLA.filter(b => l.includes(b.n));
      ovn = OVN.grupp; fragor = blanda(set).slice(0, 10).map(b => ({ b, f: (art(b.n) && Math.random() < .5 ? OVN.enett : OVN.lyssna).fraga(b) }));
    } else {
      ovn = OVN[id]; fragor = blanda(ovn.pool()).slice(0, 10).map(b => ({ b, f: ovn.fraga(b) }));
    }
    nr = 0; poang = 0; visa();
    yta.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  function visa() {
    const { b, f } = fragor[nr];
    yta.innerHTML = '<div class="ovkort"><p class="ovnr">Fråga ' + (nr + 1) + ' av ' + fragor.length + ' · ' + poang + ' rätt</p>' + f.fraga +
      '<div class="alt">' + f.alt.map((a, i) => '<button type="button" data-i="' + i + '">' + esc(a) + '</button>').join('') + '</div><p class="svar" aria-live="polite"></p></div>';
    const sp = yta.querySelector('.spela'); if (sp) sp.onclick = () => sag(f.lyssna);
    if (f.auto) sag(f.lyssna);
    yta.querySelectorAll('.alt button').forEach(k => k.onclick = () => svar(+k.dataset.i));
  }
  function svar(i) {
    const { b, f } = fragor[nr];
    const ratt = i === f.ratt, knappar = yta.querySelectorAll('.alt button');
    knappar.forEach((k, j) => { k.disabled = true; if (j === f.ratt) k.classList.add('ratt'); else if (j === i) k.classList.add('fel'); });
    const ord = (f.begrepp || b).n; let l = svara().filter(x => x !== ord);
    if (ratt) { poang++; } else { l.push(ord); }
    spara(l); svaraInfo();
    yta.querySelector('.svar').innerHTML = (ratt ? '<b>Rätt!</b> ' : '<b>Inte riktigt.</b> ') + (f.efter || 'Rätt svar: ' + esc(f.alt[f.ratt]) + '.') +
      ' <a href="' + esc((f.begrepp || b).u) + '">Se begreppet</a>' + '<br><button type="button" class="knapp nasta">' + (nr + 1 < fragor.length ? 'Nästa' : 'Se resultat') + '</button>';
    if (f.lyssna && !f.auto) sag(f.lyssna);
    const n = yta.querySelector('.nasta'); n.focus(); n.onclick = () => { nr++; nr < fragor.length ? visa() : klar(); };
  }
  function klar() {
    yta.innerHTML = '<div class="ovkort"><h2>' + poang + ' av ' + fragor.length + ' rätt</h2><p>' +
      (poang === fragor.length ? 'Alla rätt, snyggt!' : 'Orden du svarade fel på finns under Mina svåra ord.') +
      '</p><p><button type="button" class="knapp igen">Gör igen</button></p></div>';
    yta.querySelector('.igen').onclick = () => starta(Object.keys(OVN).find(k => OVN[k] === ovn) || 'grupp');
  }
  meny.addEventListener('click', ev => { const k = ev.target.closest('button[data-ov]'); if (k) starta(k.dataset.ov); });
})();
