/* Apresentação para o time: linhas que se desenham entre os elementos de cada tela.
   <section data-ligas="a>b b~c a-b"> liga os elementos marcados com data-no="a" (só letras e números).
   >  curva com um ponto correndo    ~  curva tracejada    -  reta com um ponto correndo
   a:r>b:l escolhe o lado (t, r, b, l, c). data-circ no elemento: a linha sai da borda do círculo. */
(function(){
  'use strict';
  const SVGNS='http://www.w3.org/2000/svg';
  const pdf=document.documentElement.classList.contains('pdf');
  const reduz=pdf||matchMedia('(prefers-reduced-motion: reduce)').matches;
  function caixa(el,m){let x=0,y=0,e=el;while(e&&e!==m){x+=e.offsetLeft;y+=e.offsetTop;e=e.offsetParent;}return{x,y,w:el.offsetWidth,h:el.offsetHeight};}
  function ponto(b,lado,alvo,circ){
    const cx=b.x+b.w/2,cy=b.y+b.h/2;
    if(lado==='c')return[cx,cy];if(lado==='t')return[cx,b.y];if(lado==='b')return[cx,b.y+b.h];if(lado==='l')return[b.x,cy];if(lado==='r')return[b.x+b.w,cy];
    const dx=alvo[0]-cx,dy=alvo[1]-cy,d=Math.hypot(dx,dy)||1;
    if(circ){const r=Math.min(b.w,b.h)/2;return[cx+dx/d*r,cy+dy/d*r];}
    const sx=dx?(b.w/2)/Math.abs(dx):Infinity,sy=dy?(b.h/2)/Math.abs(dy):Infinity,s=Math.min(sx,sy);
    return[cx+dx*s,cy+dy*s];
  }
  function ligas(t){
    const def=t.dataset.ligas;if(!def)return;
    t.querySelectorAll(':scope>.ligas,:scope>.fluxo').forEach(e=>e.remove());
    const svg=document.createElementNS(SVGNS,'svg');svg.setAttribute('class','ligas');svg.setAttribute('viewBox','0 0 1600 900');
    const fio=t.querySelector(':scope>.fio');(fio||t.firstChild)&&t.insertBefore(svg,fio?fio.nextSibling:t.firstChild);
    def.trim().split(/\s+/).forEach((par,k)=>{
      const mm=par.match(/^(\w+)(?::([trblc]))?([>~-])(\w+)(?::([trblc]))?$/);if(!mm)return;
      const A=t.querySelector('[data-no="'+mm[1]+'"]'),B=t.querySelector('[data-no="'+mm[4]+'"]');if(!A||!B)return;
      const ba=caixa(A,t),bb=caixa(B,t),ca=[ba.x+ba.w/2,ba.y+ba.h/2],cb=[bb.x+bb.w/2,bb.y+bb.h/2];
      const p1=ponto(ba,mm[2],cb,A.hasAttribute('data-circ')),p2=ponto(bb,mm[5],ca,B.hasAttribute('data-circ'));
      const tipo=mm[3],dx=p2[0]-p1[0],dy=p2[1]-p1[1],f=v=>Math.round(v*10)/10;
      let d;
      if(tipo==='-')d=`M${f(p1[0])} ${f(p1[1])}L${f(p2[0])} ${f(p2[1])}`;
      else if(Math.abs(dx)>=Math.abs(dy))d=`M${f(p1[0])} ${f(p1[1])}C${f(p1[0]+dx*.5)} ${f(p1[1])} ${f(p2[0]-dx*.5)} ${f(p2[1])} ${f(p2[0])} ${f(p2[1])}`;
      else d=`M${f(p1[0])} ${f(p1[1])}C${f(p1[0])} ${f(p1[1]+dy*.5)} ${f(p2[0])} ${f(p2[1]-dy*.5)} ${f(p2[0])} ${f(p2[1])}`;
      const p=document.createElementNS(SVGNS,'path');p.setAttribute('d',d);p.setAttribute('class','liga'+(tipo==='~'?' tr':''));
      p.dataset.a=mm[1];p.dataset.b=mm[4];svg.appendChild(p);
      const atraso=450+k*120,L=p.getTotalLength();
      if(!reduz){
        if(tipo==='~')p.animate([{opacity:0},{opacity:.55}],{duration:700,delay:atraso,fill:'backwards'});
        else p.animate([{strokeDasharray:L+' '+L,strokeDashoffset:L},{strokeDasharray:L+' '+L,strokeDashoffset:0}],{duration:900,delay:atraso,easing:'cubic-bezier(.5,0,.2,1)',fill:'backwards'});
      }
      if(tipo!=='~'){
        const bola=document.createElement('i');bola.className='fluxo';bola.style.offsetPath=`path('${d}')`;
        bola.style.animationDuration=Math.max(2.4,L/110).toFixed(2)+'s';bola.style.animationDelay=((atraso+900)/1000+(k*.37)%1.2).toFixed(2)+'s';
        svg.after(bola);
      }
    });
    t.querySelectorAll('[data-no]').forEach(n=>{
      const linhas=()=>svg.querySelectorAll(`[data-a="${n.dataset.no}"],[data-b="${n.dataset.no}"]`);
      n.onmouseenter=()=>linhas().forEach(p=>p.classList.add('acende'));
      n.onmouseleave=()=>linhas().forEach(p=>p.classList.remove('acende'));
    });
  }
  const telas=[...document.querySelectorAll('.tela')];
  const quando=()=>{const t=document.querySelector('.tela.ativa');if(t)ligas(t);};
  const obs=new MutationObserver(ms=>ms.forEach(m=>{if(m.target.classList.contains('ativa')&&!(m.oldValue||'').includes('ativa'))ligas(m.target);}));
  telas.forEach(t=>obs.observe(t,{attributes:true,attributeFilter:['class'],attributeOldValue:true}));
  (document.fonts?document.fonts.ready:Promise.resolve()).then(quando);
  addEventListener('load',quando);
})();

// visão geral: cada capítulo leva à sua tela
document.addEventListener('click', e => { const b = e.target.closest('[data-vai]'); if (!b) return; e.stopPropagation(); location.hash = '#' + b.dataset.vai; });
// PDF: telas com data-sem-pdf mostram só o primeiro estado
window.__pdfEstados = () => { const t = document.querySelector('.tela.ativa'); const g = t && t.querySelector('[data-abas]'); return g && !g.hasAttribute('data-sem-pdf') ? g.querySelectorAll('.aba').length : 0; };
