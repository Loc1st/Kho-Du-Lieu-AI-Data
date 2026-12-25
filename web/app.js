'use strict';

const $ = (id) => document.getElementById(id);
const fmt = new Intl.NumberFormat('vi-VN', {maximumFractionDigits: 2});
const pct = new Intl.NumberFormat('vi-VN', {style: 'percent', maximumFractionDigits: 2});
const labels = {
  ky: 'Kỳ / ngày thu thập', loai_ky: 'Loại kỳ', nam: 'Năm', thuong_hieu: 'Thương hiệu',
  mau_dien_thoai: 'Mẫu điện thoại', chuoi: 'Chuỗi', phan_khuc_gia: 'Phân khúc giá',
  khu_vuc: 'Khu vực', da_mua_hang_xac_thuc: 'Mua hàng xác thực', to_chuc_nguon: 'Tổ chức nguồn',
  doi_tuong: 'Phạm vi TMĐT', thuong_hieu_hoac_nganh: 'Hãng / ngành', doanh_nghiep: 'Doanh nghiệp',
  sku: 'SKU', kenh: 'Kênh', nguoi_ban: 'Người bán', ram_gb: 'RAM (GB)', bo_nho_gb: 'Bộ nhớ (GB)',
  gia_ban_vnd: 'Giá niêm yết (VND)', gia_goc_vnd: 'Giá gốc (VND)', luot_ban_hien_thi: 'Lượt bán hiển thị',
  giam_gia_phan_tram: 'Giảm giá', diem_danh_gia: 'Điểm hiển thị', so_luot_danh_gia: 'Lượt đánh giá hiển thị',
  so_niem_yet: 'Dòng niêm yết', so_mau: 'Mẫu điện thoại', so_thuong_hieu: 'Thương hiệu',
  gia_thap_nhat: 'Giá thấp nhất (VND)', gia_cao_nhat: 'Giá cao nhất (VND)',
  ma_danh_gia: 'Mã đánh giá', bien_the_da_mua: 'Biến thể mua', diem_sao: 'Số sao',
  ngay_danh_gia_tuyet_doi: 'Ngày đánh giá', noi_dung_danh_gia: 'Nội dung',
  so_danh_gia: 'Đánh giá', so_co_sao: 'Đánh giá có sao', sao_tb: 'Sao trung bình',
  thu_hang: 'Hạng', thi_phan: 'Thị phần xuất xưởng', pham_vi: 'Phạm vi',
  so_quan_sat: 'Dòng dữ liệu', so_ky: 'Số kỳ', so_pham_vi: 'Số phạm vi',
  doanh_so_ty_vnd: 'Doanh số TMĐT (tỷ VND)', tang_truong_yoy: 'Tăng trưởng YoY',
  doanh_thu_ty_vnd: 'Doanh thu chuỗi (tỷ VND)', so_cua_hang_cuoi_nam: 'Cửa hàng cuối năm',
  so_chuoi: 'Số chuỗi', so_co_doanh_thu: 'Dòng có doanh thu', link_nguon: 'Nguồn', ghi_chu: 'Ghi chú',
  run_id: 'Mã lần nhập', workbook: 'Workbook', trang_thai: 'Trạng thái',
  bat_dau: 'Bắt đầu', ket_thuc: 'Kết thúc', loi: 'Lỗi', sheet: 'Sheet', so_dong_staging: 'Dòng staging',
  so_dong_du_lieu: 'Dòng dữ liệu / tài liệu', so_dong_hop_le: 'Hợp lệ', so_dong_loi: 'Dòng lỗi',
  null_theo_cot: 'Ô thiếu theo cột', dong_excel: 'Dòng Excel', ly_do: 'Lý do',
  kiem_tra: 'Kiểm tra', chi_tiet: 'Kết quả', truy_van: 'Truy vấn', dong_source: 'Dòng Source',
  dong_dw: 'Dòng DW', bang_nhau: 'Khớp', lap: 'Số lần đo', source_ms: 'Source (ms)', dw_ms: 'DW (ms)'
};
const datasets = {
  gia_san_pham: {
    title: 'Giá niêm yết trung bình theo hãng (VND)',
    note: 'Mỗi dòng là một SKU tại chuỗi, người bán và ngày thu thập. Lượt bán hiển thị do website công bố.',
    cols: 'ky thuong_hieu mau_dien_thoai sku chuoi nguoi_ban kenh khu_vuc ram_gb bo_nho_gb phan_khuc_gia gia_ban_vnd gia_goc_vnd giam_gia_phan_tram diem_danh_gia so_luot_danh_gia luot_ban_hien_thi'
  },
  danh_gia: {
    title: 'Số đánh giá công khai theo hãng',
    note: 'Sao trung bình chỉ tính các dòng có sao. Ngày thu thập và ngày đánh giá có ý nghĩa riêng.',
    cols: 'ma_danh_gia ky ngay_danh_gia_tuyet_doi thuong_hieu mau_dien_thoai bien_the_da_mua chuoi diem_sao da_mua_hang_xac_thuc noi_dung_danh_gia'
  },
  thi_phan: {
    title: 'Thị phần xuất xưởng smartphone (%)',
    note: 'Nguồn Canalys và Omdia công bố top 5. Q4/2025 thiếu số liệu. Cả năm 2025 nằm trong loại kỳ Năm.',
    cols: 'loai_ky ky thu_hang thuong_hieu thi_phan to_chuc_nguon pham_vi'
  },
  doanh_so_tmdt: {
    title: 'Doanh số TMĐT theo chỉ tiêu công bố (tỷ VND)',
    note: 'Số liệu Metric trên bốn sàn. Phạm vi toàn sàn, theo ngành và toàn ngành có thể giao nhau.',
    cols: 'ky loai_ky doi_tuong thuong_hieu_hoac_nganh doanh_so_ty_vnd tang_truong_yoy kenh to_chuc_nguon'
  },
  ban_le: {
    title: 'Doanh thu toàn chuỗi bán lẻ (tỷ VND)',
    note: 'Doanh thu chuỗi có thể gồm nhiều ngành hàng. Số cửa hàng tính ở thời điểm cuối năm.',
    cols: 'nam doanh_nghiep chuoi doanh_thu_ty_vnd tang_truong_yoy so_cua_hang_cuoi_nam'
  }
};
const percentColumns = new Set(['thi_phan', 'tang_truong_yoy', 'giam_gia_phan_tram']);
const longColumns = new Set(['ghi_chu', 'noi_dung_danh_gia', 'null_theo_cot', 'ly_do', 'chi_tiet']);
let filterOptions, chart, overviewVersion = 0;
const retainedFilters = {};

