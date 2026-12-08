(() => {
  const root = document.documentElement, toc = document.getElementById('toc'), menu = document.getElementById('menu');
  const saved = localStorage.getItem('theme');
  if (saved) root.dataset.theme = saved;
  document.getElementById('theme').addEventListener('click', () => {
    const next = root.dataset.theme === 'dark' ? 'light' : 'dark';
    root.dataset.theme = next; localStorage.setItem('theme', next);
  });
  menu.addEventListener('click', () => menu.setAttribute('aria-expanded', toc.classList.toggle('open')));
  toc.addEventListener('click', e => { if (e.target.tagName === 'A') { toc.classList.remove('open'); menu.setAttribute('aria-expanded', 'false'); } });

  document.querySelectorAll('pre').forEach(pre => {
    const b = document.createElement('button');
    b.className = 'copy'; b.type = 'button'; b.textContent = 'Copy';
    b.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(pre.querySelector('code').innerText); b.textContent = 'Copied'; }
      catch { b.textContent = 'Press Cmd+C'; }
      setTimeout(() => (b.textContent = 'Copy'), 1500);
    });
    pre.appendChild(b);
  });

  const items = [...document.querySelectorAll('#gl dt')].map(dt => ({ dt, dd: dt.nextElementSibling }));
  const empty = document.getElementById('gempty');
  document.getElementById('gsearch').addEventListener('input', e => {
    const q = e.target.value.trim().toLowerCase(); let shown = 0;
    items.forEach(({ dt, dd }) => {
      const hit = !q || (dt.textContent + dd.textContent).toLowerCase().includes(q);
      dt.hidden = dd.hidden = !hit; if (hit) shown++;
    });
    empty.hidden = shown > 0;
  });

  const links = [...toc.querySelectorAll('ol > li > a')];
  const io = new IntersectionObserver(es => es.forEach(en => {
    if (en.isIntersecting) links.forEach(a => a.classList.toggle('active', a.hash === '#' + en.target.id));
  }), { rootMargin: '-20% 0px -70% 0px' });
  document.querySelectorAll('main section').forEach(s => io.observe(s));

  // Source-code viewer (data comes from js/code-data.js)
  const files = window.PROJECT_FILES, groups = window.PROJECT_GROUPS, host = document.getElementById('codeviewer');
  if (files && groups && host) {
    const mk = (tag, cls, txt) => { const n = document.createElement(tag); if (cls) n.className = cls; if (txt) n.textContent = txt; return n; };
    const copy = async (text, btn) => {
      const label = btn.dataset.l;
      try { await navigator.clipboard.writeText(text); btn.textContent = 'Copied'; } catch { btn.textContent = 'Copy failed'; }
      setTimeout(() => (btn.textContent = label), 1500);
    };
    const tabs = mk('div', 'tabs'), list = mk('div', 'filelist'), bar = mk('div', 'bar'), name = mk('span', 'fname'),
      btnFile = mk('button', 'cbtn', 'Copy file'), btnAll = mk('button', 'cbtn'), pre = mk('pre', 'viewpre'), code = mk('code');
    tabs.setAttribute('role', 'tablist'); btnFile.type = btnAll.type = 'button'; btnFile.dataset.l = 'Copy file';
    pre.tabIndex = 0; pre.appendChild(code); bar.append(name, btnFile, btnAll); host.append(tabs, list, bar, pre);
    let g = groups[0], f = g.files[0];
    const show = () => {
      tabs.querySelectorAll('button').forEach(b => { const on = b.dataset.id === g.id; b.setAttribute('aria-selected', on); b.classList.toggle('on', on); });
      list.replaceChildren(...g.files.map(p => {
        const b = mk('button', p === f ? 'on' : '', p.split('/').pop()); b.type = 'button'; b.title = p;
        b.addEventListener('click', () => { f = p; show(); }); return b;
      }));
      code.textContent = files[f];
      name.textContent = f + ' (' + files[f].split('\n').length + ' lines)';
      btnAll.dataset.l = 'Copy all ' + g.label.toLowerCase(); btnAll.textContent = btnAll.dataset.l;
      document.querySelectorAll('#toc .sub a').forEach(a => a.classList.toggle('active', a.hash === '#code-' + g.id));
    };
    groups.forEach(x => {
      const b = mk('button', '', x.label); b.type = 'button'; b.dataset.id = x.id; b.setAttribute('role', 'tab');
      b.addEventListener('click', () => { g = x; f = x.files[0]; show(); history.replaceState(null, '', '#code-' + x.id); });
      tabs.appendChild(b);
    });
    btnFile.addEventListener('click', () => copy(files[f], btnFile));
    btnAll.addEventListener('click', () => copy(g.files.map(p => '==== ' + p + ' ====\n' + files[p]).join('\n\n'), btnAll));
    const fromHash = () => {
      const m = location.hash.match(/^#code-(\w+)$/), t = m && groups.find(x => x.id === m[1]);
      if (t) { g = t; f = t.files[0]; show(); document.getElementById('code').scrollIntoView(); }
    };
    show(); fromHash(); window.addEventListener('hashchange', fromHash);
  }
})();
