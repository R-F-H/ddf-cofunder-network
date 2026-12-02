(async () => {
 const q = s => document.querySelector(s);
 const sel = q('#prog'); sel.value = [...sel.options].find(o => o.text.startsWith('Humanity AI')).value; sel.dispatchEvent(new Event('change'));
 const lo = q('#lo'); lo.value = 2015; lo.dispatchEvent(new Event('input'));
 q('#btn-funders').click(); q('#panel li.link').click();
 const before = { dim: document.querySelectorAll('g.node.dim').length, out: document.querySelectorAll('g.node.out').length, panel: q('#panel').classList.contains('open'), lo: q('#ylo').textContent };
 q('#reset').click(); await new Promise(r => setTimeout(r, 700));
 return { before, after: { dim: document.querySelectorAll('g.node.dim').length, out: document.querySelectorAll('g.node.out').length,
   lit: document.querySelectorAll('g.node.lit').length, focus: document.querySelectorAll('g.node.focus').length,
   panel: q('#panel').classList.contains('open'), prog: sel.value, lo: q('#ylo').textContent, hi: q('#yhi').textContent,
   btnOn: document.querySelectorAll('.counts button.on').length } }; })()
