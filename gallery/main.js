(() => {
  'use strict';
  const works = window.galleryWorks;
  const models = ['GPT', 'DeepSeek', 'Claude', 'Gemini'];
  const root = 'https://github.com/mlf631666711-cloud/remotion-gallery/tree/main/demos/';
  const $ = s => document.querySelector(s);
  const esc = s => String(s).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"','&quot;');
  const icon = (d, text='') => '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="'+d+'"/></svg>'+text;
  const down = icon('M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5');
  const copy = icon('M8 8h12v13H8zM4 15H3V3h12v1');
  const arrow = icon('M6 18 18 6M6 6h12v12');
  const play = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m7 4 13 8-13 8z" fill="currentColor"/></svg>';
  const clock = row => (row.seconds < 10 ? '0' : '') + row.seconds + 's';
  const cover = row => 'demos/'+row.slug+'/'+row.thumb;
  let state, visible, selected, timer;
  function read() {
    const p = new URLSearchParams(location.search);
    const model = models.find(s => s.toLowerCase() === p.get('model')?.toLowerCase()) || '';
    const sort = p.get('sort') === 'old' ? 'old' : '';
    const view = p.get('view') === 'source' ? 'source' : 'demo';
    visible = works.filter(w => !model || w.model === model);
    if (!sort) visible.reverse();
    selected = visible.find(w => w.slug === p.get('work')) || visible[0];
    state = {model, sort, view, work: view === 'source' ? selected.slug : ''};
  }
  function url(patch={}, base='index.html', hash='') {
    const next = {...state, ...patch};
    const params = new URLSearchParams();
    for (const k of ['model','view','work','sort']) {
      if (!next[k] || (k === 'view' && next.view === 'demo') || (k === 'work' && next.view !== 'source')) continue;
      params.set(k, next[k]);
    }
    return base + (params.size ? '?'+params : '') + hash;
  }
  const open = row => url({}, 'demos/'+row.slug+'/index.html');
  const resources = row => url({view:'source',work:row.slug});
  const badge = row => '<span class="model '+row.model+'">'+row.model+'</span>';
  const download = row => '<a class="action download" href="downloads/'+row.slug+'.zip" download title="网页源码 · '+row.mb+' MB" aria-label="下载源码 · '+esc(row.title)+'">'+down+'下载源码</a>';
  const copyButton = row => row.prompt ? '<button class="action copy" type="button" data-copy="'+row.slug+'" aria-label="复制人工提示词 · '+esc(row.title)+'">'+copy+'复制人工提示词</button>' : '';
  function card(row,i) {
    const title = esc(row.title);
    return '<article id="work-'+row.slug+'">' +
      '<a class="cover" href="'+open(row)+'" aria-label="播放 '+title+'"><img '+(i>5?'loading="lazy"':'')+' src="'+cover(row)+'" alt="" width="960" height="540"><b>'+play+'</b><time>'+clock(row)+'</time></a>' +
      '<div class="caption"><div class="info">'+badge(row)+'<span>'+row.tag+'</span><em>#'+row.id+'</em></div>' +
      '<h2><a href="'+open(row)+'">'+title+'</a></h2>' +
      '<div class="actions">'+copyButton(row)+download(row)+'<a class="more" data-route href="'+resources(row)+'" aria-label="'+title+' · '+(row.prompt?'提示词和源码':'源码详情')+'">'+(row.prompt?'详情':'源码详情')+arrow+'</a></div></div></article>';
  }
  function library() {
    const r = selected;
    const list = visible.map(w => '<a data-route data-work="'+w.slug+'" href="'+resources(w)+'" '+(w===r?'aria-current="true"':'')+'><img src="'+cover(w)+'" alt=""><span><strong>'+esc(w.title)+'</strong><small>'+w.model+' &nbsp;·&nbsp; '+(w.prompt?'提示词 + 源码':'源码')+'</small></span></a>').join('');
    const picker = visible.map(w => '<option value="'+w.slug+'" '+(w===r?'selected':'')+'>#'+w.id+'　'+esc(w.title)+'</option>').join('');
    const body = r.prompt ? '<div class="versions" role="group" aria-label="提示词版本">'+
      '<button type="button" aria-pressed="true" data-version="prompt">人工提示词</button>'+
      '<button type="button" aria-pressed="false" data-version="breakdown">拆解提示词</button></div>' : '';
    return '<div class="library"><aside aria-label="选择作品">'+list+'</aside>'+
      '<select id="pick" aria-label="选择作品">'+picker+'</select><div class="reader">'+
      '<div class="detail"><a class="mini" href="'+open(r)+'"><img src="'+cover(r)+'" alt="播放 '+esc(r.title)+'">'+play+'</a>'+
      '<div><div class="info">'+badge(r)+'<span>'+r.tag+' · '+clock(r)+'</span></div><h2>'+esc(r.title)+'</h2><p>'+esc(r.intro)+'</p></div></div>'+
      body+'<div class="actions">'+copyButton(r)+download(r)+'<span class="size">ZIP · '+r.mb+' MB</span></div>'+
      '<div class="files"><a href="'+open(r)+'">'+play+'播放 Demo</a><a target="_blank" rel="noopener" href="'+root+r.slug+'">GitHub 源码 '+arrow+'</a>'+
      (r.prompt?'<a href="'+root+r.slug+'/original" target="_blank" rel="noopener">原片工程 '+arrow+'</a>':'')+'</div>'+
      (r.prompt ? '<div class="prose"><div class="prompt" tabindex="0">'+esc(r.prompt)+'</div></div>' :
        '<div class="legacy"><h3>源码包内容</h3><p>解压后用浏览器打开 index.html 即可观看。主文件保留播放与交互，另附可按时间定位的 .render.html，便于逐帧出片。</p></div>')+'</div></div>';
  }
  function render() {
    clearTimeout(timer);$('#toast').hidden=true;
    read();
    document.title = (state.view==='source' ? selected.title+' · 源码' : (state.model||'全部')+' · Demo')+' | Remotion Gallery';
    document.querySelectorAll('[data-view]').forEach(link=>{
      const view=link.dataset.view;
      if(view===state.view) link.setAttribute('aria-current','page');else link.removeAttribute('aria-current');
      link.href=url({view,work:state.work});
      link.dataset.route='';
    });
    $('#filters').innerHTML = ['',...models].map(model => {
      const count = works.filter(w=>!model||w.model===model).length;
      return '<a class="filter '+model+'" data-route href="'+url({model,work:''})+'" '+(model===state.model?'aria-current="true"':'')+'>'+(model||'全部')+'<span>'+count+'</span></a>';
    }).join('');
    $('#sort span').textContent=state.sort?'最早优先':'最新优先';
    $('#sort').classList.toggle('reverse',!!state.sort);
    $('#result').innerHTML=state.view==='demo'?'<div class="grid">'+visible.map(card).join('')+'</div>':library();
    $('#summary').textContent=(state.model||'全部')+'，'+visible.length+' 部作品'+(state.view==='source'?'，当前作品 '+selected.title:'');
    if ($('#pick')) $('#pick').onchange=e=>route(url({work:e.target.value}));
    const active = $('aside a[aria-current]');
    if (active) {
      const aside=$('aside');
      aside.scrollTop=active.offsetTop - (aside.clientHeight-active.offsetHeight)/2;
    }
    if(location.hash) document.getElementById(location.hash.slice(1))?.scrollIntoView({block:'center'});
  }
  function route(href,focusSelector) {
    const old = $('aside')?.scrollTop;
    if (new URL(href,location.href).href !== location.href) history.pushState(null,'',href);
    render();
    if (old!==undefined && $('aside') && focusSelector?.startsWith('[data-work')) $('aside').scrollTop=old;
    document.querySelector(focusSelector || 'main')?.focus({preventScroll:true});
    window.scrollTo(0,0);
  }
  async function copyPrompt(row,version='prompt') {
    const value = row?.[version];
    if (!value) return;
    let ok=false;
    try {await navigator.clipboard.writeText(value);ok=true;} catch {
      const field=document.createElement('textarea');
      field.value=value;
      field.style.cssText='position:fixed;inset:0;opacity:0';
      const previous=document.activeElement;
      document.body.appendChild(field);
      field.select();
      try {ok=document.execCommand('copy');} catch {}
      field.remove(); previous?.focus({preventScroll:true});
    }
    if(!ok) {
      $('#manual textarea').value=value;
      $('#manual').showModal(); $('#manual textarea').select();
      return;
    }
    clearTimeout(timer);
    $('#toast').textContent='已复制「'+row.title+'」的'+(version==='breakdown'?'拆解提示词':'人工提示词');
    $('#toast').hidden=false;
    timer=setTimeout(()=>$('#toast').hidden=true,2300);
  }
  document.addEventListener('click',e=>{
    const choice=e.target.closest('[data-version]');
    if(choice) {
      clearTimeout(timer);$('#toast').hidden=true;
      const version=choice.dataset.version;
      document.querySelectorAll('.versions button').forEach(btn=>btn.setAttribute('aria-pressed',String(btn===choice)));
      const button=$('.reader [data-copy]');
      button.dataset.kind=version;
      const label='复制'+choice.textContent;
      button.innerHTML=copy+label;
      button.setAttribute('aria-label',label+' · '+selected.title);
      $('.reader .prompt').textContent=selected[version];
      return;
    }
    const copyEl=e.target.closest('[data-copy]');
    if(copyEl) return copyPrompt(works.find(w=>w.slug===copyEl.dataset.copy),copyEl.dataset.kind);
    const a=e.target.closest('[data-route]');
    if(!a||e.button||e.ctrlKey||e.metaKey||e.altKey||e.shiftKey)return;
    e.preventDefault();
    let focus;
    if(a.dataset.work)focus='[data-work="'+a.dataset.work+'"]';
    if(a.dataset.view)focus='[data-view="'+a.dataset.view+'"]';
    if(a.classList.contains('filter'))focus='.filter[aria-current]';
    route(a.href,focus);
  });
  $('#sort').onclick=()=>route(url({sort:state.sort?'':'old'}),'#sort');
  addEventListener('popstate',render);
  render();
})();
