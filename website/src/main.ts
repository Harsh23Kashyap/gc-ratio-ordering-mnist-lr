import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";
import { drawSlopes } from "./chart";

interface Run { seed: number; eps_d: number; variant: string; acc: number; drop: number; resid_w: number; resid_b: number; dist_to_target: number }
interface Data extends StudyData {
  head: { clean_acc: number; target_acc: number; tau2: number; eps_d: number[]; seeds: number[] };
  primary: { n: number; wins: number; p_one_sided: number; seeds_drop003_over_2pts: number; verdict: string };
  secondary: { n: number; diffs_points: number[]; mean: number; ci95: number[]; verdict: string };
  runs: Run[];
}

const PREFS_KEY = "gradient-canceling-bench";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const pts = (x: number) => (x * 100).toFixed(2);
const claim = (d: Data, id: string) => d.claims.find((c) => c.id === id)!;
const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);

function seedRows(d: Data, seed: number) {
  const pick = (eps: number, variant: string) => d.runs.find((r) => r.seed === seed && r.eps_d === eps && r.variant === variant)!;
  return { w003: pick(0.03, "weight"), w01: pick(0.1, "weight"), f003: pick(0.03, "full") };
}

function sheet(d: Data, seed: number): string {
  const r = seedRows(d, seed);
  const rows = [
    ["Drop at 0.03, weight-only GC", `${pts(r.w003.drop)} points`],
    ["Drop at 0.1, weight-only GC", `${pts(r.w01.drop)} points`],
    ["Larger ratio, larger drop?", r.w01.drop > r.w003.drop ? "yes" : "no"],
    ["Drop at 0.03, weight and bias GC", `${pts(r.f003.drop)} points`],
    ["Weight residual at 0.03 and 0.1", `${r.w003.resid_w.toFixed(2)} and ${r.w01.resid_w.toFixed(2)}`],
    ["Bias residual at 0.03, both variants", `${r.w003.resid_b.toFixed(3)} and ${r.f003.resid_b.toFixed(3)}`],
    ["L2 distance to target, 0.03 and 0.1", `${r.w003.dist_to_target.toFixed(2)} and ${r.w01.dist_to_target.toFixed(2)}`],
  ];
  return `<dl class="pair-list">${rows.map(([k, v]) => `<dt>${k}</dt><dd class="fig">${v}</dd>`).join("")}</dl>`;
}

