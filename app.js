(function(){
  var nav=document.getElementById('nav'),links=[].slice.call(nav.querySelectorAll('a'));
  var secs=links.map(function(a){return document.querySelector(a.getAttribute('href'))});
  function setActive(i){
    links.forEach(function(a,j){a.classList.toggle('active',j===i)});
    var a=links[i];if(a)nav.scrollTo({left:a.offsetLeft-nav.clientWidth/2+a.clientWidth/2,behavior:'smooth'});
  }
  var io=new IntersectionObserver(function(es){
    es.forEach(function(e){if(e.isIntersecting)setActive(secs.indexOf(e.target))});
  },{rootMargin:'-130px 0px -70% 0px'});
  secs.forEach(function(s){io.observe(s)});
  // highlight & jump to today if within trip
  var t=new Date(),iso=t.getFullYear()+'-'+String(t.getMonth()+1).padStart(2,'0')+'-'+String(t.getDate()).padStart(2,'0');
  links.forEach(function(a,i){if(a.dataset.date===iso){a.classList.add('today');if(!location.hash)setTimeout(function(){secs[i].scrollIntoView()},50)}});
  if(!location.hash)setActive(0);
  if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(function(){});
})();