function node(tag, content) {
  const el = document.createElement(tag);
  if (content !== undefined) el.textContent = content;
  return el;
}

function formatted(key, value) {
  if (value === null || value === undefined) return '—';
  if (key === 'bang_nhau') return String(value).toLowerCase() === 'true' ? 'Có' : 'Không';
  if (typeof value === 'object') {
    return Object.entries(value).map(([k, v]) => k + ' (' + fmt.format(v) + ')').join(', ') || '—';
  }
  if (typeof value !== 'number') return String(value);
  if (key === 'nam' || key === 'dong_excel') return String(value);
  return percentColumns.has(key) ? pct.format(value) : fmt.format(value);
}

function table(id, rows, columns = Object.keys(rows[0] || {})) {
  const host = $(id);
  host.replaceChildren();
  if (!rows.length) {
    host.append(node('p', 'Không có bản ghi.'));
    return;
  }
  const tbl = node('table');
  const header = tbl.createTHead().insertRow();
  for (const key of columns) {
    const th = node('th', labels[key] || key);
    th.scope = 'col';
    header.append(th);
  }
  const body = tbl.createTBody();
  for (const row of rows) {
    const tr = body.insertRow();
    for (const key of columns) {
      const td = tr.insertCell();
      if (longColumns.has(key)) td.className = 'note';
      if (key === 'link_nguon' && /^https?:\/\//i.test(row[key])) {
        const link = node('a', row.ma_nguon || 'Mở nguồn');
        link.href = row[key];
        link.target = '_blank';
        link.rel = 'noopener noreferrer';
        td.append(link);
      } else {
        td.textContent = formatted(key, row[key]);
      }
    }
  }
  host.append(tbl);
}

function status(message = '', error = false) {
  $('status').textContent = message;
  $('status').hidden = !message;
  $('status').classList.toggle('error', error);
}

async function api(path, payload) {
  const options = payload === undefined ? {} : {
    method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload)
  };
  const response = await fetch(path, options);
  const body = await response.json();
  if (!response.ok) throw new Error(body.error || 'HTTP ' + response.status);
  return body;
}

function selectOptions(select, values, placeholder, current) {
  select.replaceChildren();
  if (placeholder) select.add(new Option(placeholder, ''));
  for (const value of values) {
    const [label, key] = Array.isArray(value) ? value : [value, value];
    select.add(new Option(label, key));
  }
  if (current !== undefined) select.value = current;
}

function renderFilters() {
  const dataset = $('dataset').value;
  const defaults = dataset === 'thi_phan' ? {loai_ky: 'Quý'} : {};
  const values = retainedFilters[dataset] ||= defaults;
  $('filters').replaceChildren();
  for (const [field, options] of Object.entries(filterOptions[dataset])) {
    const group = node('div');
    group.className = 'filter-group';
    const label = node('label', labels[field]);
    const select = node('select');
    select.id = 'filter-' + field;
    select.name = field;
    label.htmlFor = select.id;
    selectOptions(select, options, 'Tất cả', values[field]);
    select.addEventListener('change', () => {
      values[field] = select.value;
      loadOverview();
    });
    group.append(label, select);
    $('filters').append(group);
  }
}

