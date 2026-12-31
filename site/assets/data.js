(function(){
  'use strict';
  var form=document.getElementById('filters'),q=document.getElementById('q'),group=document.getElementById('group');
  var cards=Array.prototype.slice.call(document.querySelectorAll('.data'));
  var sections=Array.prototype.slice.call(document.querySelectorAll('section[data-group]'));
  function apply(){
    var words=q.value.trim().toLowerCase().split(/\s+/).filter(Boolean),n=0;
    cards.forEach(function(c){
      var text=c.textContent.toLowerCase();
      var ok=words.every(function(w){return text.indexOf(w)>=0;})&&(!group.value||c.closest('section').getAttribute('data-group')===group.value);
      c.hidden=!ok;if(ok)n++;
    });
    sections.forEach(function(s){s.hidden=!s.querySelector('.data:not([hidden])');});
    document.getElementById('count').textContent=n+' of '+cards.length+' data sets';
  }
  form.addEventListener('input',apply);
  form.addEventListener('change',apply);
  form.addEventListener('submit',function(e){e.preventDefault();});
  form.addEventListener('reset',function(){setTimeout(apply,0);});
  form.hidden=false;
})();
