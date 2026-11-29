const cfg = {"labels": ["供电", "租金", "可布展"], "units": ["kW", "元/日", "小时"], "defaults": [18, 3500, 8]};
const $ = (id) => document.getElementById(id);
let report, active, original, submitted;
let epoch = 0;

function node(tag, label, classname) {
  const element = document.createElement(tag);
  if (label !== undefined) element.textContent = label;
  if (classname) element.className = classname;
  return element;
}

async function fetchJSON(path, payload) {
  const request = payload === undefined ? undefined : {
    method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload)
  };
  const response = await fetch(path, request);
  const data = await response.json();
  if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : '请求格式无效');
  return data;
}

function status(value) { $('status-text').textContent = value; }

function badge(key, value) {
  const box = node('div', undefined, 'kpi');
  box.append(node('span', key), node('strong', value));
  return box;
}

function human(value) {
  if (value === null) return '未评估';
  if (typeof value === 'boolean') return value ? '通过' : '未通过';
  if (Array.isArray(value)) return value.length ? value.map(human).join('、') : '无';
  if (typeof value === 'object') {
    if ('label' in value && 'actual' in value) {
      const operator = {min:'≥', max:'≤'}[value.operator] ?? '接近';
      return `${value.label} ${value.actual} ${value.unit}（要求 ${operator}${value.target}）`;
    }
    return Object.entries(value).map(([key, item]) => `${columnNames[key] ?? key} ${human(item)}`).join(' · ');
  }
  return String(value);
}

const columnNames = {
  group:'分组', revision:'版次', from:'生效', to:'截止', score:'分数', matched:'匹配词', channelRanks:'通道排名',
  passed:'准入', measurements:'业务边界', reasons:'原因', rank:'推荐顺序', measures:'实测项',
  components:'分数分量', adjustment:'选取调整', source:'原文', marks:'命中坐标', term:'检索词', span:'原文区间', derived:'扩展',
};

function card(item) {
  const details = node('details', undefined, 'record');
  const title = node('summary', undefined, 'record-summary');
  const state = item.passed !== undefined ? (item.passed ? '通过' : '停用') : (item.status ?? (item.rank ? `第 ${item.rank} 位` : ''));
  title.append(node('code', item.id), node('strong', item.title), node('span', state));
  const facts = node('dl', undefined, 'record-detail');
  for (const [key, value] of Object.entries(item)) {
    if (['id','title'].includes(key) || value === '') continue;
    const pair = node('div');
    pair.append(node('dt', columnNames[key] ?? key), node('dd', human(value)));
    facts.append(pair);
  }
  details.append(title, facts);
  return details;
}

function showStage(index) {
  active = index;
  const stage = report.stages[index];
  $('stage-title').textContent = stage.label;
  $('record-count').textContent = stage.rows.length ? `${stage.rows.length} 条记录` : '当前环节没有结果';
  const body = $('list');
  body.replaceChildren(...stage.rows.map(card));
  for (const button of $('nav').querySelectorAll('button')) {
    if (Number(button.dataset.stage) === active) button.setAttribute('aria-current', 'step');
    else button.removeAttribute('aria-current');
  }
}

function render(data) {
  report = data;
  $('nav').replaceChildren(...data.stages.map((stage, index) => {
    const button = node('button');
    button.type = 'button';
    button.dataset.stage = index;
    button.append(node('span', String(index + 1).padStart(2,'0')), document.createTextNode(stage.label));
    button.addEventListener('click', () => showStage(index));
    return button;
  }));
  const metrics = data.stages.at(-1).metrics;
  $('kpis').replaceChildren(...['可见材料','已召回','已获准','已入选'].map(key => badge(key, metrics[key])));
  const view = $('vista');
  view.replaceChildren();
  visualize(view, data);
  showStage(4);
  $('case-name').textContent = data.scenario.label;
  $('digest').textContent = 'SHA-256 ' + data.digest.slice(0,12);
  status('回放完成');
}

