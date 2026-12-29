// Run from the repository root with playwright-core and Chrome installed.
const {chromium}=require('playwright-core'), assert=require('node:assert/strict');
(async()=>{
const b=await chromium.launch({channel:'chrome'});
try{
for(const width of [1120,390,320]){
const p=await b.newPage({viewport:{width,height:980}}),errors=[];
p.setDefaultTimeout(2600);
p.on('pageerror',e=>errors.push(e.message));
p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
await p.goto('file://'+process.cwd()+'/examples/checkout.html');
const el=s=>p.locator(s), click=s=>el(s).first().click(), count=s=>el(s).count();
async function checkWidth(){
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),width)
}
await checkWidth();
assert.equal(await count('details[open]'),0);
assert(await el('.risk').isVisible());
assert((await el('.risk').boundingBox()).y<600);
await click('#understand summary');
assert.equal(await el('#maps').isVisible(),width>680);
await click('#fold');
assert.equal(await el('#maps').isVisible(),width<=680);
await p.getByText('Jump to risk').click();
assert.match(await el('figure:visible > code').textContent(),/pricing.py:8/);
assert.equal(await el('progress').getAttribute('value'),'2');
await p.keyboard.press('ArrowRight');
assert.equal(await el('progress').getAttribute('value'),'3');
await p.keyboard.press('ArrowLeft');
assert.equal(await el('progress').getAttribute('value'),'2');
await click('#deep summary');
console.log(width,errors);
if(await el("#maps").isHidden()) await click("#fold");
await click('[data-view="0"]');
assert.equal(await count('#canvas svg path'),6);
await p.evaluate(()=>document.querySelector('.vertex b').textContent='Review instructions and cross-module dependency verification');
await click('#fit');
assert(await el('.vertex').first().evaluate(n=>n.scrollHeight<=n.clientHeight+1 && n.scrollWidth<=n.clientWidth+1));
await el('#understand summary').click();
await click('[data-open]');
assert.equal(await count('#files button:visible'),3);
await click('#files button');
assert.match(await el('#info').innerText(),/api.py/);
await click('[data-view="1"]');
assert.equal(await count('#cards button:visible'),4);
await click('[data-view="3"]');
assert.equal(await count('#actions button:visible'),4);
await click('[data-view="4"]');
assert.equal(await count('.message:visible'),6);
await checkWidth();
await click('#understand section:last-child > button');
assert.match(await el('#info').innerText(),/pricing.py/);
await click('#info button');
assert.match(await el('figure:visible').innerText(),/fee\(net\)/);
await checkWidth();
await click('#next');assert(await el('#next').isDisabled());
await click('#prev');await click('#prev');assert(await el('#prev').isDisabled());
await click('#deep summary');await click('#plus');
await click('#minus');await click('#fit');
await el('input[type=search]').fill('shipping.py');
assert.match(await el('#info').innerText(),/shipping.py/);
await click('button[data-step="0"]');
assert.match(await el('figure:visible').innerText(),/discounts.py/);
await el('input[type=checkbox]').first().check();
assert.equal(await count('.priority'),3);
await click('#deep summary');await click('#deep summary');
assert.equal(await count('input:checked'),1);
assert.deepEqual(errors,[]);
console.log(width,'passed');await p.close();
}
}finally{await b.close()}
})()
