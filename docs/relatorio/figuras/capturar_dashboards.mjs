// Capturas dos dashboards do Metabase para o relatório (ficheiros fig7_3 a fig7_9; secção «Os dashboards no Metabase»
// do cap. 7 e Anexo J).
//
// Abre o Microsoft Edge sem janela e controla-o pelo protocolo DevTools com o WebSocket do Node (>= 22), sem
// dependências. Inicia sessão pela API do Metabase com a conta de administração do .env, abre cada dashboard com os
// filtros por omissão, numa janela com 1 560 px de largura e a altura do dashboard, espera que as consultas terminem,
// esconde os avisos flutuantes do Metabase (por exemplo, o dos filtros de aplicação automática) e grava a página
// inteira em JPEG, à escala 1:1.
//
// Grava também capturas_dashboards.json: por figura, a largura e a altura em px e as linhas de corte, isto é, as
// alturas entre filas de cartões onde nenhum cartão fica cortado. O relatório usa-as para recortar a mesma imagem
// (o Anexo J mostra o topo de cada dashboard ampliado), sem gravar outra imagem no PDF.
//
// Uso (na raiz do repositório, com a stack a correr):
//   node docs/relatorio/figuras/capturar_dashboards.mjs .env docs/relatorio/figuras [--micro-lotes]
// Variáveis opcionais: EDGE (caminho do msedge.exe), QUALIDADE_JPEG (por omissão 75, para o PDF ficar abaixo do
// limite de tamanho), LARGURA (por omissão 1560) e PORTA_DEVTOOLS (por omissão 9333).
import { spawn } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const [ficheiroEnv, pastaSaida, ...opcoes] = process.argv.slice(2);
if (!ficheiroEnv || !pastaSaida) {
  console.error('uso: node capturar_dashboards.mjs <.env> <pasta de saída> [--micro-lotes]');
  process.exit(2);
}
const env = Object.fromEntries(readFileSync(ficheiroEnv, 'utf8').split(/\r?\n/).filter((l) => /^[A-Z_]+=/.test(l))
  .map((l) => { const i = l.indexOf('='); return [l.slice(0, i), l.slice(i + 1).trim().replace(/^["']|["']$/g, '')]; }));
const BASE = `http://127.0.0.1:${env.METABASE_PORT || 13000}`;
const EDGE = process.env.EDGE || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const QUALIDADE = Number(process.env.QUALIDADE_JPEG || 75);
const LARGURA = Number(process.env.LARGURA || 1560);
const PORTA_DEVTOOLS = Number(process.env.PORTA_DEVTOOLS || 9333);

// Nome do dashboard no Metabase (prefixo) → ficheiro da figura.
const ALVOS = [
  ['1 · ', 'fig7_3_dashboard1_tendencias'],
  ['2 · ', 'fig7_4_dashboard2_deteccao'],
  ['3 · ', 'fig7_5_dashboard3_previsoes'],
  ['4 · ', 'fig7_6_dashboard4_avaliacao'],
  ['5 · ', 'fig7_7_dashboard5_google_trends'],
  ['6 · ', 'fig7_8_dashboard6_qualidade'],
  ['7 · ', 'fig7_9_dashboard7_loja'],
];
if (opcoes.includes('--micro-lotes')) ALVOS.push(['Micro-lotes', 'microlotes_demo']);

const espera = (ms) => new Promise((r) => setTimeout(r, ms));

async function sessaoMetabase() {
  const r = await fetch(`${BASE}/api/session`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username: env.METABASE_ADMIN_EMAIL, password: env.METABASE_ADMIN_PASSWORD }),
  });
  const s = await r.json();
  if (!s.id) throw new Error(`início de sessão no Metabase falhou (HTTP ${r.status})`);
  return s.id;
}

async function ligarCdp(url) {
  const ws = new WebSocket(url);
  await new Promise((ok, erro) => { ws.onopen = ok; ws.onerror = erro; });
  let seq = 0;
  const pendentes = new Map();
  const ouvintes = [];
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data);
    if (m.id && pendentes.has(m.id)) {
      const { ok, erro } = pendentes.get(m.id);
      pendentes.delete(m.id);
      if (m.error) erro(new Error(`${m.error.message} (${m.error.code})`)); else ok(m.result);
    } else if (m.method) ouvintes.forEach((f) => f(m));
  };
  const enviar = (method, params = {}) => new Promise((ok, erro) => {
    const id = ++seq;
    pendentes.set(id, { ok, erro });
    ws.send(JSON.stringify({ id, method, params }));
  });
  return { enviar, ouvir: (f) => ouvintes.push(f), fechar: () => ws.close() };
}

// Espera até não haver pedidos à API há `calma` ms (mínimo `minimo` ms; máximo `maximo` ms).
async function esperarRede(estado, minimo = 4000, calma = 2500, maximo = 90000) {
  const inicio = Date.now();
  while (Date.now() - inicio < maximo) {
    await espera(250);
    const decorrido = Date.now() - inicio;
    if (decorrido >= minimo && estado.ativos.size === 0 && Date.now() - estado.ultimo >= calma) return decorrido;
  }
  throw new Error(`a página não acabou de carregar em ${maximo / 1000} s (${estado.ativos.size} pedidos ativos)`);
}

const sessao = await sessaoMetabase();
const cab = { 'X-Metabase-Session': sessao };
const painéis = (await (await fetch(`${BASE}/api/dashboard`, { headers: cab })).json()).filter((d) => !d.archived);

const perfil = mkdtempSync(join(tmpdir(), 'edge-capturas-'));
const edge = spawn(EDGE, ['--headless=new', '--disable-gpu', `--remote-debugging-port=${PORTA_DEVTOOLS}`,
  `--user-data-dir=${perfil}`, '--no-first-run', '--no-default-browser-check', '--hide-scrollbars',
  '--force-device-scale-factor=1', '--lang=pt-PT', 'about:blank'], { stdio: 'ignore' });
try {
  let alvo;
  for (let i = 0; i < 40 && !alvo; i++) {
    await espera(500);
    try {
      alvo = (await (await fetch(`http://127.0.0.1:${PORTA_DEVTOOLS}/json/list`)).json()).find((t) => t.type === 'page');
    } catch { /* o Edge ainda está a arrancar */ }
  }
  if (!alvo) throw new Error('o Edge não abriu a porta DevTools');
  const cdp = await ligarCdp(alvo.webSocketDebuggerUrl);
  const estado = { ativos: new Set(), ultimo: Date.now() };
  cdp.ouvir((m) => {
    const p = m.params || {};
    if (m.method === 'Network.requestWillBeSent' && p.request.url.startsWith(`${BASE}/api/`)) {
      estado.ativos.add(p.requestId); estado.ultimo = Date.now();
    } else if (m.method === 'Network.loadingFinished' || m.method === 'Network.loadingFailed') {
      if (estado.ativos.delete(p.requestId)) estado.ultimo = Date.now();
    }
  });
  await cdp.enviar('Network.enable');
  await cdp.enviar('Page.enable');
  // O Metabase segue o tema do sistema; para o relatório impresso usa-se sempre o claro.
  await cdp.enviar('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'light' }] });
  await cdp.enviar('Network.setCookie', { name: 'metabase.SESSION', value: sessao, url: BASE, httpOnly: true, sameSite: 'Lax' });

  const figuras = {};
  for (const [prefixo, ficheiro] of ALVOS) {
    const d = painéis.find((x) => x.name.startsWith(prefixo));
    if (!d) { console.error(`sem dashboard «${prefixo}…»`); process.exitCode = 1; continue; }
    await cdp.enviar('Emulation.setDeviceMetricsOverride', { width: LARGURA, height: 1100, deviceScaleFactor: 1, mobile: false });
    await cdp.enviar('Page.navigate', { url: `${BASE}/dashboard/${d.id}` });
    // A grelha está dentro de um contentor com deslocamento próprio: mede-se a sua altura e alarga-se a janela até
    // caber tudo, para que os cartões de baixo também sejam desenhados.
    const medir = async () => (await cdp.enviar('Runtime.evaluate', { returnByValue: true, expression: `(() => {
      const g = document.querySelector('.react-grid-layout');
      if (!g) return null;
      const r = g.getBoundingClientRect();
      return { topo: r.top, altura: r.height };
    })()` })).result.value;
    // Com um perfil novo, o código do Metabase demora a carregar e a rede pode ficar calma antes de o dashboard
    // pedir as consultas: espera-se primeiro pela grelha (até 90 s) e só depois pela rede.
    let m = null;
    for (let t = 0; t < 360 && !m; t++) { await espera(250); m = await medir(); }
    if (!m) throw new Error(`a grelha do dashboard ${d.id} não apareceu`);
    await esperarRede(estado);
    m = await medir();
    const altura = Math.ceil(m.topo + m.altura + 24);
    await cdp.enviar('Emulation.setDeviceMetricsOverride', { width: LARGURA, height: altura, deviceScaleFactor: 1, mobile: false });
    await espera(1500);
    await esperarRede(estado, 3000);
    await espera(1500); // fim das animações dos gráficos
    // Os avisos flutuantes (posição fixa, na parte de baixo da janela) tapariam os cartões de baixo; os cartões e a
    // barra do topo não têm posição fixa nessa zona. Mede-se também cada cartão, para as linhas de corte.
    const pagina = (await cdp.enviar('Runtime.evaluate', { returnByValue: true, expression: `(() => {
      let escondidos = 0;
      for (const e of document.querySelectorAll('body *')) {
        if (getComputedStyle(e).position === 'fixed' && e.getBoundingClientRect().top > innerHeight * 0.6) {
          e.style.setProperty('display', 'none', 'important');
          escondidos++;
        }
      }
      const cartoes = [...document.querySelectorAll('[data-testid="dashcard"]')].map((c) => {
        const r = c.getBoundingClientRect();
        return { y: Math.round(r.top), h: Math.round(r.height) };
      });
      return { escondidos, cartoes };
    })()` })).result.value;
    await espera(300);
    const { data } = await cdp.enviar('Page.captureScreenshot', { format: 'jpeg', quality: QUALIDADE });
    const destino = join(pastaSaida, `${ficheiro}.jpg`);
    writeFileSync(destino, Buffer.from(data, 'base64'));
    // Linha de corte: 3 px abaixo do fundo de um cartão (a meio do intervalo de 6 px entre filas), se nenhum cartão a
    // atravessar. A última é o fim da imagem.
    const fundos = [...new Set(pagina.cartoes.map((c) => c.y + c.h))].sort((a, b) => a - b);
    const cortes = fundos.map((f) => f + 3).filter((y) => y < altura && pagina.cartoes.every((c) => !(c.y < y && c.y + c.h > y)));
    figuras[ficheiro] = { dashboard: d.name, largura: LARGURA, altura, cortes: [...cortes, altura] };
    console.log(`${ficheiro}.jpg  ${LARGURA}×${altura}  ${Math.round(Buffer.byteLength(data, 'base64') / 1024)} KB  `
      + `(dashboard ${d.id}: ${d.name}; ${pagina.cartoes.length} cartões${pagina.escondidos ? `; ${pagina.escondidos} elemento(s) flutuante(s) escondido(s)` : ''})`);
  }
  cdp.fechar();
  const hoje = new Date();
  const dataCaptura = `${hoje.getFullYear()}-${String(hoje.getMonth() + 1).padStart(2, '0')}-${String(hoje.getDate()).padStart(2, '0')}`;
  writeFileSync(join(pastaSaida, 'capturas_dashboards.json'),
    `${JSON.stringify({ data: dataCaptura, qualidade_jpeg: QUALIDADE, figuras }, null, 1)}\n`);
} finally {
  edge.kill();
  await espera(1000);
  try { rmSync(perfil, { recursive: true, force: true }); } catch { /* o Edge pode ainda ter ficheiros abertos */ }
}
