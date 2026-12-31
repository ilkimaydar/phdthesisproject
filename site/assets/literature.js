(function(){
  'use strict';
  var STEP=30;
  var papers=[],topics={},shown=STEP,current=[];
  var ids=['q','topic','role','since','oa'];
  var $=function(id){return document.getElementById(id);};
  function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
  function web(u){return /^https?:\/\//i.test(u||'')?u:'';}
  function verified(p){return p.verification==='VERIFIED'||p.verification==='ARXIV_API_VERIFIED';}
  function item(p){
    var links=[],where=[p.first_author,p.venue,p.year].filter(Boolean).map(esc).join(', ');
    if(p.doi)links.push(['https://doi.org/'+p.doi,'DOI']);
    if(p.arxiv)links.push(['https://arxiv.org/abs/'+p.arxiv,'arXiv']);
    if(web(p.oa_pdf))links.push([p.oa_pdf,'open PDF']);
    if(!links.length&&web(p.url))links.push([p.url,'page']);
    var facts=p.topics.map(function(t){return topics[t]||t;});
    facts.push(String(p.role).toLowerCase());
    if(p.peer_review==='preprint')facts.push('preprint');
    if(!verified(p))facts.push('record not verified');
    return '<li class="item"><h3>'+(links.length?'<a href="'+esc(links[0][0])+'" rel="noopener">'+esc(p.title)+'</a>':esc(p.title))+'</h3>'+
      '<p class="soft small">'+where+'</p>'+
      (p.key_idea?'<p class="small">'+esc(p.key_idea)+'</p>':'')+
      '<p class="soft small">'+facts.map(esc).join('; ')+(links.length>1?'. '+links.map(function(l){return '<a href="'+esc(l[0])+'" rel="noopener" aria-label="'+esc(l[1]+': '+p.title)+'">'+l[1]+'</a>';}).join(', '):'')+'</p></li>';
  }
  function state(){var s={};ids.forEach(function(id){s[id]=$(id).value;});return s;}
  function draw(){
    $('rows').innerHTML=current.slice(0,shown).map(item).join('');
    $('count').textContent=current.length+' of '+papers.length+' papers';
    $('more').hidden=current.length<=shown;
  }
  function apply(keepHash){
    var s=state(),q=s.q.trim().toLowerCase();
    current=papers.filter(function(p){
      return (!s.topic||p.topics.indexOf(s.topic)>=0)&&(!s.role||p.role===s.role)&&
        (!s.since||(+p.year||0)>=+s.since)&&
        (!s.oa||(s.oa==='yes')===!!p.oa_pdf)&&
        (!q||(p.title+' '+p.first_author+' '+p.venue+' '+p.key_idea+' '+p.method).toLowerCase().indexOf(q)>=0);
    });
    shown=STEP;draw();
    $('clear').hidden=!ids.some(function(id){return s[id];});
    if(!keepHash){
      var h=new URLSearchParams();
      ids.forEach(function(id){if(s[id])h.set(id,s[id]);});
      history.replaceState(null,'',h.toString()?'#'+h.toString():location.pathname+location.search);
    }
  }
  function fromHash(){
    var h=new URLSearchParams(location.hash.slice(1));
    ids.forEach(function(id){
      var v=h.get(id)||'';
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
    papers.sort(function(a,b){return (+b.year||0)-(+a.year||0)||a.title.localeCompare(b.title);});
    var used={};papers.forEach(function(p){p.topics.forEach(function(t){used[t]=1;});});
    options($('topic'),Object.keys(topics).filter(function(k){return used[k];}).map(function(k){return [k,topics[k]];})
      .sort(function(a,b){return a[1].localeCompare(b[1]);}));
    var roles={};papers.forEach(function(p){roles[p.role]=1;});
    options($('role'),Object.keys(roles).sort().map(function(r){return [r,r.charAt(0)+r.slice(1).toLowerCase()];}));
    var form=$('filters');
    form.addEventListener('input',function(){apply(false);});
    form.addEventListener('change',function(){apply(false);});
    form.addEventListener('submit',function(e){e.preventDefault();});
    $('clear').addEventListener('click',function(){form.reset();apply(false);$('q').focus();});
    $('more').addEventListener('click',function(){
      var first=shown;shown+=STEP*2;draw();
      var next=$('rows').children[first];
      if(next){next.setAttribute('tabindex','-1');next.focus({preventScroll:true});}
    });
    window.addEventListener('hashchange',function(){fromHash();$('count').scrollIntoView();});
    form.hidden=false;fromHash();
  }).catch(function(){$('count').textContent='The paper list could not be loaded. The catalog files are in the repository.';});
})();
