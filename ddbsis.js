// DDBSiS: uppläsning med webbläsarens talsyntes och sökning bland alla begrepp.
(function () {
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  let rost = null;
  function valjRost() {
    const r = (window.speechSynthesis && speechSynthesis.getVoices()) || [];
    rost = r.find(v => /^sv/i.test(v.lang)) || null;
  }
  if (window.speechSynthesis) { valjRost(); speechSynthesis.onvoiceschanged = valjRost; }
  document.addEventListener('click', ev => {
    const b = ev.target.closest('.lyssna');
    if (!b || !window.speechSynthesis) return;
    speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(b.dataset.text);
    u.lang = 'sv-SE'; if (rost) u.voice = rost; u.rate = 0.9;
    speechSynthesis.speak(u);
  });
  // Sökning (begrepp.html)
  const lista = document.getElementById('traffar');
  if (!lista || !window.BEGREPP) return;
  const q = document.getElementById('q'), antal = document.getElementById('antal');
  const norm = s => s.toLowerCase().normalize('NFC');
  let del = '';
  q.value = new URLSearchParams(location.search).get('q') || '';
  function visa() {
    const t = norm(q.value.trim());
    const tr = window.BEGREPP.filter(b => (!del || b.d === del) && (!t || norm(b.n).includes(t) || norm(b.s).includes(t)));
    antal.textContent = tr.length + (tr.length === 1 ? ' begrepp' : ' begrepp') + (t ? ' för "' + q.value.trim() + '"' : '');
    lista.innerHTML = tr.map(b => {
      const forsta = b.n.replace(/^(en|ett)\s+/i, '').charAt(0).toUpperCase();
      const bild = b.b ? '<img src="' + esc(b.b) + '" alt="' + esc(b.n) + '" loading="lazy">'
        : '<div class="ingen-bild" role="img" aria-label="Bild saknas: ' + esc(b.n) + '"><span>' + esc(forsta) + '</span><small>Bild kommer</small></div>';
      return '<li class="kort">' + bild + '<div class="kt"><h3><a href="' + esc(b.u) + '">' + esc(b.n) + '</a></h3>' +
        '<span class="del">' + esc(b.d) + ' › ' + esc(b.s) + '</span>' +
        '<button class="lyssna" data-text="' + esc(b.n) + '" aria-label="Lyssna: ' + esc(b.n) + '">▶ Lyssna</button></div></li>';
    }).join('');
  }
  q.closest('form').addEventListener('submit', ev => { ev.preventDefault(); visa(); history.replaceState(null, '', '?q=' + encodeURIComponent(q.value)); });
  q.addEventListener('input', visa);
  document.querySelectorAll('.filter button').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('.filter button').forEach(x => x.classList.toggle('on', x === b));
    del = b.dataset.del; visa();
  }));
  visa();
})();
