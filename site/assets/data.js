(function(){
  'use strict';
  var form=document.getElementById('filters'),q=document.getElementById('q'),group=document.getElementById('group'),clear=document.getElementById('clear');
  var items=Array.prototype.slice.call(document.querySelectorAll('article.row'));
  var sections=Array.prototype.slice.call(document.querySelectorAll('section[data-group]'));
  function apply(){
    var words=q.value.trim().toLowerCase().split(/\s+/).filter(Boolean),n=0;
    items.forEach(function(c){
      var text=c.textContent.toLowerCase();
      var ok=words.every(function(w){return text.indexOf(w)>=0;})&&(!group.value||c.closest('section').getAttribute('data-group')===group.value);
      c.hidden=!ok;if(ok)n++;
    });
    sections.forEach(function(s){s.hidden=!s.querySelector('article.row:not([hidden])');});
    document.getElementById('count').textContent=(n===items.length?'':n+' of ')+items.length+' data sets';
    clear.hidden=!q.value&&!group.value;
  }
  form.addEventListener('input',apply);
  form.addEventListener('change',apply);
  form.addEventListener('submit',function(e){e.preventDefault();});
  clear.addEventListener('click',function(){form.reset();apply();q.focus();});
  form.hidden=false;
})();
