(() => {
  const one = selector => document.querySelector(selector);
  const all = selector => [...document.querySelectorAll(selector)];
  const labels = one('#explorer').dataset;
  const tabs = all('[data-view]'), nodes = all('.vertex'), cards = all('#cards button');
  const links = all('#relations div'), stops = all('[data-owner]');
  const canvas = one('#canvas'), port = one('#viewport'), svg = one('#canvas svg');
  const width = Math.max(...nodes.map(n => +n.dataset.col)) * 274 + 220;
  let zoom = 1, selected = -1, current = 0, height, half;
  const points = [];
  function layout() {
    if (!port.clientWidth) return;
    canvas.style.zoom = 1;
    nodes.forEach(n => n.style.height = 'auto');
    half = Math.ceil(Math.max(...nodes.map(n => n.offsetHeight)) / 2);
    height = (Math.max(...nodes.map(n => +n.dataset.row))+1)*(half*2+32);
    nodes.forEach((n,i)=>{
      const x = +n.dataset.col*274+110, y = +n.dataset.row*(half*2+32)+half+16;
      n.style.height = 2*half+'px';
      n.style.left = x-92+'px';
      n.style.top = y-half+'px';
      points[i] = {x,y};
    });
    canvas.style.width = width+'px';
    canvas.style.height = height+'px';
    svg.setAttribute('viewBox','0 0 '+width+' '+height);
    draw();
  }

  function draw() {
    if (!points.length) return;
    svg.replaceChildren();
    function shape(tag, attrs) {
      const el = document.createElementNS('http://www.w3.org/2000/svg', tag);
      for (const [key, value] of Object.entries(attrs)) el.setAttribute(key, value);
      svg.append(el);
    }
    for (const {dataset: {a, b}} of links) {
      const p = points[a], q = points[b];
      const active = selected === +a || selected === +b;
      const color = active ? '#087666' : '#8296ab';
      const dx = Math.sign(q.x-p.x), dy = Math.sign(q.y-p.y);
      const x = p.x + 92*dx, y = p.y + (dx ? 0 : half*dy);
      const u = q.x - 94*dx, v = q.y - (dx ? 0 : (half+2)*dy);
      const d = dx ? 'M'+x+' '+y+' C'+(x+46*dx)+' '+y+' '+(u-46*dx)+' '+v+' '+u+' '+v
                   : 'M'+x+' '+y+' L'+u+' '+v;
      shape('path', {d, fill:'none', stroke:color, 'stroke-width':active ? 3 : 2});
      const angle = dx ? (dx>0 ? 0 : 180) : 90*dy;
      shape('path', {d:'M0 0 L-10 -5 L-10 5 Z', fill:color, transform:'translate('+u+' '+v+') rotate('+angle+')'});
    }
  }
  function scale(next) {
    zoom = Math.max(.5, Math.min(2, next));
    canvas.style.zoom = zoom;
    one('#fit').title = Math.round(zoom*100) + '%';
  }
  function fit() {
    if (!port.clientWidth) return;
    layout();
    scale(Math.min(1, (port.clientWidth-4)/width, 410/height));
    port.scrollTo(0,0);
  }
  function expand(open) {
    one('#maps').hidden = !open;
    one('#fold').setAttribute('aria-expanded', open);
    one('#fold').textContent = open ? labels.hide : labels.show + ' →';
    if (open && port.clientWidth) fit();
  }
  one('#fold').onclick = () => expand(one('#maps').hidden);
  function view(i) {
    expand(true);
    tabs.forEach((t,j) => t.setAttribute('aria-pressed',i===j));
    all('.panel').forEach((p,j) => p.hidden = j!==i);
    if (i===0) fit();
  }
  function goTo(el) {el.scrollIntoView({block:'nearest',inline:'nearest'});}
  function select(i, reveal) {
    selected = i;
    nodes.forEach((n,j)=>n.setAttribute('aria-pressed',i===j));
    links.forEach(l=>l.hidden = +l.dataset.a!==i && +l.dataset.b!==i);
    const info = one('#info');
    info.replaceChildren(...[...cards[i].children].map(el=>el.cloneNode(true)));
    info.querySelector('span').textContent = nodes[i].dataset.description;
    stops.forEach((s,j)=>{
      if (+s.dataset.owner !== i) return;
      const btn = document.createElement('button');
      btn.dataset.step = j;
      btn.textContent = labels.openLabel + ' ' + s.querySelector('code').textContent + ' →';
      info.append(btn);
    });
    draw();
    if (reveal) {
      goTo(nodes[i]);
      goTo(info);
    }
  }
  function tour(i, reveal) {
    current = i;
    one('progress').value=i+1;
    stops.forEach((s,j)=>s.hidden = i!==j);
    one('output').textContent = (i+1)+' / '+stops.length;
    one('#prev').disabled = i===0;
    one('#next').disabled = i===stops.length-1;
    select(+stops[i].dataset.owner, false);
    if (reveal) {
      one('#deep').open = true;
      one('#tour').focus({preventScroll:true});
      one('#tour').scrollIntoView({block:'start'});
    }
  }
  one('#tour').onkeydown = e => {
    if (e.altKey || e.metaKey || e.ctrlKey || e.shiftKey) return;
    if(e.key==='ArrowLeft' && current>0) tour(current-1,true);
    if(e.key==='ArrowRight' && current<stops.length-1) tour(current+1,true);
  };
  one('#minus').onclick=()=>scale(zoom-.2);
  one('#plus').onclick=()=>scale(zoom+.2);
  one('#fit').onclick=fit;
  one('#prev').onclick=()=>tour(current-1,true);
  one('#next').onclick=()=>tour(current+1,true);
  one('input[type=search]').oninput=e=>{
    const q=e.target.value.toLowerCase().trim();
    const i=cards.findIndex(n=>n.textContent.toLowerCase().includes(q));
    nodes.forEach((n,j)=>n.classList.toggle('dim',!cards[j].textContent.toLowerCase().includes(q)));
    if (i>=0) select(i,Boolean(q));
    else one('#info').textContent=labels.empty;
  };
  document.addEventListener('click',event=>{
    const btn=event.target.closest('button');
    if (!btn) return;
    const {view:v, open, node, step}=btn.dataset;
    if (v!==undefined) view(+v);
    if (open) {
      one('#understand').open = true;
      view(tabs.findIndex(t=>t.dataset.key===open));
      goTo(one('#explorer'));
    }
    if (node!==undefined) {
      if (!btn.classList.contains('vertex')) view(0);
      one('input[type=search]').value='';
      nodes.forEach(n=>n.classList.remove('dim'));
      select(+node,true);
    }
    if (step!==undefined) tour(+step,true);
  });
  let drag;
  port.addEventListener('pointerdown',e=>{
    if(e.target.closest('button') || e.pointerType==='touch') return;
    drag=[e.clientX+port.scrollLeft,e.clientY+port.scrollTop];
    port.setPointerCapture(e.pointerId);
  });
  port.addEventListener('pointermove',e=>{
    if(drag) port.scrollTo(drag[0]-e.clientX,drag[1]-e.clientY);
  });
  port.addEventListener('lostpointercapture',()=>drag=null);
  window.addEventListener('resize',()=>{ if(port.clientWidth) fit(); });
  one('#understand').addEventListener('toggle',()=>{if(port.clientWidth) fit()});
  view(0);
  tour(0,false);
  const jump = one('#jump');
  const risky = jump ? +stops[+jump.dataset.step].dataset.owner : -1;
  if(risky>=0) select(risky,false);
  if (window.innerWidth < 681 || nodes.length > 6) expand(false);
})();
