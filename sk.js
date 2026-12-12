// Språkkompassen: gemensamt. Uppspelning av lärarnas inspelningar (US/UK) och filter i ordbanken.
(function () {
  // En enda ljudspelare för hela sidan. Startas alltid av ett klick, så det fungerar i Safari och på Chromebook.
  const spelare = new Audio();
  spelare.preload = 'none';
  let aktiv = null;
  function klar() { if (aktiv) aktiv.classList.remove('spelar'); aktiv = null; }
  spelare.addEventListener('ended', klar);
  spelare.addEventListener('pause', klar);
  spelare.addEventListener('error', () => {
    // Filen gick inte att spela (t.ex. saknas): gör knappen grå.
    if (aktiv) { aktiv.disabled = true; aktiv.title = document.body.dataset.lang === 'en' ? 'Recording coming' : 'Inspelning kommer'; }
    klar();
  });
  window.spelaLjud = function (src, knapp) {
    if (aktiv === knapp && !spelare.paused) { spelare.pause(); return; }
    spelare.pause();
    klar();
    aktiv = knapp || null;
    if (aktiv) aktiv.classList.add('spelar');
    spelare.src = src;
    spelare.currentTime = 0;
    const p = spelare.play();
    if (p && p.catch) p.catch(() => {});
  };
  document.addEventListener('click', ev => {
    const b = ev.target.closest('button.ljud[data-src]');
    if (!b || b.disabled) return;
    window.spelaLjud(b.dataset.src, b);
  });

  // Ordbanken: filter och sökning
  const sok = document.getElementById('sokord');
  if (!sok) return;
  let typ = '';
  const norm = s => s.toLowerCase().normalize('NFC').trim();
  function visa() {
    const q = norm(sok.value);
    let antal = 0;
    document.querySelectorAll('.grupp').forEach(g => {
      let synliga = 0;
      g.querySelectorAll('.ordkort').forEach(k => {
        const ok = (!typ || k.dataset.typ === typ) && (!q || k.dataset.sok.includes(q));
        k.hidden = !ok; if (ok) synliga++;
      });
      g.hidden = !synliga; antal += synliga;
    });
    document.getElementById('inga').hidden = antal > 0;
  }
  sok.addEventListener('input', visa);
  document.querySelectorAll('.filter button').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('.filter button').forEach(x => x.classList.toggle('on', x === b));
    typ = b.dataset.typ; visa();
  }));
})();
