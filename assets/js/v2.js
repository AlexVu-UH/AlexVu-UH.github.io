(function(){
  var root=document.documentElement;root.classList.add('js');
  function store(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v);}catch(e){return null;}}
  var reduce=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  // Theme and effects (preview controls).
  function setTheme(t){root.setAttribute('data-theme',t);store('av-theme',t);[].forEach.call(document.querySelectorAll('.pv .seg button'),function(b){b.setAttribute('aria-pressed',b.getAttribute('data-t')===t);});var m=document.querySelector('meta[name=theme-color]');if(m)m.content=t==='dark'?'#0B1120':'#F6F7F9';}
  function fx(){var on=[];[].forEach.call(document.querySelectorAll('.pv input[data-fx]'),function(i){if(i.checked)on.push(i.getAttribute('data-fx'));});root.setAttribute('data-fx',on.join(' '));store('av-fx',on.join(' '));}
  var hasPv=!!document.querySelector('.pv');
  var saved=hasPv?store('av-fx'):null;
  [].forEach.call(document.querySelectorAll('.pv input[data-fx]'),function(i){if(saved!==null)i.checked=(' '+saved+' ').indexOf(' '+i.getAttribute('data-fx')+' ')>-1;i.addEventListener('change',fx);});
  if(hasPv)fx();setTheme(root.getAttribute('data-theme')||'light');
  [].forEach.call(document.querySelectorAll('.pv .seg button'),function(b){b.addEventListener('click',function(){setTheme(b.getAttribute('data-t'));});});
  var tb=document.querySelector('.tbtn');if(tb)tb.addEventListener('click',function(){setTheme(root.getAttribute('data-theme')==='dark'?'light':'dark');});
  var bs=document.getElementById('bgsel'),sb=store('av-bg');if(sb&&bs){root.setAttribute('data-bg',sb);}if(bs){bs.value=root.getAttribute('data-bg');bs.addEventListener('change',function(){root.setAttribute('data-bg',bs.value);store('av-bg',bs.value);});}
  // Spotlight position.
  [].forEach.call(document.querySelectorAll('.card'),function(c){c.addEventListener('pointermove',function(e){var r=c.getBoundingClientRect();c.style.setProperty('--mx',(e.clientX-r.left)+'px');c.style.setProperty('--my',(e.clientY-r.top)+'px');});});
  // Scroll reveal.
  var rv=[].slice.call(document.querySelectorAll('.rv'));
  if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}});},{threshold:.12});rv.forEach(function(el){io.observe(el);});}else{rv.forEach(function(el){el.classList.add('in');});}
  // Card slideshows.
  [].forEach.call(document.querySelectorAll('[data-slides]'),function(box){
    var items=[].slice.call(box.querySelectorAll('img,video,.sl')),k=0,t=null,live=false,hold=false,cap=box.querySelector('.cap'),snd=box.querySelector('.snd');
    function isVid(el){return el.tagName==='VIDEO';}
    if(snd){snd.addEventListener('click',function(e){e.stopPropagation();var on=snd.getAttribute('aria-pressed')!=='true';snd.setAttribute('aria-pressed',on);snd.textContent=on?'🔊 Sound off':'🔈 Sound on';snd.setAttribute('aria-label',on?'Turn sound off':'Turn sound on');items.forEach(function(el){if(isVid(el)&&el.hasAttribute('data-audio'))el.muted=!on;});});}
    if(items[0])items[0].classList.add('on');
    if(items.length<2)return;
    function play(v){v.currentTime=0;var p=v.play();if(p&&p.catch)p.catch(function(){advance();});}
    function show(n){clearTimeout(t);items[k].classList.remove('on');items[k].setAttribute('aria-hidden','true');if(isVid(items[k]))items[k].pause();k=n%items.length;var el=items[k];el.classList.add('on');el.removeAttribute('aria-hidden');if(cap)cap.textContent=el.getAttribute('data-cap')||'';if(snd)snd.hidden=!el.hasAttribute('data-audio');if(!live)return;if(isVid(el)){play(el);t=setTimeout(advance,20000);}else{t=setTimeout(advance,3500);}}
    function advance(){if(hold){t=setTimeout(advance,800);return;}show(k+1);}
    items.forEach(function(el){if(isVid(el))el.addEventListener('ended',function(){if(live&&items[k]===el)advance();});});
    box.addEventListener('mouseenter',function(){hold=true;});box.addEventListener('mouseleave',function(){hold=false;});
    if(cap)cap.textContent=items[0].getAttribute('data-cap')||'';
    if(!('IntersectionObserver' in window))return;
    new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){live=true;show(k);}else{live=false;clearTimeout(t);if(isVid(items[k]))items[k].pause();}});},{threshold:.4}).observe(box);
  });
  // Project page gallery: one item at a time, click or arrows.
  [].forEach.call(document.querySelectorAll('.gallery'),function(g){
    var figs=[].slice.call(g.querySelectorAll('figure'));if(figs.length<2)return;
    var k=0;g.classList.add('cycle');
    var nav=document.createElement('div');nav.className='g-nav';
    nav.innerHTML='<button type="button" class="g-prev" aria-label="Previous">‹</button><span class="g-count" aria-live="polite"></span><button type="button" class="g-next" aria-label="Next">›</button>';
    g.appendChild(nav);var cnt=nav.querySelector('.g-count');
    function show(n){k=(n+figs.length)%figs.length;figs.forEach(function(f,i){f.classList.toggle('on',i===k);var v=f.querySelector('video');if(v){if(i===k){if(v.getAttribute('data-src')&&!v.getAttribute('src'))v.src=v.getAttribute('data-src');}else v.pause();}});cnt.textContent=(k+1)+' / '+figs.length;}
    nav.querySelector('.g-prev').addEventListener('click',function(e){e.stopPropagation();show(k-1);});
    nav.querySelector('.g-next').addEventListener('click',function(e){e.stopPropagation();show(k+1);});
    figs.forEach(function(f){f.addEventListener('click',function(e){if(e.target.tagName==='VIDEO')return;show(k+1);});});
    g.setAttribute('tabindex','0');g.addEventListener('keydown',function(e){if(e.key==='ArrowRight')show(k+1);else if(e.key==='ArrowLeft')show(k-1);});
    var auto=true,live=false,tm=null;
    function stop(){auto=false;clearTimeout(tm);}
    function sched(){clearTimeout(tm);if(!auto||!live)return;var v=figs[k].querySelector('video');if(v){if(v.getAttribute('data-src')&&!v.getAttribute('src'))v.src=v.getAttribute('data-src');v.currentTime=0;var p=v.play();if(p&&p.catch)p.catch(function(){});v.onended=function(){if(auto&&live)show(k+1),sched();};tm=setTimeout(function(){if(auto&&live)show(k+1),sched();},20000);}else{tm=setTimeout(function(){if(auto&&live)show(k+1),sched();},3500);}}
    ['click','keydown','pointerdown'].forEach(function(ev){nav.addEventListener(ev,stop);g.addEventListener(ev,function(e){if(ev!=='pointerdown'||e.target.closest('.g-nav'))stop();});});
    g.addEventListener('mouseenter',function(){clearTimeout(tm);});g.addEventListener('mouseleave',sched);
    show(0);
    if('IntersectionObserver' in window)new IntersectionObserver(function(es){es.forEach(function(e){live=e.isIntersecting;if(live)sched();else clearTimeout(tm);});},{threshold:.4}).observe(g);
  });
  // Active nav link.
  var links=[].slice.call(document.querySelectorAll('.nav a[href^="#"]'));
  if(links.length){var secs=links.map(function(a){return document.getElementById(a.getAttribute('href').slice(1));});var ticking=false;
    function mark(){ticking=false;var line=window.innerHeight*.35,cur=-1;secs.forEach(function(el,i){if(el&&el.getBoundingClientRect().top<=line)cur=i;});links.forEach(function(a,i){a.classList.toggle('active',i===cur);});}
    window.addEventListener('scroll',function(){if(!ticking){ticking=true;requestAnimationFrame(mark);}},{passive:true});mark();}
})();
