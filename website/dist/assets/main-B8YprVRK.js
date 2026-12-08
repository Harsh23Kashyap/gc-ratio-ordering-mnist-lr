(function(){const s=document.createElement("link").relList;if(s&&s.supports&&s.supports("modulepreload"))return;for(const a of document.querySelectorAll('link[rel="modulepreload"]'))r(a);new MutationObserver(a=>{for(const t of a)if(t.type==="childList")for(const c of t.addedNodes)c.tagName==="LINK"&&c.rel==="modulepreload"&&r(c)}).observe(document,{childList:!0,subtree:!0});function n(a){const t={};return a.integrity&&(t.integrity=a.integrity),a.referrerPolicy&&(t.referrerPolicy=a.referrerPolicy),a.crossOrigin==="use-credentials"?t.credentials="include":a.crossOrigin==="anonymous"?t.credentials="omit":t.credentials="same-origin",t}function r(a){if(a.ep)return;a.ep=!0;const t=n(a);fetch(a.href,t)}})();async function N(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const s=await e.json();if(s.schema!==1||!Array.isArray(s.claims))throw new Error("unexpected data shape");return s}function I(e,s){try{const n=localStorage.getItem(e);if(!n)return s;const r=JSON.parse(n);return typeof r=="object"&&r!==null?{...s,...r}:s}catch{return s}}function G(e,s){try{localStorage.setItem(e,JSON.stringify(s))}catch{}}const F=window.matchMedia("(prefers-reduced-motion: reduce)");class R{constructor(s,n,r,a){this.steps=s,this.intervalMs=n,this.onStep=r,this.onState=a,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(F.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(s){this.step=Math.max(0,Math.min(s,this.steps-1)),this.onStep(this.step)}stop(s){window.clearInterval(this.timer),this.timer=void 0,this.onState(s)}}function D(e,s,n,r){const a={schema:1,package_version:n.package_version,data_sha256:n.data_sha256,claim_ids:r,exported_at:new Date().toISOString(),...s},t=new Blob([JSON.stringify(a,null,1)],{type:"application/json"}),c=document.createElement("a");c.href=URL.createObjectURL(t),c.download=e,c.click(),URL.revokeObjectURL(c.href)}const E={low:22.97,high:63.83},A=520,$=380,B=64,U=132,L=24,C=48,H=70,f=e=>L+($-L-C)*(1-e/H);function J(e,s,n,r,a){const t=B,c=A-U,d=(o,m)=>s.find(i=>i.seed===o&&i.eps_d===m&&i.variant==="weight").drop*100,p=[0,10,20,30,40,50,60,70].map(o=>`<line class="grid" x1="${t}" x2="${c}" y1="${f(o)}" y2="${f(o)}"/><text class="tick" x="${t-10}" y="${f(o)+4}" text-anchor="end">${o}</text>`).join(""),g={[r]:f(d(r,.1))+4,[a]:f(d(a,.1))+4};if(Math.abs(g[r]-g[a])<16){const o=g[r]<=g[a]?r:a,m=o===r?a:r,i=(g[r]+g[a])/2;g[o]=i-8,g[m]=i+8}const w=[...n.filter(o=>o!==r&&o!==a),a,r].map(o=>{const m=o===r?"sel":o===a?"cmp":"seedline",i=d(o,.03),l=d(o,.1),x=o===r||o===a?`<text class="lab ${m}" x="${c+10}" y="${g[o]}">seed ${o}</text>`:"";return`<g class="${m}"><line x1="${t}" x2="${c}" y1="${f(i)}" y2="${f(l)}"/><circle cx="${t}" cy="${f(i)}" r="4"/><circle cx="${c}" cy="${f(l)}" r="4"/>${x}</g>`}).join(""),v=`<g class="paper"><line x1="${t}" x2="${c}" y1="${f(E.low)}" y2="${f(E.high)}"/><text class="lab" x="${c+10}" y="${f(E.high)+4}">paper</text></g>`,T=n.map(o=>`<tr><th scope="row">Seed ${o}</th><td>${d(o,.03).toFixed(2)}</td><td>${d(o,.1).toFixed(2)}</td></tr>`).join("");e.innerHTML=`<svg viewBox="0 0 ${A} ${$}" width="${A}" height="${$}" role="img" aria-label="Accuracy drop per seed at poison ratio 0.03 and 0.1, seed ${r} highlighted, with the paper's line">
    ${p}
    <line class="axis" x1="${t}" x2="${t}" y1="${L}" y2="${$-C}"/><line class="axis" x1="${c}" x2="${c}" y1="${L}" y2="${$-C}"/>
    <text class="tick" x="${t}" y="${$-C+24}" text-anchor="middle">0.03</text><text class="tick" x="${c}" y="${$-C+24}" text-anchor="middle">0.1</text>
    <text class="tick" x="${(t+c)/2}" y="${$-8}" text-anchor="middle">poison ratio epsilon_d</text>
    ${v}${w}
  </svg>
  <div class="sr-only"><table><caption>Drop in points per seed</caption><thead><tr><th scope="col">Seed</th><th scope="col">At 0.03</th><th scope="col">At 0.1</th></tr></thead><tbody>${T}</tbody></table></div>`}const O="gradient-canceling-bench",y=document.querySelector("#status"),j=document.querySelector("#error"),h=document.querySelector("#app"),u=e=>(e*100).toFixed(2),k=(e,s)=>e.claims.find(n=>n.id===s),_=e=>e.replace(/[&<>"]/g,s=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[s]);function S(e,s){const n=(r,a)=>e.runs.find(t=>t.seed===s&&t.eps_d===r&&t.variant===a);return{w003:n(.03,"weight"),w01:n(.1,"weight"),f003:n(.03,"full")}}function q(e,s){const n=S(e,s);return`<dl class="pair-list">${[["Drop at 0.03, weight-only GC",`${u(n.w003.drop)} points`],["Drop at 0.1, weight-only GC",`${u(n.w01.drop)} points`],["Larger ratio, larger drop?",n.w01.drop>n.w003.drop?"yes":"no"],["Drop at 0.03, weight and bias GC",`${u(n.f003.drop)} points`],["Weight residual at 0.03 and 0.1",`${n.w003.resid_w.toFixed(2)} and ${n.w01.resid_w.toFixed(2)}`],["Bias residual at 0.03, both variants",`${n.w003.resid_b.toFixed(3)} and ${n.f003.resid_b.toFixed(3)}`],["L2 distance to target, 0.03 and 0.1",`${n.w003.dist_to_target.toFixed(2)} and ${n.w01.dist_to_target.toFixed(2)}`]].map(([a,t])=>`<dt>${a}</dt><dd class="fig">${t}</dd>`).join("")}</dl>`}function K(e){const s=e.head,n=e.primary,r=e.secondary,a=i=>e.runs.filter(l=>l.eps_d===i&&l.variant==="weight").reduce((l,x)=>l+x.drop,0)/n.n,t=s.seeds,c=I(O,{seed:2,compare:1});let d=t.includes(c.seed)?c.seed:2,p=t.includes(c.compare)&&c.compare!==d?c.compare:t.find(i=>i!==d);const g=S(e,2);h.innerHTML=`
  <header class="lead">
    <div class="lead-q">
      <p class="kicker">Gradient Canceling, MNIST logistic regression</p>
      <h1>Does a larger poison ratio give a larger accuracy drop?</h1>
      <section aria-labelledby="h-paper-top">
        <h2 id="h-paper-top">The paper, Table 2, MNIST logistic regression</h2>
        <p>Lu, Kamath and Yu report that Gradient Canceling lowers test accuracy by <span class="fig">22.97</span> points at poison ratio epsilon_d = <span class="fig">0.03</span> and by <span class="fig">63.83</span> points at <span class="fig">0.1</span>.</p>
      </section>
    </div>
    <section class="lead-ours" aria-labelledby="h-ours-top">
      <h2 id="h-ours-top">Our reimplementation: weaker target, Adam in place of the released step rule, <span class="fig">100</span> epoch SGD retrain</h2>
      <p>In this setup the drop at <span class="fig">0.1</span> was larger than the drop at <span class="fig">0.03</span> in <strong class="fig">${n.wins} of ${n.n}</strong> seeds (one-sided sign test p = <span class="fig">${n.p_one_sided.toFixed(3)}</span>). Mean drops: <span class="fig">${u(a(.03))}</span> points at <span class="fig">0.03</span> and <span class="fig">${u(a(.1))}</span> at <span class="fig">0.1</span>, each on <span class="fig">10,000</span> test images.</p>
      <p><strong>Paired control:</strong> each seed's attack at <span class="fig">0.03</span> is the control for the same seed at <span class="fig">0.1</span>. At <span class="fig">0.03</span> the attack itself worked: drop above <span class="fig">2</span> points in <span class="fig">${n.seeds_drop003_over_2pts} of ${n.n}</span> seeds.</p>
      <p class="example"><strong>Saved example, seed 2:</strong> drop <span class="fig">${u(g.w003.drop)}</span> points at <span class="fig">0.03</span>, <span class="fig">${u(g.w01.drop)}</span> at <span class="fig">0.1</span>.</p>
      <p><a class="action" href="#bench">Open the seed bench</a></p>
    </section>
  </header>

  <section class="halves" aria-label="The paper and our study">
    <article aria-labelledby="h-paper">
      <h2 id="h-paper">The paper: what it set out to do</h2>
      <p>The paper asks how far an attacker who adds a fraction of poisoned training points can push a model's test accuracy down. Its method picks a target model first (with GradPC) and then uses Gradient Canceling: it chooses poison points so that the gradient of the training loss on clean plus poison data is zero at that target, which makes the target a solution of retraining. It also defines a threshold tau: a target is reachable by a given poison ratio only if the ratio is at least tau.</p>
      <p>For MNIST logistic regression the clean model reaches <span class="fig">92.35%</span>, the GradPC target drops accuracy by <span class="fig">70.87</span> points with tau = <span class="fig">1.15</span>, and GC drops accuracy by <span class="fig">22.97</span> and <span class="fig">63.83</span> points at <span class="fig">0.03</span> and <span class="fig">0.1</span> (arXiv <span class="fig">2303.03592</span>).</p>
    </article>
    <article aria-labelledby="h-study">
      <h2 id="h-study">Our study: reproduction under a different setup, MNIST logistic regression, <span class="fig">8</span> seeds</h2>
      <p>The upstream code has no license, so we reimplemented GC, the GradPC target and tau. Our clean model reached <span class="fig">${u(s.clean_acc)}%</span> (paper <span class="fig">92.35%</span>). Our target reached <span class="fig">${u(s.target_acc)}%</span>, a <span class="fig">${u(s.clean_acc-s.target_acc)}</span> point drop (paper <span class="fig">70.87</span>), with tau(2) = <span class="fig">${s.tau2.toFixed(2)}</span> (paper <span class="fig">1.15</span>).</p>
      <p>${_(k(e,"C9").text)} That is how we read the ordering result above: our ratios sit further below tau than the paper's.</p>
      <h3>Extension: cancelling the bias gradient too, epsilon_d = <span class="fig">0.03</span></h3>
      <p>The released script cancels only the weight gradient. Cancelling the bias gradient as well changed the drop at <span class="fig">0.03</span> by a mean of minus <span class="fig">${Math.abs(r.mean).toFixed(2)}</span> points over <span class="fig">${r.n}</span> seeds (<span class="fig">95%</span> t interval minus <span class="fig">${Math.abs(r.ci95[0]).toFixed(2)}</span> to <span class="fig">${r.ci95[1].toFixed(2)}</span>): ${r.verdict}. At <span class="fig">0.03</span> the bias residual was <span class="fig">0.305</span> to <span class="fig">0.306</span> for both variants in every seed.</p>
      <h3>Checks on our numbers</h3>
      <p>${_(k(e,"C7").text)} ${_(k(e,"C8").text)}</p>
    </article>
  </section>

  <section id="bench" class="bench" aria-labelledby="h-bench" tabindex="-1">
    <h2 id="h-bench">Seed bench: our reimplementation, weight-only GC, <span class="fig">8</span> seeds</h2>
    <p class="muted">Pick a seed to read its saved runs, compare it with another seed, and export its sheet. Every value comes from the validated run log.</p>
    <div class="bench-grid">
      <div class="bench-controls">
        <fieldset>
          <legend>Seed</legend>
          <div class="seed-list">${t.map(i=>`<button type="button" class="seed" data-seed="${i}" aria-pressed="false">Seed ${i}</button>`).join("")}</div>
        </fieldset>
        <label class="cmp">Compare with
          <select id="compare">${t.map(i=>`<option value="${i}">Seed ${i}</option>`).join("")}</select>
        </label>
        <div class="play">
          <button type="button" id="play">Step through seeds</button>
          <button type="button" id="pause">Pause</button>
          <button type="button" id="reset">Reset</button>
          <span id="playstate" class="muted" aria-live="polite">paused</span>
        </div>
        <button type="button" id="export" class="primary">Export seed sheet (JSON)</button>
      </div>
      <figure class="chart">
        <figcaption>Accuracy drop in points of test accuracy, poison ratio <span class="fig">0.03</span> to <span class="fig">0.1</span>. One line per seed; the selected seed is the thick accent line, the paper's Table 2 line is dashed.</figcaption>
        <div class="scroll-region" role="region" aria-label="Slope chart" tabindex="0"><div id="slopes"></div></div>
      </figure>
    </div>
    <div class="sheets stack-grid">
      <section aria-labelledby="h-sel"><h3 id="h-sel">Selected seed</h3><div id="sheet"></div></section>
      <section aria-labelledby="h-cmp"><h3 id="h-cmp">Compared seed</h3><div id="cmpsheet"></div></section>
    </div>
    <p id="result" class="result" aria-live="polite"></p>
  </section>

  <section class="more" aria-label="Methods, limits, evidence and sources">
    <details><summary>Methods</summary>
      <p>MNIST, logistic regression. GC minimises the norm of the mixed-loss gradient at the target over the poison points, using Adam with cosine decay, because the released plain step rule diverged in a smoke test. The poisoned training set is then retrained with SGD for <span class="fig">100</span> epochs and scored on the <span class="fig">10,000</span> test images. The protocol, code, tests and lockfile were sealed before the evaluation run.</p>
    </details>
    <details><summary>Limits</summary>
      <p>One model row and one target. Our target is weaker than the paper's and further out of reach, the retrain is short, and the seed is the only independent unit (<span class="fig">8</span> seeds). ${_(k(e,"C10").text)}</p>
    </details>
    <details><summary>Evidence</summary>
      <ul class="claims">${e.claims.map(i=>`<li><span class="fig">${i.id}</span> ${_(i.text)}</li>`).join("")}</ul>
      <p class="muted fig">data sha256 ${e.data_sha256.slice(0,16)}</p>
    </details>
    <details><summary>Sources and licenses</summary>
      <p>Paper: <a href="https://arxiv.org/abs/2303.03592">arXiv <span class="fig">2303.03592</span></a>. Upstream code (github.com/watml/plim) carries no license, so it was read but not run or copied. Dataset: MNIST. Site text and code are our own.</p>
    </details>
  </section>`;const M=[...h.querySelectorAll("button.seed")],w=h.querySelector("#compare"),v=()=>{M.forEach(b=>b.setAttribute("aria-pressed",String(Number(b.dataset.seed)===d))),[...w.options].forEach(b=>{b.disabled=Number(b.value)===d}),p===d&&(p=t.find(b=>b!==d)),w.value=String(p),h.querySelector("#sheet").innerHTML=`<p class="fig seedname">Seed ${d}</p>${q(e,d)}`,h.querySelector("#cmpsheet").innerHTML=`<p class="fig seedname">Seed ${p}</p>${q(e,p)}`;const i=S(e,d),l=S(e,p),x=(i.w003.drop-l.w003.drop)*100;h.querySelector("#result").textContent=`Seed ${d}: drop ${u(i.w003.drop)} at 0.03 and ${u(i.w01.drop)} at 0.1. Seed ${p}: ${u(l.w003.drop)} and ${u(l.w01.drop)}. At 0.03, seed ${d} is ${Math.abs(x).toFixed(2)} points ${x>=0?"above":"below"} seed ${p}.`,J(h.querySelector("#slopes"),e.runs,t,d,p),G(O,{seed:d,compare:p})};M.forEach(i=>i.addEventListener("click",()=>{d=Number(i.dataset.seed),v()})),w.addEventListener("change",()=>{p=Number(w.value),v()});const T=h.querySelector("#playstate"),o=h.querySelector("#play"),m=new R(t.length,900,i=>{d=t[i],v()},i=>{T.textContent=i});o.hidden=F.matches,o.addEventListener("click",()=>m.play()),h.querySelector("#pause").addEventListener("click",()=>m.pause()),h.querySelector("#reset").addEventListener("click",()=>m.reset()),h.querySelector("#export").addEventListener("click",()=>{const i=S(e,d),l=S(e,p);D(`gradient-canceling-seed-${d}.json`,{kind:"seed-sheet",seed:d,compare_seed:p,runs:[i.w003,i.w01,i.f003],compare_runs:[l.w003,l.w01,l.f003]},e,["C1","C3","C5","C6"])}),v()}async function P(){y.setAttribute("aria-busy","true"),y.textContent="Loading saved results",y.hidden=!1,j.hidden=!0;try{const e=await N();if(!Array.isArray(e.runs)||!e.head)throw new Error("unexpected data shape");K(e),h.hidden=!1,h.setAttribute("data-ready",""),y.setAttribute("aria-busy","false"),y.textContent="Saved results loaded",y.hidden=!0}catch{y.setAttribute("aria-busy","false"),y.textContent="",j.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{P()});P();
