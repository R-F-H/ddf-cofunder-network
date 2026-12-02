(() => {
 const hits = [...document.querySelectorAll('g.node circle.hit')];
 const rad = hits.map(h => h.getBoundingClientRect().width / 2);
 const dots = [...document.querySelectorAll('g.node circle.dot')].map(c => c.getBoundingClientRect().width / 2);
 return { touch: matchMedia('(pointer: coarse)').matches, minHitR: Math.min(...rad).toFixed(1), minDotR: Math.min(...dots).toFixed(1), n: hits.length }; })()
