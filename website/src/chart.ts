interface Run { seed: number; eps_d: number; variant: string; drop: number }

const PAPER = { low: 22.97, high: 63.83 };
const W = 520, H = 380, L = 64, R = 132, T = 24, B = 48, MAX = 70;

const y = (v: number) => T + (H - T - B) * (1 - v / MAX);

export function drawSlopes(host: HTMLElement, runs: Run[], seeds: number[], selected: number, compare: number): void {
  const x0 = L, x1 = W - R;
  const drop = (seed: number, eps: number) => runs.find((r) => r.seed === seed && r.eps_d === eps && r.variant === "weight")!.drop * 100;
  const grid = [0, 10, 20, 30, 40, 50, 60, 70].map((v) => `<line class="grid" x1="${x0}" x2="${x1}" y1="${y(v)}" y2="${y(v)}"/><text class="tick" x="${x0 - 10}" y="${y(v) + 4}" text-anchor="end">${v}</text>`).join("");
  const ly: Record<number, number> = { [selected]: y(drop(selected, 0.1)) + 4, [compare]: y(drop(compare, 0.1)) + 4 };
  if (Math.abs(ly[selected] - ly[compare]) < 16) {
    const up = ly[selected] <= ly[compare] ? selected : compare, down = up === selected ? compare : selected;
    const mid = (ly[selected] + ly[compare]) / 2;
    ly[up] = mid - 8; ly[down] = mid + 8;
  }
  const order = [...seeds.filter((s) => s !== selected && s !== compare), compare, selected];
  const lines = order.map((s) => {
    const cls = s === selected ? "sel" : s === compare ? "cmp" : "seedline";
    const a = drop(s, 0.03), b = drop(s, 0.1);
    const label = s === selected || s === compare ? `<text class="lab ${cls}" x="${x1 + 10}" y="${ly[s]}">seed ${s}</text>` : "";
    return `<g class="${cls}"><line x1="${x0}" x2="${x1}" y1="${y(a)}" y2="${y(b)}"/><circle cx="${x0}" cy="${y(a)}" r="4"/><circle cx="${x1}" cy="${y(b)}" r="4"/>${label}</g>`;
  }).join("");
  const paper = `<g class="paper"><line x1="${x0}" x2="${x1}" y1="${y(PAPER.low)}" y2="${y(PAPER.high)}"/><text class="lab" x="${x1 + 10}" y="${y(PAPER.high) + 4}">paper</text></g>`;
  const rows = seeds.map((s) => `<tr><th scope="row">Seed ${s}</th><td>${drop(s, 0.03).toFixed(2)}</td><td>${drop(s, 0.1).toFixed(2)}</td></tr>`).join("");
  host.innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Accuracy drop per seed at poison ratio 0.03 and 0.1, seed ${selected} highlighted, with the paper's line">
    ${grid}
    <line class="axis" x1="${x0}" x2="${x0}" y1="${T}" y2="${H - B}"/><line class="axis" x1="${x1}" x2="${x1}" y1="${T}" y2="${H - B}"/>
    <text class="tick" x="${x0}" y="${H - B + 24}" text-anchor="middle">0.03</text><text class="tick" x="${x1}" y="${H - B + 24}" text-anchor="middle">0.1</text>
    <text class="tick" x="${(x0 + x1) / 2}" y="${H - 8}" text-anchor="middle">poison ratio epsilon_d</text>
    ${paper}${lines}
  </svg>
  <div class="sr-only"><table><caption>Drop in points per seed</caption><thead><tr><th scope="col">Seed</th><th scope="col">At 0.03</th><th scope="col">At 0.1</th></tr></thead><tbody>${rows}</tbody></table></div>`;
}
