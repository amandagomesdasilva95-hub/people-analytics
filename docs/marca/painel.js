"use strict";
/* Base comum dos painéis: formatos, gráficos em SVG, página 16:9 e navegação. */
const $ = s => document.querySelector(s);
const ROXO = "var(--roxo)", AZUL = "var(--azul)", ROSA = "var(--rosa)";
const MES = ["jan","fev","mar","abr","mai","jun","jul","ago","set","out","nov","dez"];
const num = (v, c = 0) => v.toLocaleString("pt-BR", {minimumFractionDigits: c, maximumFractionDigits: c});
const pct = v => num(100 * v, 1) + "%";
let aba = 0, fila = []; // os gráficos só são desenhados quando todos já têm lugar na página

/* tabela compacta {colunas, linhas} em lista de objetos */
const abrir = t => t.linhas.map(l => Object.fromEntries(t.colunas.map((c, i) => [c, l[i]])));

/* ---------- página 16:9 ---------- */
const palco = () => document.body.classList.contains("palco");
const xLocal = (e, svg) => { const r = svg.getBoundingClientRect(); return (e.clientX - r.left) * svg.clientWidth / r.width; };
function ajustar() {
  const p = $(".pag"), usa = innerWidth >= 900 && innerWidth / innerHeight >= 1.2;
  document.body.classList.toggle("palco", usa);
  if (!usa) { p.style.cssText = document.body.style.overflow = ""; return; }
  const ideal = Math.min(innerWidth / 1280, innerHeight / 720), z = Math.max(.7, ideal);
  document.body.style.overflow = ideal < .7 ? "auto" : ""; // abaixo disso o texto ficaria pequeno demais
  p.style.transform = `scale(${z})`;
  p.style.left = Math.max(0, (innerWidth - 1280 * z) / 2) + "px";
  p.style.top = Math.max(0, (innerHeight - 720 * z) / 2) + "px";
}

