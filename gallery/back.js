// Both generations of detail pages return to the same model and sort order.
(() => {
  const current = new URL(location.href);
  const slug = current.pathname.split('/').filter(Boolean).filter(s => s !== 'index.html').pop();
  const home = new URL('../../index.html', current);
  for (const key of ['model','sort','view','work']) {
    if (current.searchParams.has(key)) home.searchParams.set(key, current.searchParams.get(key));
  }
  if (home.searchParams.get('view') !== 'source') home.hash = 'work-' + slug;
  const links = document.querySelectorAll('a[href="../../"]');
  if (links.length) {
    links.forEach(a => {a.href = home.href;});
    return;
  }

  const bar = document.createElement('div');
  bar.id = 'gallery-nav';
  bar.innerHTML = '<a>← 返回画廊</a><span></span><a>提示词 + 源码</a><a download>↓ 下载源码</a>';
  const [back, source, download] = bar.querySelectorAll('a');
  back.href = home.href;
  home.hash = '';
  home.searchParams.set('view','source');
  home.searchParams.set('work',slug);
  source.href = home.href;
  download.href = '../../downloads/' + slug + '.zip';
  const style = document.createElement('style');
  style.textContent = [
    '#gallery-nav{display:flex;align-items:center;gap:20px;padding:0 3%;height:38px;background:#161719;color:#f7f7f3;font:600 12px/1 Arial,"Microsoft YaHei",sans-serif}',
    '#gallery-nav span{flex:1}#gallery-nav a{color:inherit;text-decoration:none}#gallery-nav a:hover{text-decoration:underline;text-underline-offset:3px}',
    '#gallery-nav a[download]{color:#d3ff62}',
    '@media(min-width:771px){body>header{height:66px}body>main,body>header{max-width:max(916px,calc((100svh - 282px)*1.7778))}body.lab>main,body.lab>header{max-width:max(1180px,calc((100svh - 284px)*1.7778 + 278px))}}',
    '@media(max-width:420px){#gallery-nav{gap:12px;font-size:11px}}'
  ].join('');
  document.head.appendChild(style);
  document.body.prepend(bar);
})();
