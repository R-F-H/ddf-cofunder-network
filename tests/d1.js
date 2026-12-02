(() => { const n = [...document.querySelectorAll('g.node')].find(g => g.__data__.id === 'Ford Foundation');
 n.dispatchEvent(new MouseEvent('click', {bubbles: true}));
 return { dim: document.querySelectorAll('g.node.dim').length, total: document.querySelectorAll('g.node').length,
   panel: document.getElementById('panel').classList.contains('open'), title: document.querySelector('#panel h2').textContent }; })()