/* ---------- gráficos ---------- */
const esc = s => String(s).replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;");
function moldura(titulo, series, fmt, desenha, alt = 300) {
  const s = document.createElement("section");
  s.className = "graf";
  const cab = series[0].dados.map(d => d[0]);
  s.innerHTML = `<h2>${titulo}</h2><div class="leg">${series.length > 1 ? series.map(x => `<span><i style="background:${x.cor}"></i>${x.nome}</span>`).join("") : ""}</div>` +
    `<svg role="img" aria-label="${esc(titulo)}. Valores na tabela abaixo."></svg><details><summary>Ver dados</summary><div class="rol"><table><tr><th></th>${series.map(x => `<th>${x.nome}</th>`).join("")}</tr>` +
    cab.map((c, i) => `<tr><td>${c}</td>${series.map(x => `<td>${fmt(x.dados[i][1])}</td>`).join("")}</tr>`).join("") + "</table></div></details>";
  $(".grafs").append(s);
  const svg = s.querySelector("svg");
  if (!palco()) svg.style.height = alt + "px";
  fila.push(() => desenha(svg, svg.clientWidth, palco() ? svg.clientHeight : alt));
}
/* marca: rótulo do ponto em destaque, usado quando um filtro escolhe um dos pontos */
function linhas(titulo, series, fmt, min = 0, marca) {
  moldura(titulo, series, fmt, (svg, w, h) => {
    const n = series[0].dados.length, todos = series.flatMap(s => s.dados.map(d => d[1]));
    const topo = Math.max(...todos), mx = min ? topo + (topo - min) * .15 : topo * 1.12;
    const pad = Math.max(28, series[0].dados[0][0].length * 3.7), X = i => pad + i * (w - 2 * pad) / Math.max(1, n - 1), Y = v => h - 28 - (v - min) / (mx - min) * (h - 48);
    const salto = Math.ceil(n / Math.max(2, Math.floor(w / (2 * pad + 16))));
    let s = `<line x1="0" x2="${w}" y1="${h - 28}" y2="${h - 28}" stroke="var(--cinza)"/>`;
    for (let i = 0; i < n; i += salto) s += `<text x="${X(i)}" y="${h - 9}" text-anchor="middle">${series[0].dados[i][0]}</text>`;
    s += `<line class="guia" y1="8" y2="${h - 28}" stroke="var(--cinza)" opacity="0"/>`;
    for (const r of series) {
      s += `<polyline fill="none" stroke="${r.cor}" stroke-width="2" stroke-linejoin="round" points="${r.dados.map((d, i) => X(i) + "," + Y(d[1])).join(" ")}"/>`;
      const pontos = new Set([0, n - 1]), foco = r.dados.findIndex(d => d[0] === marca);
      if (foco >= 0) pontos.add(foco);
      for (const i of pontos) {
        const acima = r.dados[i][1] >= Math.max(...series.map(q => q.dados[i][1]));
        s += `<circle cx="${X(i)}" cy="${Y(r.dados[i][1])}" r="${i === foco ? 6 : 4}" fill="${i === foco ? ROSA : r.cor}" stroke="#fff" stroke-width="2"/>` +
          `<text class="v" x="${X(i)}" y="${Y(r.dados[i][1]) + (acima ? -11 : 20)}" text-anchor="middle">${fmt(r.dados[i][1])}</text>`;
      }
    }
    svg.innerHTML = s;
    const guia = svg.querySelector(".guia");
    svg.onpointermove = e => {
      const i = Math.max(0, Math.min(n - 1, Math.round((xLocal(e, svg) - pad) / ((w - 2 * pad) / Math.max(1, n - 1)))));
      guia.setAttribute("x1", X(i)); guia.setAttribute("x2", X(i)); guia.setAttribute("opacity", 1);
      dica(e, series[0].dados[i][0] + "\n" + series.map(r => (series.length > 1 ? r.nome + ": " : "") + fmt(r.dados[i][1])).join("\n"));
    };
    svg.onpointerleave = () => { guia.setAttribute("opacity", 0); dica(); };
  });
}
/* destaque: nome da barra em rosa. Sem ele, só o filtro escolhido recebe cor. */
function barras(titulo, itens, fmt, filtra = true, destaque) {
  const sel = filtra ? $("#area").value : "";
  moldura(titulo, [{nome: "Valor", dados: itens.map(i => [i.nome, i.v])}], fmt, (svg, w, h) => {
    const mx = Math.max(...itens.map(i => i.v), 1e-9), passo = Math.min(h / itens.length, 62), col = Math.max(...itens.map(i => i.nome.length)) * 6.8 + 10;
    svg.innerHTML = itens.map((d, i) => {
      const foco = sel ? d.id === sel : d.nome === destaque, larg = Math.max(2, (w - col - 68) * d.v / mx), y = i * passo + passo / 2;
      const acao = filtra ? ` class="barra" data-id="${d.id}" tabindex="0" role="button" aria-label="Filtrar ${d.nome}: ${fmt(d.v)}"` : "";
      return `<g${acao}><rect x="0" y="${y - passo / 2}" width="${w}" height="${passo}" fill="transparent"/>` +
        `<text x="${col - 8}" y="${y + 4}" text-anchor="end">${d.nome}</text><rect x="${col}" y="${y - 10}" width="${larg}" height="20" rx="4" fill="${foco ? ROSA : ROXO}"/>` +
        `<text class="v" x="${col + larg + 7}" y="${y + 4}">${fmt(d.v)}</text></g>`;
    }).join("");
    filtrarAoClicar(svg, sel);
  });
}
/* negativo, neutro e positivo em uma barra de 100% */
const inteiro = v => num(v) + "%";
function sentimento(titulo, itens) {
  const partes = [["Negativo", ROSA, "neg"], ["Neutro", "var(--cinza)", "neu"], ["Positivo", ROXO, "pos"]];
  moldura(titulo, partes.map(([nome, cor, k]) => ({nome, cor, dados: itens.map(i => [i.nome, i[k]])})), inteiro, (svg, w, h) => {
    const lado = w > 460, passo = Math.min(50, h / itens.length); // com espaço, a pergunta fica ao lado da barra
    const col = lado ? Math.max(...itens.map(i => i.nome.length)) * 6.6 + 16 : 0, alt = lado ? Math.min(22, passo - 8) : 18;
    svg.innerHTML = itens.map((d, i) => {
      const y = i * passo, topo = lado ? y + (passo - alt) / 2 : y + 21, tot = d.neg + d.neu + d.pos; let x = col;
      return `<text x="${lado ? col - 12 : 0}" y="${lado ? topo + alt / 2 + 4 : y + 14}"${lado ? ' text-anchor="end"' : ""}>${d.nome}</text>` + partes.map(([, cor, k]) => {
        const larg = (w - col) * d[k] / tot, g = `<rect x="${x}" y="${topo}" width="${Math.max(0, larg - 2)}" height="${alt}" fill="${cor}"/>` +
          (larg > 34 ? `<text class="v${k === "pos" ? " claro" : ""}" x="${x + larg / 2}" y="${topo + alt / 2 + 4}" text-anchor="middle">${inteiro(d[k])}</text>` : "");
        x += larg; return g; }).join("") + `<rect data-i="${i}" x="0" y="${y}" width="${w}" height="${passo}" fill="transparent"/>`;
    }).join("");
    svg.onpointermove = e => { const d = itens[e.target.dataset?.i]; d ? dica(e, d.nome + "\n" + partes.map(([nome, , k]) => nome + ": " + inteiro(d[k])).join("\n")) : dica(); };
    svg.onpointerleave = () => dica();
  }, itens.length * 50);
}
function colunas(titulo, series, fmt) {
  moldura(titulo, series, fmt, (svg, w, h) => {
    const n = series[0].dados.length, passo = w / n, larg = Math.min(16, passo / 2 - 3);
    const mx = Math.max(1, ...series.flatMap(s => s.dados.map(d => d[1])));
    let s = `<line x1="0" x2="${w}" y1="${h - 28}" y2="${h - 28}" stroke="var(--cinza)"/>`;
    for (let i = 0; i < n; i++) {
      const c = i * passo + passo / 2;
      series.forEach((r, j) => { const a = (h - 56) * r.dados[i][1] / mx, x = c + (j ? 1 : -larg - 1);
        s += `<rect x="${x}" y="${h - 28 - a}" width="${larg}" height="${a}" rx="2" fill="${r.cor}"/>`; });
      if (w > 620 || i % 3 === 0) s += `<text x="${Math.max(18, c)}" y="${h - 9}" text-anchor="middle">${series[0].dados[i][0]}</text>`;
    }
    svg.innerHTML = s;
    svg.onpointermove = e => { const i = Math.max(0, Math.min(n - 1, Math.floor(xLocal(e, svg) / passo)));
      dica(e, series[0].dados[i][0] + "\n" + series.map(r => r.nome + ": " + fmt(r.dados[i][1])).join("\n")); };
    svg.onpointerleave = () => dica();
  });
}
/* mapa em blocos: um quadro por estado, na posição aproximada. Mais escuro = maior diferença. */
const BLOCOS = {Roraima: ["RR", 1, 0], Amapá: ["AP", 3, 0], Amazonas: ["AM", 1, 1], Pará: ["PA", 2, 1], Maranhão: ["MA", 3, 1], Ceará: ["CE", 4, 1], "Rio Grande do Norte": ["RN", 5, 1],
  Acre: ["AC", 0, 2], Rondônia: ["RO", 1, 2], Tocantins: ["TO", 2, 2], Piauí: ["PI", 3, 2], Pernambuco: ["PE", 4, 2], Paraíba: ["PB", 5, 2],
  "Mato Grosso": ["MT", 1, 3], Goiás: ["GO", 2, 3], Bahia: ["BA", 3, 3], Alagoas: ["AL", 4, 3], Sergipe: ["SE", 5, 3], "Mato Grosso do Sul": ["MS", 1, 4], "Distrito Federal": ["DF", 2, 4], "Minas Gerais": ["MG", 3, 4], "Espírito Santo": ["ES", 4, 4],
  Paraná: ["PR", 1, 5], "São Paulo": ["SP", 2, 5], "Rio de Janeiro": ["RJ", 3, 5], "Santa Catarina": ["SC", 1, 6], "Rio Grande do Sul": ["RS", 1, 7]};
