// Live UI smoke test via a headless Chrome session on localhost:9222.
import fs from 'node:fs';

const target = await fetch('http://127.0.0.1:9222/json/new?about:blank', {method: 'PUT'}).then(r => r.json());
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((resolve, reject) => {
  ws.onopen = resolve;
  ws.onerror = reject;
});
let sequence = 0;
const pending = new Map();
const errors = [];
ws.onmessage = (event) => {
  const msg = JSON.parse(event.data);
  if (msg.id) {
    const request = pending.get(msg.id);
    pending.delete(msg.id);
    if (msg.error) request.reject(Error(msg.error.message));
    else request.resolve(msg.result);
  } else if (msg.method === 'Runtime.exceptionThrown') {
    errors.push(msg.params.exceptionDetails);
  }
};

function send(method, params = {}) {
  return new Promise((resolve, reject) => {
    const id = ++sequence;
    pending.set(id, {resolve, reject});
    ws.send(JSON.stringify({id, method, params}));
  });
}

async function evaluate(expression) {
  const response = await send('Runtime.evaluate', {expression, returnByValue: true, awaitPromise: true});
  if (response.exceptionDetails) throw Error(JSON.stringify(response.exceptionDetails));
  return response.result.value;
}

async function until(expression, timeout = 12000) {
  const start = Date.now();
  while (Date.now() - start < timeout) {
    if (await evaluate(expression)) return;
    await new Promise(r => setTimeout(r, 250));
  }
  throw Error('Timed out: ' + expression);
}

async function select(id, value) {
  await evaluate("(() => { const s = document.getElementById(" + JSON.stringify(id) +
    "); s.value = " + JSON.stringify(value) + "; s.dispatchEvent(new Event('change')); })()");
}

const result = {};
try {
  await send('Runtime.enable');
  await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride', {width: 1440, height: 1000, deviceScaleFactor: 1, mobile: false});
  await send('Page.navigate', {url: 'http://127.0.0.1:8050'});
  await until('document.querySelectorAll("#details tbody tr").length === 202 && !!Chart.getChart("mainChart")');
  await select('filter-thuong_hieu', 'Apple');
  await until('document.querySelectorAll("#details tbody tr").length === 66');
  result.filteredPrices = 66;
  result.datasets = {};
  const counts = {danh_gia: 204, thi_phan: 35, doanh_so_tmdt: 16, ban_le: 4};
  for (const [dataset, count] of Object.entries(counts)) {
    await select('dataset', dataset);
    await until('document.querySelectorAll("#details tbody tr").length === ' + count);
    result.datasets[dataset] = count;
    if (dataset === 'thi_phan') {
      result.missingQuarter = await evaluate(`(() => {
        const chart = Chart.getChart('mainChart');
        const index = chart.data.labels.indexOf('Q4/2025');
        return index >= 0 && chart.data.datasets.every(s => s.data[index] === null);
      })()`);
      if (!result.missingQuarter) throw Error('Missing quarter has no chart gap');
      await select('filter-loai_ky', 'Năm');
      await until('document.querySelectorAll("#details tbody tr").length === 5');
    }
  }
  await evaluate('document.querySelector("[data-tab=sql]").click(); document.getElementById("executeSql").click()');
  await until('document.querySelectorAll("#sqlResult tbody tr").length === 12');
  result.sql = await evaluate('document.getElementById("sqlTiming").textContent');
  await evaluate('document.querySelector("[data-tab=etl]").click()');
  await until('document.querySelectorAll("#quality tbody tr").length === 9');
  await until('document.querySelectorAll("#benchmark tbody tr").length === 5');
  await evaluate('document.getElementById("runTests").click()');
  await until('document.querySelectorAll("#testResults tbody tr").length === 5');
  await evaluate('document.querySelector("[data-tab=dashboard]").click()');
  await select('dataset', 'gia_san_pham');
  await until('document.querySelectorAll("#details tbody tr").length === 66');
  await send('Emulation.setDeviceMetricsOverride', {width: 390, height: 844, deviceScaleFactor: 1, mobile: true});
  await until('document.documentElement.clientWidth === 390 && document.documentElement.scrollWidth <= 391');
  result.mobile = await evaluate('({viewport: document.documentElement.clientWidth, document: document.documentElement.scrollWidth})');
  await evaluate(`window.originalFetch = window.fetch;
    window.fetch = () => Promise.resolve(new Response(JSON.stringify({error: 'Kiểm thử API lỗi'}), {status: 503}));
    document.getElementById('filter-thuong_hieu').dispatchEvent(new Event('change'));`);
  await until('document.getElementById("status").classList.contains("error")');
  if (await evaluate('document.querySelectorAll("#details tbody tr").length || !!Chart.getChart("mainChart")')) {
    throw Error('Stale results visible after API failure');
  }
  await evaluate(`window.fetch = window.originalFetch;
    document.getElementById('filter-thuong_hieu').dispatchEvent(new Event('change'));`);
  await until('document.querySelectorAll("#details tbody tr").length === 66');
  if (errors.length) throw Error('Browser JavaScript exception');
  result.status = 'PASS';
} catch (error) {
  result.status = 'FAIL';
  result.error = String(error);
  process.exitCode = 1;
} finally {
  result.javascriptErrors = errors;
  fs.mkdirSync('output/real', {recursive: true});
  fs.writeFileSync('output/real/browser_smoke.json', JSON.stringify(result, null, 2));
  console.log(JSON.stringify(result, null, 2));
  ws.close();
  await fetch('http://127.0.0.1:9222/json/close/' + target.id).catch(() => {});
}
