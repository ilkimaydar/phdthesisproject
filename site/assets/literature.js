(function(){
  'use strict';
  var STEP=40;
  var ids=['q','topic','role','since','oa'];
  var $=function(id){return document.getElementById(id);};
  var form=$('filters');
  var rows=Array.prototype.slice.call(document.querySelectorAll('#rows li.row'));
  var sections=Array.prototype.slice.call(document.querySelectorAll('#rows > section.band'));
  var total=rows.length,shown=STEP,matching=rows;
  function state(){var s={};ids.forEach(function(id){s[id]=$(id).value;});return s;}
  function render(){
    var seen=0;
    rows.forEach(function(row){
      var isMatch=matching.indexOf(row)>=0;
      var show=isMatch&&seen<shown;
      if(isMatch)seen++;
      row.hidden=!show;
    });
    sections.forEach(function(s){s.hidden=!s.querySelector('li.row:not([hidden])');});
    $('count').textContent=(matching.length===total?'':matching.length+' of ')+total+' papers';
    $('more').hidden=matching.length<=shown;
  }
  function apply(keepHash){
    var s=state(),q=s.q.trim().toLowerCase();
    matching=rows.filter(function(row){
      var d=row.dataset;
      return (!s.topic||d.topics.split(' ').indexOf(s.topic)>=0)&&(!s.role||d.role===s.role)&&
        (!s.since||(+d.year||0)>=+s.since)&&(!s.oa||!!d.oa)&&
        (!q||(row.textContent+' '+(d.method||'')).toLowerCase().indexOf(q)>=0);
    });
    shown=STEP;render();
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
  form.addEventListener('input',function(){apply(false);});
  form.addEventListener('change',function(){apply(false);});
  form.addEventListener('submit',function(e){e.preventDefault();});
  $('clear').addEventListener('click',function(){form.reset();apply(false);$('q').focus();});
  $('more').addEventListener('click',function(){
    var first=shown;shown+=STEP*2;render();
    var next=matching[first];
    if(next){next.setAttribute('tabindex','-1');next.focus({preventScroll:true});}
  });
  window.addEventListener('hashchange',function(){fromHash();$('find').scrollIntoView();});
  form.hidden=false;fromHash();
})();
