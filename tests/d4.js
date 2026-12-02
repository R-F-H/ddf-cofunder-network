(async () => {
 const sel = document.getElementById('prog');
 sel.value = [...sel.options].find(o => o.text.startsWith('Tribal Nations')).value;
 sel.dispatchEvent(new Event('change'));
 const lit = [...document.querySelectorAll('g.node')].filter(g => !g.classList.contains('dim')).map(g => g.__data__.id);
 const r1 = { panel: document.querySelector('#panel h2').textContent, lit: lit.length };
 document.getElementById('play').click();
 await new Promise(r => setTimeout(r, 1300));
 const r2 = { big: document.getElementById('bigyear').textContent, bigShown: document.getElementById('bigyear').classList.contains('show'),
   out: document.querySelectorAll('g.node.out').length, btn: document.getElementById('play').textContent };
 return { r1, r2 }; })()