const colors = ['#38bdf8', '#a78bfa', '#34d399', '#fbbf24', '#fb7185', '#60a5fa', '#e879f9', '#f97316'];

function quarterLabels(rows) {
  const indices = rows.map((r) => r.nam * 4 + r.quy - 1);
  const first = Math.min(...indices);
  const last = Math.max(...indices);
  return Array.from({length: last - first + 1}, (_, offset) => {
    const index = first + offset;
    return 'Q' + (index % 4 + 1) + '/' + Math.floor(index / 4);
  });
}

function marketChart(rows) {
  const quarters = rows.filter((r) => r.loai_ky === 'Quý');
  if (!quarters.length) return null;
  const ticks = quarterLabels(quarters);
  const series = new Map();
  for (const row of quarters) {
    const label = row.thuong_hieu + ' · ' + row.to_chuc_nguon;
    if (!series.has(label)) series.set(label, new Map());
    series.get(label).set(row.ky, row.thi_phan * 100);
  }
  const entries = [...series.entries()];
  return {labels: ticks, datasets: entries.map(([label, values], i) => ({
    label, data: ticks.map((tick) => values.get(tick) ?? null),
    borderColor: colors[i % colors.length],
    backgroundColor: colors[i % colors.length],
    borderDash: i >= colors.length ? [5, 4] : [], spanGaps: false
  }))};
}

function renderChart(result, config) {
  const {dataset, rows, rollup} = result;
  chart?.destroy();
  chart = null;
  $('chartPanel').hidden = !rows.length;
  if (!rows.length) return;
  $('chartTitle').textContent = config.title;
  $('datasetNote').textContent = config.note;
  const lines = dataset === 'thi_phan' ? marketChart(rows) : null;
  if (lines) $('chartTitle').textContent = config.title + ' · theo quý';
  let points;
  if (dataset === 'gia_san_pham' || dataset === 'danh_gia') {
    const key = dataset === 'gia_san_pham' ? 'gia_tb_vnd' : 'so_danh_gia';
    points = rollup.map((r) => [r.thuong_hieu + ' · ' + r.ky, r[key]]);
  } else if (dataset === 'thi_phan' && !lines) {
    points = rows.filter((r) => r.loai_ky === 'Năm').map((r) => [
      r.thuong_hieu + ' · ' + r.nam + ' · ' + r.to_chuc_nguon, r.thi_phan * 100
    ]);
    $('chartTitle').textContent = config.title + ' · cả năm';
  } else if (dataset === 'doanh_so_tmdt') {
    points = rows.map((r) => [r.ky + ' · ' + r.thuong_hieu_hoac_nganh, r.doanh_so_ty_vnd, r.doi_tuong]);
  } else {
    points = rows.map((r) => [r.chuoi + ' · ' + r.nam, r.doanh_thu_ty_vnd]);
  }
  chart = new Chart($('mainChart'), {
    type: lines ? 'line' : 'bar',
    data: lines || {
      labels: points.map(([label]) => label),
      datasets: [{label: config.title, data: points.map((p) => p[1]), backgroundColor: colors[0]}]
    },
    options: {
      maintainAspectRatio: false,
      indexAxis: lines ? 'x' : 'y',
      color: '#e2e8f0',
      plugins: {
        legend: {display: Boolean(lines), labels: {color: '#cbd5e1'}},
        tooltip: {callbacks: {afterLabel: (item) => points?.[item.dataIndex]?.[2] || ''}}
      },
      scales: {
        x: {ticks: {color: '#cbd5e1'}, grid: {color: '#334155'}, beginAtZero: !lines},
        y: {ticks: {color: '#cbd5e1'}, grid: {color: '#334155'}, beginAtZero: Boolean(lines)}
      }
    }
  });
}

async function loadOverview() {
  const version = ++overviewVersion;
  const dataset = $('dataset').value;
  const config = datasets[dataset];
  const query = new URLSearchParams({dataset});
  for (const [k, v] of Object.entries(retainedFilters[dataset] || {})) if (v) query.set(k, v);
  status('Đang tải dữ liệu…');
  try {
    const result = await api('/api/overview?' + query);
    if (version !== overviewVersion) return;
    $('kpis').replaceChildren(...Object.entries(result.summary).map(([key, val]) => {
      const card = node('article');
      card.append(node('span', labels[key] || key), node('strong', formatted(key, val)));
      return card;
    }));
    table('details', result.rows, [...config.cols.split(' '), 'link_nguon', 'ghi_chu']);
    renderChart(result, config);
    status(result.rows.length ? '' : 'Không có bản ghi phù hợp bộ lọc.');
  } catch (error) {
    if (version !== overviewVersion) return;
    $('kpis').replaceChildren();
    $('details').replaceChildren();
    renderChart({rows: []}, config);
    status(error.message, true);
  }
}

