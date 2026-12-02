(async () => {
 const hit = [...document.querySelectorAll('line.link-hit')].find(l => l.__data__.target.id === 'Annie E. Casey Foundation');
 const a = hit.__data__.source, b = hit.__data__.target;
 const svg = document.getElementById('svg').getBoundingClientRect();
 // point 60% along the edge (no zoom transform yet)
 const x = svg.x + a.x + (b.x - a.x) * .6, y = svg.y + a.y + (b.y - a.y) * .6;
 const el = document.elementFromPoint(x, y);
 el.dispatchEvent(new MouseEvent('mousemove', {bubbles: true, clientX: x, clientY: y}));
 const co = document.querySelector('line.link-co');
 return { hitClass: el.getAttribute('class'), tip: document.getElementById('tip').innerText,
          coPointerEvents: getComputedStyle(co).pointerEvents }; })()
