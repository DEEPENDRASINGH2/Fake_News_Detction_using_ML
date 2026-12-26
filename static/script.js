const form = document.querySelector('#scan');
if (form) {
  const news = form.querySelector('textarea');
  const count = () => document.querySelector('#count').textContent = news.value.length + ' / 12,000';
  news.addEventListener('input', count);
  count();
  form.addEventListener('submit', event => {
    if (form.dataset.busy) return event.preventDefault();
    form.dataset.busy = '1';
    document.querySelector('#progress').textContent =
      event.submitter?.value === 'deep' ? 'Checking claims and sources…' : 'Scanning text…';
  });
  window.addEventListener('pageshow', () => {
    delete form.dataset.busy;
    document.querySelector('#progress').textContent = '';
  });
  document.querySelector('#print')?.addEventListener('click', () => window.print());
  let active;
  for (const button of document.querySelectorAll('[data-read]')) {
    button.disabled = !window.speechSynthesis;
    const label = button.textContent;
    button.onclick = () => {
      if (active) {
        speechSynthesis.cancel();
        const stop = active === button;
        active.textContent = active.dataset.label;
        active = null;
        if (stop) return;
      }
      const input = button.dataset.read === 'news';
      const text = input ? news.value : document.querySelector('#report').innerText;
      if (!text.trim()) return;
      const voice = new SpeechSynthesisUtterance(text);
      voice.lang = document.querySelector('#lang').selectedOptions[0].dataset.code;
      active = button;
      button.dataset.label = label;
      button.textContent = 'Stop reading';
      if (input) voice.onboundary = e => {
        if (news.value === text) news.setSelectionRange(e.charIndex,e.charIndex + (e.charLength || 1));
      };
      voice.onend = voice.onerror = () => {
        if (active === button) { button.textContent = label; active = null; }
      };
      if (input) news.focus();
      speechSynthesis.speak(voice);
    };
  }
  // Project a rotating Fibonacci sphere onto the canvas.
  const canvas = document.querySelector('canvas'), ctx = canvas.getContext('2d');
  let tilt = .35;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  canvas.onpointermove = e => tilt = e.offsetY / canvas.clientHeight * 2 - 1;
  function draw(t) {
    ctx.clearRect(0,0,480,360);
    for (let i=0; i<800; i++) {
      const y=1-2*i/800, r=Math.sqrt(1-y*y), a=i*2.399963+t/4500;
      const x=r*Math.cos(a), z=r*Math.sin(a);
      const h=y*Math.cos(tilt)-z*Math.sin(tilt), d=z*Math.cos(tilt)+y*Math.sin(tilt);
      ctx.fillStyle='rgba(0,105,94,'+(.55+.45*d)+')';
      ctx.beginPath(); ctx.arc(260+x*155,180+h*155,2.6+d,0,Math.PI*2); ctx.fill();
    }
    if (!reduced && canvas.clientWidth) requestAnimationFrame(draw);
  }
  draw(0);
}