const TONS = ["#4a22b5", "#7450d9", "#9c82e6", "#c6b6f2", "#e8e1fb"];
function mapa(titulo, itens, fmt) {
  const sel = $("#area").value, v = itens.map(i => i.v), mn = Math.min(...v), mx = Math.max(...v);
  moldura(titulo, [{nome: "Valor", dados: itens.map(i => [i.nome, i.v])}], fmt, (svg, w, h) => {
    const a = (h - 4) / 8, l = Math.min(a * 1.9, w / 6), x0 = (w - 6 * l) / 2;
    svg.innerHTML = itens.map(d => {
      const [uf, c, f] = BLOCOS[d.nome], t = Math.min(4, Math.floor(5 * (d.v - mn) / (mx - mn || 1))), claro = t < 2 ? " claro" : "", x = x0 + c * l, y = 2 + f * a;
      return `<g class="barra" data-id="${d.id}" tabindex="0" role="button" aria-label="Filtrar ${d.nome}: ${fmt(d.v)}"><rect x="${x + 2}" y="${y + 2}" width="${l - 4}" height="${a - 4}" rx="4" fill="${TONS[t]}"${d.id === sel ? ` stroke="${ROSA}" stroke-width="3"` : ""}/>` +
        `<text class="v${claro}" x="${x + l / 2}" y="${y + a / 2 + 4}" text-anchor="middle">${uf}${l > 70 ? " " + fmt(d.v) : ""}</text></g>`;
    }).join("");
    svg.querySelectorAll(".barra").forEach((g, i) => { g.onpointermove = e => dica(e, itens[i].nome + "\n" + fmt(itens[i].v)); g.onpointerleave = () => dica(); });
    filtrarAoClicar(svg, sel);
  }, 380);
}
/* clicar em uma barra ou estado filtra o painel inteiro; clicar de novo limpa */
function filtrarAoClicar(svg, sel) {
  svg.querySelectorAll(".barra").forEach(g => {
    const troca = () => { $("#area").value = sel === g.dataset.id ? "" : g.dataset.id; desenhar(); };
    g.onclick = troca;
    g.onkeydown = e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); troca(); } };
  });
}
function dica(e, t) {
  const d = $("#dica");
  if (!e) { d.style.opacity = 0; return; }
  d.textContent = t; d.style.opacity = 1;
  d.style.left = Math.min(e.clientX + 14, innerWidth - d.offsetWidth - 8) + "px";
  d.style.top = Math.max(8, e.clientY - d.offsetHeight - 10) + "px";
}