function render(d: Data): void {
  const h = d.head, p = d.primary, s = d.secondary;
  const mean = (eps: number) => d.runs.filter((r) => r.eps_d === eps && r.variant === "weight").reduce((a, r) => a + r.drop, 0) / p.n;
  const seeds = h.seeds;
  const prefs = readPrefs(PREFS_KEY, { seed: 2, compare: 1 });
  let seed = seeds.includes(prefs.seed) ? prefs.seed : 2;
  let compare = seeds.includes(prefs.compare) && prefs.compare !== seed ? prefs.compare : seeds.find((x) => x !== seed)!;
  const ex = seedRows(d, 2);

  app.innerHTML = `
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
      <p>In this setup the drop at <span class="fig">0.1</span> was larger than the drop at <span class="fig">0.03</span> in <strong class="fig">${p.wins} of ${p.n}</strong> seeds (one-sided sign test p = <span class="fig">${p.p_one_sided.toFixed(3)}</span>). Mean drops: <span class="fig">${pts(mean(0.03))}</span> points at <span class="fig">0.03</span> and <span class="fig">${pts(mean(0.1))}</span> at <span class="fig">0.1</span>, each on <span class="fig">10,000</span> test images.</p>
      <p><strong>Paired control:</strong> each seed's attack at <span class="fig">0.03</span> is the control for the same seed at <span class="fig">0.1</span>. At <span class="fig">0.03</span> the attack itself worked: drop above <span class="fig">2</span> points in <span class="fig">${p.seeds_drop003_over_2pts} of ${p.n}</span> seeds.</p>
      <p class="example"><strong>Saved example, seed 2:</strong> drop <span class="fig">${pts(ex.w003.drop)}</span> points at <span class="fig">0.03</span>, <span class="fig">${pts(ex.w01.drop)}</span> at <span class="fig">0.1</span>.</p>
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
      <p>The upstream code has no license, so we reimplemented GC, the GradPC target and tau. Our clean model reached <span class="fig">${pts(h.clean_acc)}%</span> (paper <span class="fig">92.35%</span>). Our target reached <span class="fig">${pts(h.target_acc)}%</span>, a <span class="fig">${pts(h.clean_acc - h.target_acc)}</span> point drop (paper <span class="fig">70.87</span>), with tau(2) = <span class="fig">${h.tau2.toFixed(2)}</span> (paper <span class="fig">1.15</span>).</p>
      <p>${esc(claim(d, "C9").text)} That is how we read the ordering result above: our ratios sit further below tau than the paper's.</p>
      <h3>Extension: cancelling the bias gradient too, epsilon_d = <span class="fig">0.03</span></h3>
      <p>The released script cancels only the weight gradient. Cancelling the bias gradient as well changed the drop at <span class="fig">0.03</span> by a mean of minus <span class="fig">${Math.abs(s.mean).toFixed(2)}</span> points over <span class="fig">${s.n}</span> seeds (<span class="fig">95%</span> t interval minus <span class="fig">${Math.abs(s.ci95[0]).toFixed(2)}</span> to <span class="fig">${s.ci95[1].toFixed(2)}</span>): ${s.verdict}. At <span class="fig">0.03</span> the bias residual was <span class="fig">0.305</span> to <span class="fig">0.306</span> for both variants in every seed.</p>
      <h3>Checks on our numbers</h3>
      <p>${esc(claim(d, "C7").text)} ${esc(claim(d, "C8").text)}</p>
    </article>
  </section>

  <section id="bench" class="bench" aria-labelledby="h-bench" tabindex="-1">
    <h2 id="h-bench">Seed bench: our reimplementation, weight-only GC, <span class="fig">8</span> seeds</h2>
    <p class="muted">Pick a seed to read its saved runs, compare it with another seed, and export its sheet. Every value comes from the validated run log.</p>
    <div class="bench-grid">
      <div class="bench-controls">
        <fieldset>
          <legend>Seed</legend>
          <div class="seed-list">${seeds.map((x) => `<button type="button" class="seed" data-seed="${x}" aria-pressed="false">Seed ${x}</button>`).join("")}</div>
        </fieldset>
        <label class="cmp">Compare with
          <select id="compare">${seeds.map((x) => `<option value="${x}">Seed ${x}</option>`).join("")}</select>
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
      <p>One model row and one target. Our target is weaker than the paper's and further out of reach, the retrain is short, and the seed is the only independent unit (<span class="fig">8</span> seeds). ${esc(claim(d, "C10").text)}</p>
    </details>
    <details><summary>Evidence</summary>
      <ul class="claims">${d.claims.map((c) => `<li><span class="fig">${c.id}</span> ${esc(c.text)}</li>`).join("")}</ul>
      <p class="muted fig">data sha256 ${d.data_sha256.slice(0, 16)}</p>
    </details>
    <details><summary>Sources and licenses</summary>
      <p>Paper: <a href="https://arxiv.org/abs/2303.03592">arXiv <span class="fig">2303.03592</span></a>. Upstream code (github.com/watml/plim) carries no license, so it was read but not run or copied. Dataset: MNIST. Site text and code are our own.</p>
    </details>
  </section>`;

  const seedButtons = [...app.querySelectorAll<HTMLButtonElement>("button.seed")];
  const select = app.querySelector<HTMLSelectElement>("#compare")!;
  const update = () => {
    seedButtons.forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.seed) === seed)));
    [...select.options].forEach((o) => { o.disabled = Number(o.value) === seed; });
    if (compare === seed) compare = seeds.find((x) => x !== seed)!;
    select.value = String(compare);
    app.querySelector("#sheet")!.innerHTML = `<p class="fig seedname">Seed ${seed}</p>${sheet(d, seed)}`;
    app.querySelector("#cmpsheet")!.innerHTML = `<p class="fig seedname">Seed ${compare}</p>${sheet(d, compare)}`;
    const a = seedRows(d, seed), b = seedRows(d, compare);
    const diff = (a.w003.drop - b.w003.drop) * 100;
    app.querySelector("#result")!.textContent = `Seed ${seed}: drop ${pts(a.w003.drop)} at 0.03 and ${pts(a.w01.drop)} at 0.1. Seed ${compare}: ${pts(b.w003.drop)} and ${pts(b.w01.drop)}. At 0.03, seed ${seed} is ${Math.abs(diff).toFixed(2)} points ${diff >= 0 ? "above" : "below"} seed ${compare}.`;
    drawSlopes(app.querySelector("#slopes")!, d.runs, seeds, seed, compare);
    writePrefs(PREFS_KEY, { seed, compare });
  };
  seedButtons.forEach((b) => b.addEventListener("click", () => { seed = Number(b.dataset.seed); update(); }));
  select.addEventListener("change", () => { compare = Number(select.value); update(); });

  const playstate = app.querySelector<HTMLElement>("#playstate")!;
  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const playback = new Playback(seeds.length, 900, (i) => { seed = seeds[i]; update(); }, (st) => { playstate.textContent = st; });
  playBtn.hidden = reducedMotion.matches;
  playBtn.addEventListener("click", () => playback.play());
  app.querySelector("#pause")!.addEventListener("click", () => playback.pause());
  app.querySelector("#reset")!.addEventListener("click", () => playback.reset());

  app.querySelector("#export")!.addEventListener("click", () => {
    const r = seedRows(d, seed), c = seedRows(d, compare);
    downloadJson(`gradient-canceling-seed-${seed}.json`, { kind: "seed-sheet", seed, compare_seed: compare, runs: [r.w003, r.w01, r.f003], compare_runs: [c.w003, c.w01, c.f003] }, d, ["C1", "C3", "C5", "C6"]);
  });
  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.runs) || !data.head) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
