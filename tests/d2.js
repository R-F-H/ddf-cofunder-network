(async () => { const n = [...document.querySelectorAll('g.node')].find(g => g.__data__.id === 'Andrew W. Mellon Foundation');
 const r = n.querySelector('circle').getBoundingClientRect();
 n.dispatchEvent(new MouseEvent('mousemove', {bubbles: true, clientX: r.x + r.width/2, clientY: r.y + r.height/2}));
 return { cursor: getComputedStyle(n).cursor, tip: document.getElementById('tip').innerText, hint: document.querySelector('header .hint').innerText }; })()