/* ---------- navegação ---------- */
function mostrar(p) {
  $("#contexto").textContent = "People Analytics · " + p.contexto; // período e filtro valem para todas as abas
  if (p.fonte) $("#fonte").textContent = p.fonte;
  document.querySelectorAll("nav button").forEach((b, i) => { b.setAttribute("aria-selected", i === aba); b.tabIndex = i === aba ? 0 : -1; });
  $("#frase").textContent = p.frase;
  $(".cartoes").innerHTML = p.cartoes.map(([n, v, d]) => `<div class="cartao"><p>${n}</p><b>${v}</b><small>${d}</small></div>`).join("");
  const y = scrollY;
  $(".grafs").innerHTML = ""; dica(); fila = []; p.graf(); fila.forEach(f => f()); scrollTo(0, y);
}
function iniciar(abas) {
  $("nav").hidden = abas.length < 2;
  abas.forEach(([nome], i) => {
    const b = document.createElement("button");
    b.textContent = nome; b.setAttribute("role", "tab");
    b.onclick = () => { aba = i; desenhar(); };
    b.onkeydown = e => { const p = {ArrowRight: 1, ArrowLeft: -1}[e.key]; if (p) { aba = (aba + p + abas.length) % abas.length; desenhar(); document.querySelectorAll("nav button")[aba].focus(); } };
    $("nav").append(b);
  });
  document.querySelectorAll("select").forEach(s => s.onchange = desenhar);
  let w = innerWidth, espera;
  addEventListener("resize", () => { const antes = palco(); ajustar(); if (innerWidth !== w || antes !== palco()) { w = innerWidth; clearTimeout(espera); espera = setTimeout(desenhar, 120); } });
  ajustar(); desenhar();
}
const semDados = () => { $("#frase").textContent = "Não foi possível carregar os dados. Recarregue a página."; };
