'use strict';
(() => {
  const $ = (q,root=document) => root.querySelector(q);
  const all = (q,root=document) => [...root.querySelectorAll(q)];
  const mobile=matchMedia('(max-width:1023px)');
  const base=document.body.dataset.base;
  const lang=()=>document.documentElement.lang;
  const english=()=>lang()==='en';
  const tr=(zh,en)=>english()?en:zh;
  const el=(tag,text='',cls='')=>{
    const x=document.createElement(tag);
    if(text)x.textContent=text;
    if(cls)x.className=cls;
    return x;
  };
  function anchor(text,href) {
    const a=el('a',text); a.href=href; return a;
  }
  const action=(txt,fn)=>{
    const b=el('button',txt); b.onclick=fn; return b;
  };
  function setMenu(open) {
    const b=$('.menu');
    b.setAttribute('aria-expanded',String(open));
    b.setAttribute('aria-label',open?b.dataset.close:b.dataset.open);
    b.textContent=open?'×':'☰';
    $('#nav').classList.toggle('shown',open);
  }
  async function copy(button,target,text){
    const result=button.nextElementSibling;
    try {
      await navigator.clipboard.writeText(text);
      result.textContent=tr('已复制','Copied');
    } catch {
      result.textContent=tr('请手动复制','Select and copy the text')+' ';
      if(!target){target=el('code',text);result.append(target)}
      const details=target.closest('details');
      if(details)details.open=true;
      const range=document.createRange();
      range.selectNodeContents(target);
      getSelection().removeAllRanges();getSelection().addRange(range);
    }
  }
  function resizeSearch(){
    const input=$('#term');
    if(input)input.placeholder=innerWidth<360?tr('题名或编号','Title or ID'):innerWidth<700?tr('题名、作者或编号','Title, author or ID'):input.dataset.full;
  }
  addEventListener('resize',resizeSearch);
  // Keep a working next-page link until we know script is available.
  function progressive(batch) {
    const nav=$('.pages',batch);
    if(!nav)return;
    const next=$('[rel=next]',nav);
    if(!next)return;
    const previous=$('[rel=prev]',nav);
    const status=el('small');
    status.setAttribute('role','status');
    let url=next.href;
    const more=action(batch.dataset.more,async()=>{
      const top=scrollY;
      const byKey=more.matches(':focus-visible');
      more.disabled=true;
      try {
        const res=await fetch(url,{credentials:'omit',redirect:'error'});
        if(!res.ok)throw Error('next');
        const doc=new DOMParser().parseFromString(await res.text(),'text/html');
        const articles=all('.batch > article',doc);
        if(doc.documentElement.lang!==lang()||!articles.length||articles.length>20)throw Error('page');
        const keys=new Set(all('article h3 a',batch).map(a=>a.getAttribute('href')));
        for(const a of articles){
          const key=$('h3 a',a).getAttribute('href');
          if(keys.has(key)||!key.startsWith(root()+'r/'))throw Error('stale');
          keys.add(key);
        }
        const following=$('.batch a[rel=next]',doc)?.getAttribute('href');
        if(following && (!following.startsWith(root())||new URL(following,location.origin).origin!==location.origin))throw Error('page route');
        for(const a of articles)nav.before(a);
        status.textContent=tr('已显示 ','Showing ')+keys.size+tr(' 条记录',' records');
        if(following)url=following;
        else more.remove();
        if(byKey)$('h3 a',articles[0]).focus({preventScroll:true});
        if(Math.abs(scrollY-top)<10)scrollTo(0,top);
      }catch{
        status.textContent=tr('未能追加，请打开下一页。','Could not load more. Open the next page.');
        next.href=url;more.replaceWith(next);
      }finally{more.disabled=false}
    });
    more.className='more';
    nav.replaceChildren(...(previous?[previous]:[]),more,status);
  }
  function common() {
    all('.batch').forEach(progressive);
    if(mobile.matches && !location.pathname.endsWith('/archive/')){
      all('.archive aside.links details:not(#toc)').forEach(d=>d.open=false);
    }
    resizeSearch();
    $('.menu').onclick=()=>setMenu(!$('#nav').classList.contains('shown'));
    all('[data-copy]').forEach(btn=>btn.onclick=()=>{
      const source=document.getElementById(btn.dataset.copy);
      copy(btn,source,source.textContent);
    });
    const toc=$('#toc');
    if(toc) {
      toc.open=!mobile.matches;
      const label=()=>{ $('summary',toc).textContent=toc.open?tr('收起目录','Hide contents'):tr('展开目录','Show contents') };
      label();toc.ontoggle=label;
      all('a',toc).forEach(a=>a.onclick=()=>{document.getElementById(a.hash.slice(1)).focus()});
    }
    if(location.hash==='#history' && $('#history'))$('#history').open=true;
    const sw=$('#switch');
    if(location.hash && document.getElementById(location.hash.slice(1)))sw.hash=location.hash;
  }
  let generation=0, applied={}, query='', page=1, manifest=null, vocab, t, panel;
  const cache=new Map();
  const normalize=s=>s.normalize('NFKC').toLowerCase().replace(/ß/g,'ss').replace(/ς/g,'σ').trim().replace(/\s+/g,' ');
  const root=()=>document.body.dataset.root;
  const format=(s,n)=>(n===1&&s===t.count?t.countOne:n===1&&s===t.show?t.showOne:s).replace('{n}',String(n));
  function ensureWork(){
    if(!$('#work')){
      $('#intro').hidden=true;
      $('#dynamic').replaceWith($('#dynamic').content.cloneNode(true));
    }
    panel=$('#panel');
    vocab=JSON.parse($('#work').dataset.vocab); t=vocab.t;
  }
  function getFilters(){
    const filters={};
    for(const input of all('#panel input:checked')){
      if(input.value!=='any')(filters[input.name]??=[]).push(input.value);
    }
    return filters;
  }
  function setFilters(filters){
    for(const box of all('#panel input')){
      box.checked=filters[box.name]?.includes(box.value)??(box.value==='any');
    }
  }
  function readURL(){
    const params=new URLSearchParams(location.search);
    const chosen={};
    for(const box of all('#panel input')){
      if(params.getAll(box.name).includes(box.value) && box.value!=='any'){
        if(box.type!=='radio'||!chosen[box.name])(chosen[box.name]??=[]).push(box.value);
      }
    }
    const n=params.get('page')||location.pathname.match(/\/page\/(\d+)\/$/)?.[1];
    page=/^[1-9]\d{0,8}$/.test(n)?Number(n):1;
    applied=chosen;
    setFilters(applied);
  }
  function shareURL(){
    const url=new URL(root()+'browse/',location.origin);
    for(const [key,values] of Object.entries(applied)) for(const v of values)url.searchParams.append(key,v);
    if(page>1)url.searchParams.set('page',page);
    return url;
  }
  function replaceURL(){
    const url=shareURL();
    if(location.pathname.startsWith(root()+'browse/'))history.replaceState(null,'',url);
    else history.replaceState(null,'',root()+url.search);
    $('#switch').search=url.search;
    $('#exclude').textContent=query?t.excluded:'';
  }
  function date(s){
    const [y,m,d]=s.split('-').map(Number);
    return english()?d+' '+['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][m-1]+' '+y:y+' 年 '+m+' 月 '+d+' 日';
  }
  function row(r){
    const article=el('article'), line=el('div','','line'),heading=el('h3');
    article.setAttribute('aria-describedby','review');
    line.append(el('strong',t[r.kind]+'　·　'+vocab.fields[r.subject][Number(english())]),el('time',date(r.first_published)));
    const a=anchor(r.title,root()+'r/'+r.id+'/');
    a.lang=r.language;heading.append(a);
    const summary=el('p',r.summary);summary.lang=r.language;
    article.append(line,heading,summary,el('code',r.id+'　 ·　 v'+r.version));
    return article;
  }
  async function get(path){
    const res=await fetch(base+'index/'+path,{cache:'no-store',credentials:'omit',redirect:'error'});
    if(!res.ok)throw Error('index unavailable');
    return res;
  }
  async function shard(part){
    if(!/^[a-f0-9]{64}$/.test(part.sha256)||part.file!==part.sha256+'.json')throw Error('invalid path');
    const bytes=await (await get(part.file)).arrayBuffer();
    if(bytes.byteLength!==part.bytes || bytes.byteLength>524288)throw Error('index size');
    const hash=await crypto.subtle.digest('SHA-256',bytes);
    if(Array.from(new Uint8Array(hash),b=>b.toString(16).padStart(2,'0')).join('')!==part.sha256)throw Error('index integrity');
    const records=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes));
    if(records.length!==part.count)throw Error('incomplete shard');
    return records.map(r=>{
      if(!/^HW-\d{4}-\d{6}$/.test(r.id))throw Error('invalid identifier');
      const fields=[r.subject,...r.secondary_subjects];
      const words=normalize([r.id,r.title,r.summary,...Object.values(r.translations),...r.authors,...fields.flatMap(k=>vocab.fields[k]),fields.includes('cs')?'计算机科学 Computer science':'',...r.keywords,...r.method_tags].join(' '));
      return {...r,month:r.first_published.slice(0,7),field:fields,words};
    });
  }
  async function load(filters,retry=true){
    try{
      manifest??=await (await get('manifest.json')).json();
      if(manifest.count!==vocab.total||manifest.parts.reduce((n,p)=>n+p.count,0)!==manifest.count)throw Error('stale manifest');
      const parts=manifest.parts.filter(p=>!filters.month||p.months.some(m=>filters.month.includes(m)));
      const lists=await Promise.all(parts.map(async p=>{
        if(!cache.has(p.file))cache.set(p.file,shard(p));
        return cache.get(p.file);
      }));
      const items=lists.flat();
      if(new Set(items.map(r=>r.id)).size!==items.length)throw Error('duplicate identifier');
      return items;
    }catch(error){
      manifest=null;cache.clear();
      if(retry)return load(filters,false);
      throw error;
    }
  }
  function matches(records,filters){
    const words=query?query.split(' '):[];
    const entries=Object.entries(filters);
    const selected=records.filter(r=>words.every(w=>r.words.includes(w))&&entries.every(([k,values])=>values.some(v=>k==='field'?r.field.includes(v):r[k]===v)));
    const exact=selected.findIndex(r=>r.id.toLowerCase()===query);
    if(exact>0)selected.unshift(selected.splice(exact,1)[0]);
    return selected;
  }
  function chips(){
    const target=$('#chips');
    target.replaceChildren();
    for(const box of all('#panel input:checked')){
      if(box.value==='any')continue;
      const name=box.parentElement.textContent.trim();
      const b=action(name+'　×',()=>{
        if(box.type==='radio')$('#panel input[value="any"]').checked=true;
        else box.checked=false;
        apply();
        ($('#chips button')||(mobile.matches?$('#filters'):box)).focus();
      });
      b.setAttribute('aria-label',format(t.remove,name));target.append(b);
    }
    $('#filters').textContent=t.filters+' ('+target.childElementCount+')';
  }
  function reset(){setFilters({});if(isOpen())preview();else apply()}
  function display(rows){
    const total=rows.length,last=Math.max(1,Math.ceil(total/20)),moved=page>last;
    page=Math.min(page,last);
    $('#count').textContent=format(t.count,total)+(moved?' · '+t.adjust:'');
    replaceURL();
    const list=$('#list');list.replaceChildren();
    if(total===0){
      if(!vocab.total){list.append(el('h2',t.empty),anchor(t.scope,root()+'policies/#scope'),el('br'),anchor(t.submit,root()+'submit/'));return}
      list.append(el('h2',t.none),action(t.clear,reset),el('br'),anchor(t.browseAll,root()+'browse/'));return;
    }
    const nav=el('div','','pages'), status=el('small');
    status.setAttribute('role','status');
    let shown=0;
    const more=action(t.more,()=>{
      ++page;replaceURL();
      append(true);
    });
    more.className='more';
    function append(clicked){
      const byKey=clicked && more.matches(':focus-visible');
      const top=scrollY;
      let first;
      for(const r of rows.slice(shown,page*20)){
        const item=row(r);first??=item;
        nav.before(item);++shown;
      }
      if(shown>=total)more.remove();
      if(clicked) {
        status.textContent=tr('已显示 ','Showing ')+shown+tr(' 条记录',' records');
        if(byKey&&first)$('h3 a',first).focus({preventScroll:true});
        scrollTo(0,top);
      }
    }
    list.append(nav);nav.append(more,status);append(false);
    if(total<=20)nav.remove();
  }
  async function run(){
    const id=++generation;
    chips();replaceURL();
    $('#count').textContent=t.loading;
    $('#list').replaceChildren();
    try{
      const data=await load(applied);
      if(id===generation)display(matches(data,applied));
    }catch{
      if(id!==generation)return;
      $('#count').textContent='';
      const alert=el('p',t.error,'error');alert.setAttribute('role','alert');
      $('#list').replaceChildren(alert,action(t.retry,run),el('br'),anchor(t.fields,root()+'archive/'));
    }
  }
  function apply(){applied=getFilters();page=1;return run()}
  const isOpen=()=>panel?.classList.contains('shown');
  let previewId=0;
  async function preview(){
    const filters=getFilters(),b=$('#apply'),id=++previewId;
    b.disabled=true;b.textContent=t.counting;
    try{
      const data=await load(filters);
      if(id!==previewId)return;
      b.textContent=format(t.show,matches(data,filters).length);
      b.onclick=()=>{closePanel(true);apply()};
    }catch{
      if(id!==previewId)return;
      b.textContent=t.error+' · '+t.retry;
      b.onclick=preview;
    }
    b.disabled=false;
  }
  function closePanel(keep=false){
    ++previewId;
    if(!keep)setFilters(applied);
    panel.classList.remove('shown');panel.removeAttribute('role');panel.removeAttribute('aria-modal');
    document.body.classList.remove('lock');
    all('[inert]').forEach(x=>x.inert=false);
    $('#filters').setAttribute('aria-expanded','false');
    if(mobile.matches)$('#filters').focus();
  }
  function openPanel(){
    setFilters(applied);
    panel.classList.add('shown');panel.setAttribute('role','dialog');panel.setAttribute('aria-modal','true');
    document.body.classList.add('lock');
    for(let n=panel;n!==document.body;n=n.parentElement)for(const sib of n.parentElement.children)if(sib!==n)sib.inert=true;
    $('#filters').setAttribute('aria-expanded','true');
    panel.scrollTop=0;$('#cancel').focus();preview();
  }
  document.addEventListener('keydown',ev=>{
    if(ev.key==='Escape'){
      if(isOpen())closePanel();
      else if($('#nav').classList.contains('shown')){setMenu(false);$('.menu').focus()}
    }
    if(isOpen()&&ev.key==='Tab'){
      const items=all('input,button',panel).filter(x=>x.offsetWidth&&!x.disabled);
      const first=items[0],last=items.at(-1);
      if(ev.shiftKey&&document.activeElement===first){ev.preventDefault();last.focus()}
      else if(!ev.shiftKey&&document.activeElement===last){ev.preventDefault();first.focus()}
    }
  });
  mobile.addEventListener('change',()=>{if(isOpen())closePanel()});
  function bindPanel(){
    $('#filters').onclick=openPanel;$('#cancel').onclick=()=>closePanel();
    panel.onchange=()=>isOpen()?preview():apply();
    all('.reset',panel).forEach(b=>b.onclick=reset);
    $('#share').onclick=()=>copy($('#share'),null,shareURL().href);
  }
  function init(){
    common();
    if(!$('#term'))return;
    const input=$('#term');
    const search=()=>{
      if(!$('#work')){ensureWork();bindPanel()}
      query=normalize(input.value);apply();
    };
    $('#search').onclick=search;
    input.onkeydown=ev=>{if(ev.key==='Enter'&&!ev.isComposing&&ev.keyCode!==229){ev.preventDefault();search()}};
    if($('#work')||location.search){
      ensureWork();bindPanel();readURL();
      if(location.search)run();
    }
    $('#switch').onclick=async ev=>{
      if(ev.ctrlKey||ev.metaKey||ev.shiftKey||ev.altKey)return;
      if(!input.value&&!location.search)return;
      ev.preventDefault();
      const url=new URL($('#switch').href);
      url.search=shareURL().search;
      if(!query&&!input.value){location.assign(url);return}
      try{
        const response=await fetch(url,{credentials:'omit',redirect:'error'});
        if(!response.ok)throw Error('translation');
        const doc=new DOMParser().parseFromString(await response.text(),'text/html');
        if(!doc.querySelector('#term')||doc.body.dataset.base!==base)throw Error('route');
        const term=input.value;
        ++generation;
        for(const tag of ['header','main','footer'])$(tag).replaceWith(document.importNode(doc.querySelector(tag),true));
        document.body.dataset.root=doc.body.dataset.root;
        document.documentElement.lang=doc.documentElement.lang;
        document.title=doc.title;
        $('.skip').textContent=doc.querySelector('.skip').textContent;
        for(const rel of ['canonical','alternate'])$('link[rel='+rel+']').replaceWith(document.importNode(doc.querySelector('link[rel='+rel+']'),true));
        history.replaceState(null,'',url);
        $('#term').value=term;
        init();
        if(!$('#work')){ensureWork();bindPanel();setFilters(applied)}
        if(!location.search)run();
        $('#switch').focus();
      }catch{location.assign(url)}
    };
  }
  init();
  document.documentElement.classList.add('ready');
})();