function showError(error) { status(error.message || '服务暂时不可用'); }

async function selectCase() {
  const tick = ++epoch;
  const key = $('scenario').value;
  $('run').disabled = true;
  $('download').disabled = true;
  status('正在载入');
  try {
    const request = await fetchJSON(`/api/scenarios/${encodeURIComponent(key)}`);
    if (tick !== epoch) return;
    original = request;
    $('query').value = request.query;
    cfg.defaults.forEach((value,index) => { $(`threshold-${index}`).value = request.thresholds?.[index] ?? value; });
    await launch();
  } catch (error) {
    if (tick === epoch) showError(error);
  } finally {
    if (tick === epoch) $('run').disabled = false;
  }
}

async function launch() {
  const tick = ++epoch;
  const key = $('scenario').value;
  const request = {...original, query:$('query').value,
    thresholds: cfg.defaults.map((_,index) => $(`threshold-${index}`).valueAsNumber)};
  $('run').disabled = true;
  $('download').disabled = true;
  status('正在回放');
  try {
    const data = await fetchJSON(`/api/replay/${encodeURIComponent(key)}`,request);
    if (tick !== epoch) return;
    submitted = {key, request};
    render(data);
    $('download').disabled = false;
  } catch (error) {
    if (tick === epoch) showError(error);
  } finally {
    if (tick === epoch) $('run').disabled = false;
  }
}

async function download() {
  const {key, request} = submitted;
  const response = await fetch(`/api/evidence/${encodeURIComponent(key)}`,{
    method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(request)
  });
  if (!response.ok) throw new Error('导出失败');
  const address = URL.createObjectURL(await response.blob());
  const link = node('a');
  link.href = address;
  link.download = `交接-${key}.csv`;
  document.body.append(link);
  link.click();
  link.remove();
  window.setTimeout(() => URL.revokeObjectURL(address), 1000);
}

async function initialize() {
  $('replay').addEventListener('submit', (event) => { event.preventDefault(); void launch(); });
  $('download').addEventListener('click', () => download().catch(showError));
  $('scenario').addEventListener('change', () => void selectCase());
  const {items} = await fetchJSON('/api/scenarios');
  $('scenario').replaceChildren(...items.map(({id,label}) => new Option(label,id)));
  await selectCase();
}

function table(labels, rows, id) {
  const grid = node('table');
  if (id) grid.id = id;
  const head = grid.createTHead().insertRow();
  for (const label of labels) { const cell = node('th',label); cell.scope='col'; head.append(cell); }
  const body = grid.createTBody();
  for (const row of rows) {
    const line = body.insertRow();
    for (const value of row) line.insertCell().textContent = value;
  }
  return grid;
}

function svgElement(name, props, label) {
  const shape = document.createElementNS('http://www.w3.org/2000/svg', name);
  for (const [key,value] of Object.entries(props)) shape.setAttribute(key, value);
  if (label !== undefined) shape.textContent=label;
  return shape;
}

function diagram(height, title) {
  return svgElement('svg',{viewBox:`0 0 500 ${height}`,role:'img','aria-label':title});
}

function notes(root, data) {
  if (!data.recommendations.length) root.append(node('p','本次没有通过全部业务限制的候选。'));
}

initialize().catch(showError);

function visualize(root, data) {
  const eligible = data.recommendations;
  const track = diagram(38+34*eligible.length,'入选铺位机电容量');
  const largest = Math.max(1,...eligible.map(row=>row.measures[0]));
  for (const [index,row] of eligible.entries()) {
    const y=24+index*34;
    track.append(svgElement('text',{x:4,y:y+13},row.id));
    track.append(svgElement('rect',{x:70,y,width:row.measures[0]/largest*340,height:15}));
    track.append(svgElement('text',{x:420,y:y+13},`${row.measures[0]} kW`));
  }
  root.append(track);
  notes(root,data);
}
