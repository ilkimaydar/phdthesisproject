(function(){
  'use strict';
  var STEP=40;
  var papers=[],topics={},shown=STEP,current=[];
  var ids=['q','topic','role','since','ver','oa','sort'];
  var $=function(id){return document.getElementById(id);};
  function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
  function web(u){return /^https?:\/\//i.test(u||'')?u:'';}
  function verified(p){return p.verification==='VERIFIED'||p.verification==='ARXIV_API_VERIFIED';}
  function badge(p){
    if(p.verification==='VERIFIED')return '<span class="badge ok">verified in Crossref</span>';
    if(p.verification==='ARXIV_API_VERIFIED')return '<span class="badge ok">verified in arXiv</span>';
    return '<span class="badge pre">not verified</span>';
  }
  function item(p){
    var links=[],where=[p.first_author,p.venue,p.year].filter(Boolean).map(esc).join(' &middot; ');
    if(p.doi)links.push(['https://doi.org/'+p.doi,'DOI']);
    if(p.arxiv)links.push(['https://arxiv.org/abs/'+p.arxiv,'arXiv']);
    if(web(p.oa_pdf))links.push([p.oa_pdf,'Open PDF']);
    if(!links.length&&web(p.url))links.push([p.url,'Page']);
    return '<li><h3>'+esc(p.title)+'</h3><p class="meta">'+where+'</p>'+
      (p.key_idea?'<p class="sum">'+esc(p.key_idea)+'</p>':'')+
      '<div>'+p.topics.map(function(t){return '<span class="badge topic">'+esc(topics[t]||t)+'</span>';}).join('')+
      '<span class="badge">'+esc(String(p.role).toLowerCase())+'</span>'+
      (p.peer_review==='preprint'?'<span class="badge pre">preprint</span>':'')+badge(p)+'</div>'+
      '<p class="links">'+links.map(function(l){return '<a href="'+esc(l[0])+'" rel="noopener" aria-label="'+esc(l[1]+': '+p.title)+'">'+l[1]+'</a>';}).join('')+'</p></li>';
  }
  function state(){var s={};ids.forEach(function(id){s[id]=$(id).value;});return s;}
  function draw(){
    $('rows').innerHTML=current.slice(0,shown).map(item).join('');
    $('count').textContent=current.length+' of '+papers.length+' papers'+(current.length>shown?', '+shown+' shown':'');
    $('more').hidden=current.length<=shown;
  }
  function apply(keepHash){
    var s=state(),q=s.q.trim().toLowerCase();
    current=papers.filter(function(p){
      return (!s.topic||p.topics.indexOf(s.topic)>=0)&&(!s.role||p.role===s.role)&&
        (!s.since||(+p.year||0)>=+s.since)&&
        (!s.ver||(s.ver==='yes')===verified(p))&&
        (!s.oa||(s.oa==='yes')===!!p.oa_pdf)&&
        (!q||(p.title+' '+p.first_author+' '+p.venue+' '+p.key_idea+' '+p.method).toLowerCase().indexOf(q)>=0);
    });
    current.sort(function(a,b){
      if(s.sort==='title')return a.title.localeCompare(b.title);
      var d=(+a.year||0)-(+b.year||0);
      return (s.sort==='old'?d:-d)||a.title.localeCompare(b.title);
    });
    shown=STEP;draw();
    if(!keepHash){
      var h=new URLSearchParams();
      ids.forEach(function(id){if(s[id]&&!(id==='sort'&&s[id]==='new'))h.set(id,s[id]);});
      history.replaceState(null,'',h.toString()?'#'+h.toString():location.pathname+location.search);
    }
  }
  function fromHash(){
    var h=new URLSearchParams(location.hash.slice(1));
    ids.forEach(function(id){
      var v=h.get(id)||(id==='sort'?'new':'');
      if(id==='topic'&&(v==='optic2'||v==='optic3'))v='optic';
      $(id).value=v;
      if($(id).value!==v)$(id).value='';
    });
    apply(true);
  }
  function options(select,pairs){
    pairs.forEach(function(p){var o=document.createElement('option');o.value=p[0];o.textContent=p[1];select.appendChild(o);});
  }
  fetch('data/papers.json').then(function(r){if(!r.ok)throw new Error(r.status);return r.json();}).then(function(d){
    papers=d.papers;topics=d.topics;
    var used={};papers.forEach(function(p){p.topics.forEach(function(t){used[t]=1;});});
    options($('topic'),Object.keys(topics).filter(function(k){return used[k];}).map(function(k){return [k,topics[k]];})
      .sort(function(a,b){return a[1].localeCompare(b[1]);}));
    var roles={};papers.forEach(function(p){roles[p.role]=1;});
    options($('role'),Object.keys(roles).sort().map(function(r){return [r,r.charAt(0)+r.slice(1).toLowerCase()];}));
    var form=$('filters');
    form.addEventListener('input',function(){apply(false);});
    form.addEventListener('change',function(){apply(false);});
    form.addEventListener('submit',function(e){e.preventDefault();});
    form.addEventListener('reset',function(){setTimeout(function(){apply(false);},0);});
    $('more').addEventListener('click',function(){
      var first=shown;shown+=STEP*2;draw();
      var next=$('rows').children[first];
      if(next){next.setAttribute('tabindex','-1');next.focus({preventScroll:true});}
    });
    window.addEventListener('hashchange',fromHash);
    form.hidden=false;fromHash();
  }).catch(function(){$('count').textContent='The paper list could not be loaded. The catalog files are in the repository.';});
})();
