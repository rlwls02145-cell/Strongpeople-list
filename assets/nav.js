(function(){var d=document;
function set(p,o,hide){p.classList.toggle('open',o);var b=p.querySelector('.spd-b'),m=p.querySelector('.spd-m');if(b)b.setAttribute('aria-expanded',o);if(m)m.style.display=hide?'none':''}
function at(e){return e.target.closest&&e.target.closest('.spnav .spd')}
d.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.spd-b');d.querySelectorAll('.spnav .spd.open').forEach(function(x){if(!b||x!==b.parentNode)set(x,false)});if(b){var o=!b.parentNode.classList.contains('open');set(b.parentNode,o,!o)}});
d.addEventListener('keydown',function(e){if(e.key!=='Escape')return;d.querySelectorAll('.spnav .spd').forEach(function(p){var f=p.contains(d.activeElement);if(f)p.querySelector('.spd-b').focus();if(f||p.classList.contains('open')||p.matches(':hover'))set(p,false,true)})});
d.addEventListener('focusin',function(e){var p=at(e),m=p&&p.querySelector('.spd-m');if(m&&!m.style.display)p.querySelector('.spd-b').setAttribute('aria-expanded','true')});
d.addEventListener('focusout',function(e){var p=at(e);if(p&&!p.contains(e.relatedTarget))set(p,false)});
d.addEventListener('mouseover',function(e){var p=at(e),m=p&&p.querySelector('.spd-m');if(m&&!p.contains(e.relatedTarget))m.style.display=''});
})();
