(async () => {
 const t = () => document.querySelector('#panel h2').textContent;
 const out = {};
 out.btns = [document.getElementById('btn-funders').textContent, document.getElementById('btn-programs').textContent];
 document.getElementById('btn-funders').click();
 out.list = t(); out.first3 = [...document.querySelectorAll('#panel li.link')].slice(0, 3).map(li => li.innerText.replace(/\s+/g, ' '));
 document.querySelector('#panel li.link').click();             // -> Mellon
 out.funder = t(); out.back1 = document.querySelector('#panel .back').textContent;
 document.querySelector('#panel li.link[data-program]').click(); // -> a program
 out.program = t(); out.back2 = document.querySelector('#panel .back').textContent;
 document.querySelectorAll('#panel li.link[data-funder]')[1].click(); // -> a co-funder
 out.funder2 = t();
 document.querySelector('#panel .back').click(); out.afterBack1 = t();
 document.querySelector('#panel .back').click(); out.afterBack2 = t();
 document.querySelector('#panel .back').click(); out.afterBack3 = t();
 out.noBackAtRoot = !document.querySelector('#panel .back');
 document.getElementById('btn-programs').click();
 out.plist = t(); out.groups = [...document.querySelectorAll('#panel li.grp')].map(x => x.textContent);
 return out; })()