async function loadEtl(runId) {
  const suffix = runId ? '?' + new URLSearchParams({run_id: runId}) : '';
  const audit = await api('/api/etl' + suffix);
  selectOptions($('runId'), audit.logs.map(r => [r.bat_dau + ' · ' + r.trang_thai, r.run_id]), null, audit.run_id);
  table('etlLogs', audit.logs, ['run_id', 'workbook', 'trang_thai', 'bat_dau', 'ket_thuc', 'loi']);
  table('quality', audit.quality);
  table('rejects', audit.rejects);
  table('testResults', audit.tests);
  table('benchmark', audit.benchmark);
}

const querySamples = [
  ['Giá niêm yết theo hãng', 'SELECT ky, thuong_hieu, COUNT(*) AS so_niem_yet, ROUND(AVG(gia_ban_vnd), 0) AS gia_tb_vnd FROM {table} GROUP BY ky, thuong_hieu ORDER BY ky, thuong_hieu', 'gia_san_pham'],
  ['Số đánh giá theo mẫu', 'SELECT thuong_hieu, mau_dien_thoai, COUNT(*) AS so_danh_gia, COUNT(diem_sao) AS so_co_sao FROM {table} GROUP BY thuong_hieu, mau_dien_thoai ORDER BY so_danh_gia DESC', 'danh_gia'],
  ['Thị phần xuất xưởng', 'SELECT ky, thu_hang, thuong_hieu, thi_phan, to_chuc_nguon FROM {table} ORDER BY ky, thu_hang', 'thi_phan'],
  ['Doanh số TMĐT theo phạm vi', 'SELECT ky, doi_tuong, thuong_hieu_hoac_nganh, doanh_so_ty_vnd FROM {table} ORDER BY ky, doi_tuong', 'doanh_so_tmdt'],
  ['Doanh thu toàn chuỗi', 'SELECT ky, chuoi, doanh_thu_ty_vnd, so_cua_hang_cuoi_nam FROM {table} ORDER BY ky, chuoi', 'ban_le']
];

function setSql() {
  const [, sql, tableName] = querySamples[Number($('sqlSample').value)];
  const prefix = $('sqlDatabase').value === 'phone_real_dw' ? 'vw_' : '';
  $('sqlText').value = sql.replace('{table}', prefix + tableName);
}

async function action(fn, button) {
  if (button) button.disabled = true;
  status();
  try {
    await fn();
  } catch (error) {
    status(error.message, true);
  } finally {
    if (button) button.disabled = false;
  }
}

for (const button of document.querySelectorAll('[data-tab]')) {
  button.addEventListener('click', () => {
    overviewVersion++;
    for (const tab of document.querySelectorAll('[data-tab]')) tab.classList.toggle('active', tab === button);
    for (const pane of document.querySelectorAll('.tab-pane')) pane.classList.toggle('active', pane.id === button.dataset.tab);
    status();
    if (button.dataset.tab === 'etl') action(() => loadEtl());
    if (button.dataset.tab === 'dashboard' && filterOptions) loadOverview();
  });
}
$('dataset').addEventListener('change', () => {
  if (!filterOptions) return;
  renderFilters();
  loadOverview();
});
$('refreshEtl').addEventListener('click', () => action(() => loadEtl(), $('refreshEtl')));
$('runId').addEventListener('change', () => action(() => loadEtl($('runId').value)));
$('runTests').addEventListener('click', () => action(async () => {
  const {tests} = await api('/api/run_tests', {});
  table('testResults', tests);
}, $('runTests')));
selectOptions($('sqlSample'), querySamples.map(([label], index) => [label, index]));
$('sqlSample').addEventListener('change', setSql);
$('sqlDatabase').addEventListener('change', setSql);
setSql();
$('executeSql').addEventListener('click', () => action(async () => {
  $('sqlResult').replaceChildren();
  $('sqlTiming').textContent = '';
  const result = await api('/api/sql', {database: $('sqlDatabase').value, sql: $('sqlText').value});
  table('sqlResult', result.rows, result.columns);
  $('sqlTiming').textContent = formatted('', result.elapsed_ms) + ' ms · ' + result.total_returned +
    ' dòng' + (result.truncated ? ' · đã cắt bớt kết quả' : '');
}, $('executeSql')));
action(async () => {
  status('Đang kết nối dữ liệu…');
  filterOptions = await api('/api/filters');
  renderFilters();
  if ($('dashboard').classList.contains('active')) await loadOverview();
});
