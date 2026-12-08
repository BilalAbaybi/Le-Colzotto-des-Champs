
var b=document.querySelector('.mb'),m=document.getElementById('m');
if(b)b.addEventListener('click',function(){var o=m.classList.toggle('open');b.setAttribute('aria-expanded',o);b.textContent=o?'Fermer':'Menu'});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&m){m.classList.remove('open');if(b){b.setAttribute('aria-expanded',false);b.textContent='Menu'}}});
var tt=document.querySelector('.tt');if(tt){addEventListener('scroll',function(){tt.hidden=scrollY<600},{passive:true});tt.onclick=function(){scrollTo({top:0,behavior:'smooth'})}}
var sv=document.querySelector('.srv');
if(sv){var N=4,out=sv.querySelector('output');
function f(x){return(Math.round(x*10)/10).toLocaleString('fr-FR')}
function up(){out.textContent=N;[].forEach.call(document.querySelectorAll('[data-n]'),function(e){e.textContent=N});[].forEach.call(document.querySelectorAll('.iq'),function(e){var v=e.dataset.b*N/4,u=e.nextElementSibling;e.textContent=f(v);u.textContent=v>1?u.dataset.p:u.dataset.s})}
sv.addEventListener('click',function(e){var d=e.target.dataset.d;if(d){N=Math.min(12,Math.max(1,N+ +d));up()}})}
[].forEach.call(document.querySelectorAll('.btn.t'),function(k){k.onclick=function(){var s=+k.dataset.t,o=k.nextElementSibling;clearInterval(k.i);function p(){o.textContent=Math.floor(s/60)+':'+('0'+s%60).slice(-2)}p();k.i=setInterval(function(){s--;if(s<=0){clearInterval(k.i);o.textContent='Terminé !';return}p()},1000)}});
var qz=document.getElementById('quiz');
if(qz){var it=[].slice.call(qz.querySelectorAll('.q li')),box=document.getElementById('qa'),i=0,sc=0;qz.classList.add('js');
function show(){if(i>=it.length){box.innerHTML='<p class="qt">Score : '+sc+' / '+it.length+'</p><p>'+(sc>=6?'Bravo, vous maîtrisez le colzotto !':sc>=4?'Pas mal ! La page découverte vous aidera à progresser.':'Un tour par la page découverte et la FAQ vous aidera.')+'</p><p><button class="btn" id="rp" type="button">Rejouer</button><a class="btn" href="/recette">Voir la recette</a></p>';document.getElementById('rp').onclick=function(){i=0;sc=0;show()};return}
var li=it[i];box.innerHTML='<p class="pr">Question '+(i+1)+' / '+it.length+'</p><p class="qt">'+li.querySelector('.qt').textContent+'</p><p><button class="btn" data-v="v" type="button">Vrai</button><button class="btn" data-v="f" type="button">Faux</button></p><div class="fb"></div>';
[].forEach.call(box.querySelectorAll('[data-v]'),function(k){k.onclick=function(){var ok=k.dataset.v===li.dataset.a;if(ok)sc++;[].forEach.call(box.querySelectorAll('[data-v]'),function(x){x.disabled=true});k.classList.add(ok?'ok':'no');box.querySelector('.fb').innerHTML='<p>'+(ok?'Bonne réponse. ':'Pas tout à fait. ')+li.querySelector('.ex').textContent.replace(/^(Vrai|Faux)\.\s*/,'')+'</p><button class="btn" id="nx" type="button">'+(i+1<it.length?'Question suivante':'Voir mon score')+'</button>';var n=document.getElementById('nx');n.focus();n.onclick=function(){i++;show()}}})}
show()}
