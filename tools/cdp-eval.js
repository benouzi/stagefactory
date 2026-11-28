// Exécute une expression dans la page d'une fenêtre lancée avec --remote-debugging-port (sans Playwright, qui détourne les téléchargements).
// node tools/cdp-eval.js <port> "<expression>"
const [port, expr] = process.argv.slice(2);
(async () => { const l = await (await fetch('http://127.0.0.1:' + port + '/json/list')).json(), t = l.find(x => x.type === 'page' && x.url.startsWith('http://localhost')); if (!t){ console.error('aucune page'); process.exit(2); }
  const ws = new WebSocket(t.webSocketDebuggerUrl); ws.onopen = () => ws.send(JSON.stringify({ id: 1, method: 'Runtime.evaluate', params: { expression: expr, awaitPromise: true, returnByValue: true, userGesture: true } }));
  ws.onmessage = m => { const j = JSON.parse(m.data); if (j.id === 1){ console.log(JSON.stringify(j.result && j.result.result && j.result.result.value)); ws.close(); process.exit(0); } }; ws.onerror = e => { console.error('ws', e.message || e); process.exit(3); }; })();
