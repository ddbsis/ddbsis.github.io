// Språkkompassen: Min röst. Skriv text som läses upp med webbläsarens talsyntes.
// Egna snabbfraser och inställningar sparas bara i webbläsaren (localStorage). Inget skickas någonstans.
(function () {
  const en = document.body.dataset.lang === 'en';
  const $ = id => document.getElementById(id);
  const text = $('text'), fraserEl = $('fraser'), rostVal = $('rost'), fart = $('fart'), info = $('rostinfo');
  const NYCKEL = 'sk-minrost';
  const L = en ? { ta: 'Remove', egen: 'Your phrase', ingenRost: 'This browser cannot read text aloud. Try Chrome or Safari.',
                   ingenSv: 'No Swedish voice found on this computer. The text is read with the default voice.', sparad: 'Saved!', std: 'Default voice' }
               : { ta: 'Ta bort', egen: 'Egen fras', ingenRost: 'Den här webbläsaren kan inte läsa upp text. Prova Chrome eller Safari.',
                   ingenSv: 'Ingen svensk röst hittades på den här datorn. Texten läses med standardrösten.', sparad: 'Sparad!', std: 'Standardröst' };
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));

  let spar = {};
  try { spar = JSON.parse(localStorage.getItem(NYCKEL)) || {}; } catch (e) { spar = {}; }
  spar.egna = spar.egna || [];
  const spara = () => { try { localStorage.setItem(NYCKEL, JSON.stringify(spar)); } catch (e) {} };
  if (spar.fart) fart.value = spar.fart;
  if (spar.utkast) text.value = spar.utkast;

  // Röster: visa svenska röster först, sedan engelska.
  const tal = window.speechSynthesis;
  let roster = [];
  function laddaRoster() {
    if (!tal) { info.textContent = L.ingenRost; return; }
    const alla = tal.getVoices();
    roster = alla.filter(v => /^sv/i.test(v.lang)).concat(alla.filter(v => /^en/i.test(v.lang)));
    rostVal.innerHTML = roster.length ? roster.map((v, i) => `<option value="${i}">${esc(v.name)} (${esc(v.lang)})</option>`).join('')
                                      : `<option value="">${L.std}</option>`;
    const sparadI = roster.findIndex(v => v.name === spar.rost);
    if (sparadI >= 0) rostVal.value = sparadI;
    info.textContent = alla.length && !alla.some(v => /^sv/i.test(v.lang)) ? L.ingenSv : '';
  }
  if (tal) { laddaRoster(); tal.onvoiceschanged = laddaRoster; } else laddaRoster();
  rostVal.onchange = () => { const v = roster[+rostVal.value]; spar.rost = v ? v.name : ''; spara(); };
  fart.onchange = () => { spar.fart = fart.value; spara(); };

  function las(s) {
    s = (s || '').trim();
    if (!s || !tal) return;
    tal.cancel();
    const v = roster[+rostVal.value];
    // Chrome avbryter ibland långa texter: dela upp i meningar.
    (s.match(/[^.!?\n]+[.!?]*/g) || [s]).map(x => x.trim()).filter(Boolean).forEach(del => {
      const u = new SpeechSynthesisUtterance(del);
      u.lang = v ? v.lang : 'sv-SE';
      if (v) u.voice = v;
      u.rate = +fart.value;
      tal.speak(u);
    });
  }
  $('las').onclick = () => las(text.value);
  $('stopp').onclick = () => tal && tal.cancel();
  $('rensa').onclick = () => { text.value = ''; spar.utkast = ''; spara(); text.focus(); };
  text.addEventListener('input', () => { spar.utkast = text.value; spara(); });
  // Ctrl/Cmd + Enter läser upp
  text.addEventListener('keydown', ev => { if (ev.key === 'Enter' && (ev.ctrlKey || ev.metaKey)) { ev.preventDefault(); las(text.value); } });

  // Visa stort: texten fyller skärmen, för att visa för någon utan ljud.
  const storvy = $('storvy');
  $('visa').onclick = () => { if (!text.value.trim()) return; $('stortext').textContent = text.value; storvy.hidden = false; $('stang').focus(); };
  $('stang').onclick = () => { storvy.hidden = true; $('visa').focus(); };
  document.addEventListener('keydown', ev => { if (ev.key === 'Escape' && !storvy.hidden) $('stang').click(); });

  // Snabbfraser
  function rita() {
    const std = (window.FRASER || []).map(f => `<li><button class="fras" data-t="${esc(f)}" lang="sv">${esc(f)}</button></li>`);
    const egna = spar.egna.map((f, i) => `<li class="egen"><button class="fras" data-t="${esc(f)}">${esc(f)}</button>` +
      `<button class="tabort" data-i="${i}" aria-label="${L.ta}: ${esc(f)}" title="${L.ta}">×</button></li>`);
    fraserEl.innerHTML = egna.concat(std).join('');
  }
  fraserEl.addEventListener('click', ev => {
    const f = ev.target.closest('.fras'), t = ev.target.closest('.tabort');
    if (f) las(f.dataset.t);
    if (t) { spar.egna.splice(+t.dataset.i, 1); spara(); rita(); }
  });
  $('spara').onclick = () => {
    const s = text.value.trim();
    if (!s || spar.egna.includes(s)) return;
    spar.egna.unshift(s); spara(); rita();
    const b = $('spara'), gammal = b.textContent; b.textContent = '★ ' + L.sparad; setTimeout(() => b.textContent = gammal, 1500);
  };
  rita();
})();
