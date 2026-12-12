// Språkkompassen: övningar med orden i ordbanken (flerval, 10 frågor per omgång).
(function () {
  const ORD = window.ORD || [];
  const en = document.body.dataset.lang === 'en';
  const upp = document.body.dataset.upp || '';
  const L = en ? {
    fraga: 'Question', av: 'of', ratt: 'Correct!', fel: 'Not quite. The answer is', nasta: 'Next', igen: 'Play again', tillbaka: 'All exercises',
    resultat: (r, n) => `You got ${r} of ${n} right.`, spela: '▶ Play again', us: '🇺🇸 American', uk: '🇬🇧 British',
    behover: 'Needs at least 4 words with recordings.', bild: 'Which word fits the picture?', svq: 'What is this in English?',
    usuk: 'Is this word American or British?', hor: 'Listen. Which word do you hear?'
  } : {
    fraga: 'Fråga', av: 'av', ratt: 'Rätt!', fel: 'Inte riktigt. Svaret är', nasta: 'Nästa', igen: 'Spela igen', tillbaka: 'Alla övningar',
    resultat: (r, n) => `Du fick ${r} av ${n} rätt.`, spela: '▶ Spela igen', us: '🇺🇸 Amerikanskt', uk: '🇬🇧 Brittiskt',
    behover: 'Behöver minst 4 ord med inspelningar.', bild: 'Vilket ord passar bilden?', svq: 'Vad heter det på engelska?',
    usuk: 'Är ordet amerikanskt eller brittiskt?', hor: 'Lyssna. Vilket ord hör du?'
  };
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const blanda = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const visaOrd = o => o.us === o.uk ? o.us : o.us + ' / ' + o.uk;
  const medLjud = ORD.filter(o => o.a && (o.a.us || o.a.uk));
  const olika = ORD.filter(o => o.us !== o.uk);

  function flerval(ratt, pool) {
    const andra = blanda(pool.filter(o => o.id !== ratt.id)).slice(0, 3);
    return blanda([ratt].concat(andra)).map(o => ({ text: visaOrd(o), ratt: o.id === ratt.id, lang: 'en' }));
  }
  const OVNINGAR = [
    { id: 'bild', namn: en ? 'Picture and word' : 'Bild och ord', text: en ? 'See a picture, choose the English word.' : 'Se en bild och välj det engelska ordet.',
      ok: () => ORD.length >= 4, fragor: () => blanda(ORD).slice(0, 10).map(o => ({ q: L.bild, stor: o.e, alt: flerval(o, ORD) })) },
    { id: 'sv', namn: en ? 'Swedish to English' : 'Svenska till engelska', text: en ? 'Read the Swedish word, choose the English.' : 'Läs det svenska ordet och välj det engelska.',
      ok: () => ORD.length >= 4, fragor: () => blanda(ORD).slice(0, 10).map(o => ({ q: L.svq, stor: o.sv, storLang: 'sv', alt: flerval(o, ORD) })) },
    { id: 'usuk', namn: en ? 'US or UK?' : 'US eller UK?', text: en ? 'Decide if a word is American or British.' : 'Avgör om ordet är amerikanskt eller brittiskt.',
      ok: () => olika.length >= 2, fragor: () => blanda(olika).slice(0, 10).map(o => {
        const v = Math.random() < .5 ? 'us' : 'uk';
        return { q: L.usuk, stor: o[v], storLang: 'en', liten: o.e + ' ' + o.sv,
          alt: [{ text: L.us, ratt: v === 'us' }, { text: L.uk, ratt: v === 'uk' }] };
      }) },
    { id: 'hor', namn: en ? 'Listen and choose' : 'Lyssna och välj', text: en ? 'Hear a teacher say a word, choose the right one.' : 'Hör en lärare säga ett ord och välj rätt.',
      ok: () => medLjud.length >= 4, fragor: () => blanda(medLjud).slice(0, 10).map(o => {
        const v = o.a.us && o.a.uk ? (Math.random() < .5 ? 'us' : 'uk') : (o.a.us ? 'us' : 'uk');
        const alt = blanda([o].concat(blanda(ORD.filter(x => x.id !== o.id)).slice(0, 3))).map(x => ({ text: x[v], ratt: x.id === o.id, lang: 'en' }));
        return { q: L.hor, ljud: upp + o.a[v], alt };
      }) },
  ];

  const lista = document.getElementById('ovningar'), yta = document.getElementById('ovning');
  if (!lista) return;
  lista.innerHTML = OVNINGAR.map(o => `<li><button data-id="${o.id}"${o.ok() ? '' : ' disabled'}><b>${esc(o.namn)}</b><span>${esc(o.ok() ? o.text : L.behover)}</span></button></li>`).join('');
  lista.addEventListener('click', ev => {
    const b = ev.target.closest('button[data-id]');
    if (b && !b.disabled) starta(OVNINGAR.find(o => o.id === b.dataset.id));
  });

  function starta(ov) {
    const fr = ov.fragor();
    let i = 0, poang = 0;
    lista.hidden = true;
    function visa() {
      const f = fr[i];
      yta.innerHTML = `<div class="ovkort"><p class="ovnr">${esc(ov.namn)} · ${L.fraga} ${i + 1} ${L.av} ${fr.length}</p>
        <p class="ovq">${esc(f.q)}</p>
        ${f.stor ? `<p class="stor"${f.storLang ? ` lang="${f.storLang}"` : ''}>${esc(f.stor)}</p>` : ''}
        ${f.liten ? `<p class="liten">${esc(f.liten)}</p>` : ''}
        ${f.ljud ? `<p><button class="knapp" id="spelaigen">${L.spela}</button></p>` : ''}
        <div class="alt">${f.alt.map((a, k) => `<button data-k="${k}"${a.lang ? ` lang="${a.lang}"` : ''}>${esc(a.text)}</button>`).join('')}</div>
        <div class="svar" id="svar"></div></div>`;
      if (f.ljud) {
        const sb = document.getElementById('spelaigen');
        sb.onclick = () => window.spelaLjud(f.ljud, sb);
        window.spelaLjud(f.ljud, sb);
      }
      yta.querySelectorAll('.alt button').forEach(b => b.onclick = () => {
        const a = f.alt[+b.dataset.k];
        yta.querySelectorAll('.alt button').forEach(x => { x.disabled = true; if (f.alt[+x.dataset.k].ratt) x.classList.add('ratt'); });
        if (a.ratt) poang++; else b.classList.add('fel');
        const facit = f.alt.find(x => x.ratt).text;
        document.getElementById('svar').innerHTML = `<p><strong>${a.ratt ? L.ratt : L.fel + ' ' + esc(facit) + '.'}</strong></p><button class="knapp" id="nasta">${L.nasta} →</button>`;
        const n = document.getElementById('nasta'); n.focus();
        n.onclick = () => { i++; i < fr.length ? visa() : slut(); };
      });
      yta.querySelector('.alt button').focus();
    }
    function slut() {
      const stj = '★'.repeat(Math.round(poang / fr.length * 5)) + '☆'.repeat(5 - Math.round(poang / fr.length * 5));
      yta.innerHTML = `<div class="ovkort"><p class="ovnr">${esc(ov.namn)}</p><p class="stor" aria-hidden="true">${stj}</p><p>${L.resultat(poang, fr.length)}</p>
        <div class="rad"><button class="knapp" id="igen">${L.igen}</button><button class="knapp ljus" id="tillbaka">${L.tillbaka}</button></div></div>`;
      document.getElementById('igen').onclick = () => starta(ov);
      document.getElementById('tillbaka').onclick = () => { yta.innerHTML = ''; lista.hidden = false; lista.querySelector('button').focus(); };
      document.getElementById('igen').focus();
    }
    visa();
  }
})();
