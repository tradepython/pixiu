(() => {
  'use strict';
  const report = JSON.parse(document.getElementById('pixiu-backtest-data').textContent);
  const {presets, initial, themes, locales} = JSON.parse(document.getElementById('pixiu-report-layouts').textContent);
  const {chart, run, executions} = report;
  const packed = report.chart_columns;
  if (packed && packed.version !== 'pixiu-report-columns-v1') throw Error('Unsupported report encoding');
  const fromRows = (rows, keys) => Object.fromEntries(keys.map(key => [key, rows.map(row => row[key])]));
  function tableColumns(source) {
    const times = source.time;
    if (times.every(Number.isFinite)) return {...source, length: times.length};
    const valid = [];
    for (let i = 0; i < times.length; i++) if (Number.isFinite(times[i])) valid.push(i);
    return {...Object.fromEntries(Object.entries(source).map(([k, values]) => [k, valid.map(i => values[i])])),
      length: valid.length};
  }
  const frames = tableColumns(packed?.frames || fromRows(chart.frames, ['time', 'open', 'high', 'low', 'close']));
  const account = tableColumns(packed?.account || fromRows(chart.account, ['time', 'equity', 'balance', 'drawdown', 'drawdown_rate']));
  const seriesView = chart.series.map(series => {
    const data = packed?.series[series.id];
    const columns = data ? {time: packed.times[data.time], available_time: packed.times[data.available_time], value: data.value}
      : fromRows(series.data, ['time', 'available_time', 'value']);
    return {...series, columns: tableColumns(columns)};
  });
  const fills = executions.filter(event => event.type === 'fill' && Number.isFinite(event.time));
  let layout = initial, layoutChoice = null, language = initial.language;
  let left = Math.max(0, frames.length - 180), span = Math.min(180, frames.length);
  let selected = null, page = 0, cursor = null, scheduled = false, drag = null;
  let sceneRevision = 0;
  const pageSize = 50;
  const indicators = new Map(), hiddenSeries = new Set();
  const own = (object, key) => Object.prototype.hasOwnProperty.call(object, key);
  function t(key, values = {}, fallback = key) {
    const active = locales[language].messages, english = locales.en.messages;
    const message = own(active, key) ? active[key] : own(english, key) ? english[key] : fallback;
    return message.replace(/\{(\w+)\}/g, (match, name) => own(values, name) ? String(values[name]) : match);
  }
  const code = (prefix, value) => value == null ? t('unavailable') : t(`${prefix}.${value}`, {}, String(value));

  const el = (tag, value, klass) => {
    const node = document.createElement(tag);
    if (value != null) node.textContent = value;
    if (klass) node.className = klass;
    return node;
  };
  const button = (text, handler) => {
    const node = el('button', text);
    node.type = 'button';
    if (handler) node.addEventListener('click', handler);
    return node;
  };
  const translated = [];
  function bindText(node, key, attr) {
    const update = () => {
      if (attr) node.setAttribute(attr, t(key));
      else node.textContent = t(key);
    };
    translated.push(update);
    update();
    return node;
  }
  const ui = (tag, key) => bindText(el(tag), key);
  const control = (key, handler) => bindText(button(null, handler), key);
  const slot = name => document.querySelector(`[data-pixiu-slot="${name}"]`);
  const fmt = value => value == null ? t('unavailable') : String(value);
  const utc = value => Number.isFinite(value) && Math.abs(value) <= 8.64e12
    ? new Date(value * 1000).toISOString().replace('T', ' ').slice(0, 19) : t('unavailable');
  const bound = (times, time, upper = false) => {
    let lo = 0, hi = times.length;
    while (lo < hi) {
      const mid = (lo + hi) >>> 1;
      if (times[mid] < time || (upper && times[mid] === time)) lo = mid + 1;
      else hi = mid;
    }
    return lo;
  };
  const fmtMetric = item => {
    if (typeof item.value !== 'number') return fmt(item.value);
    const precision = Number.isInteger(item.precision) ? Math.min(12, Math.max(0, item.precision)) : 2;
    return item.type === '%' ? `${(item.value * 100).toFixed(precision)}%` : String(Number(item.value.toFixed(precision)));
  };
  function table(headers, rows) {
    const wrapper = el('div', null, 'px-scroll');
    const result = el('table');
    const head = result.createTHead().insertRow();
    for (const name of headers) {
      const col = el('th', name);
      col.scope = 'col';
      head.append(col);
    }
    const body = result.createTBody();
    for (const row of rows) {
      const tr = body.insertRow();
      for (const value of row) {
        const td = tr.insertCell();
        if (value instanceof Node) td.append(value);
        else td.textContent = fmt(value);
      }
    }
    wrapper.append(result);
    return wrapper;
  }

  const summary = slot('summary'), chartSlot = slot('chart'), orders = slot('orders');
  const selector = el('select');
  selector.id = 'px-display-layout';
  bindText(selector, 'displayLayout', 'aria-label');
  for (const id of ['review', 'compact']) {
    const option = new Option('', id);
    bindText(option, id);
    selector.append(option);
  }
  selector.addEventListener('change', () => {
    applyLayout(presets[selector.value], selector.value);
    // A layout change retains its current palette, but no longer represents the imported layout.
    if (themeChoice !== paletteId) setTheme(paletteId);
    savePreferences();
  });
  const themeSelector = el('select');
  themeSelector.id = 'px-display-theme';
  const layoutLabel = ui('label', 'layout'), themeLabel = ui('label', 'theme');
  layoutLabel.htmlFor = selector.id; themeLabel.htmlFor = themeSelector.id;
  const themeControl = el('div', null, 'px-theme-control');
  const themeSwatch = el('span', null, 'px-theme-swatch');
  themeSwatch.setAttribute('aria-hidden', 'true');
  themeControl.append(themeLabel, themeSwatch, themeSelector);
  const languageControl = el('div', null, 'px-theme-control'), languageLabel = ui('label', 'language');
  const languageSelector = el('select');
  languageSelector.id = 'px-display-language'; languageLabel.htmlFor = languageSelector.id;
  for (const [id, locale] of Object.entries(locales)) languageSelector.append(new Option(locale.name, id));
  languageControl.append(languageLabel, languageSelector);
  languageSelector.addEventListener('change', () => {
    setLanguage(languageSelector.value);
    savePreferences();
  });
  const picker = el('input');
  picker.type = 'file'; picker.accept = '.json,application/json';
  bindText(picker, 'import', 'aria-label');
  picker.hidden = true;
  const layoutMessage = el('span', '', 'px-muted');
  layoutMessage.setAttribute('role', 'status');
  function validLayout(raw) {
    if (!raw || raw.schema !== 'pixiu-report-layout-v1' || !['review', 'compact'].includes(raw.template) ||
        Object.keys(raw).some(key => !['schema', 'template', 'theme', 'language', 'panes', 'indicators', 'summary_cards'].includes(key))) {
      throw Error(t('invalidLayout'));
    }
    const result = {...presets[raw.template], ...raw};
    const id = value => typeof value === 'string' && /^[a-z][a-z0-9-]{0,63}$/.test(value);
    const exact = (obj, keys) => obj && typeof obj === 'object' &&
      Object.keys(obj).length === keys.length && keys.every(key => own(obj, key));
    if (typeof result.theme !== 'string' || !own(themes, result.theme) || typeof result.language !== 'string' ||
        !/^[a-z]{2,3}(?:-[A-Za-z0-9]{2,8}){0,3}$/.test(result.language) ||
        ![result.panes, result.indicators, result.summary_cards].every(items => Array.isArray(items) && items.length <= 32)) {
      throw Error(t('invalidDimensions'));
    }
    const panes = new Set(), definitions = new Set();
    for (const p of result.panes) {
      if (!exact(p, ['id', 'role', 'visible', 'height_ratio']) || !id(p.id) || panes.has(p.id) ||
          !['price', 'account', 'indicator'].includes(p.role) || typeof p.visible !== 'boolean' ||
          !Number.isFinite(p.height_ratio) || p.height_ratio <= 0 || p.height_ratio > 1) throw Error(t('invalidPane'));
      panes.add(p.id);
    }
    if (!result.panes.some(p => p.role === 'price' && p.visible)) throw Error(t('priceRequired'));
    for (const def of result.indicators) {
      if (!exact(def, ['id', 'formula', 'formula_version', 'pane_id', 'dataset', 'params']) ||
          !id(def.id) || definitions.has(def.id) || !['sma', 'ema', 'rsi'].includes(def.formula) ||
          def.formula_version !== '1' || !panes.has(def.pane_id) || !id(def.dataset) ||
          !exact(def.params, ['period']) || !Number.isInteger(def.params.period) ||
          def.params.period < 2 || def.params.period > 10000) throw Error(t('invalidIndicator'));
      definitions.add(def.id);
    }
    if (!result.summary_cards.every(key => typeof key === 'string' && /^[a-z][a-z0-9_]{0,63}$/.test(key))) {
      throw Error(t('invalidMetric'));
    }
    return result;
  }
  const imported = new Map();
  const importAction = 'import';
  const storageKey = 'pixiu.report.custom-display.v1', importLimit = 12, fileLimit = 65536;
  let paletteId = initial.theme, themeChoice = paletteId;
  let palette = themes[paletteId].colors;
  const colorNames = new Set(Object.keys(themes.light.colors));
  function validateImport(raw, fallbackName) {
    if (raw?.schema === 'pixiu-report-theme-v1') {
      const {name, base, colors} = raw;
      if (Object.keys(raw).some(key => !['schema', 'name', 'base', 'colors'].includes(key)) ||
          typeof name !== 'string' || !name.trim() || name.length > 64 || typeof base !== 'string' ||
          !own(themes, base) || !colors || typeof colors !== 'object' || Array.isArray(colors) ||
          Object.entries(colors).some(([key, value]) => !colorNames.has(key) ||
            typeof value !== 'string' || !/^#[0-9a-fA-F]{6}$/.test(value))) throw Error(t('invalidTheme'));
      return {kind: 'theme', name: name.trim(), value: raw};
    }
    const name = typeof fallbackName === 'string' ? fallbackName.trim().slice(0, 64) : '';
    return {kind: 'layout', name: name || t('customLayout'), value: validLayout(raw)};
  }
  function remember(entry) {
    const id = `${entry.kind}:${entry.name}`;
    imported.delete(id);
    imported.set(id, entry);
    if (imported.size > importLimit) imported.delete(imported.keys().next().value);
    return id;
  }
  function loadImports() {
    try {
      const text = localStorage.getItem(storageKey);
      if (!text || text.length > importLimit * fileLimit) return;
      const entries = JSON.parse(text);
      if (!Array.isArray(entries)) return;
      for (const entry of entries.slice(-importLimit)) {
        try { remember(validateImport(entry.value, entry.name)); }
        catch (_) { /* Skip older or invalid saved imports. */ }
      }
    } catch (_) { /* Offline documents may not have storage access. */ }
  }
  function saveImports() {
    try {
      localStorage.setItem(storageKey, JSON.stringify([...imported.values()]));
      return true;
    } catch (_) {
      return false;
    }
  }
  function renderThemeOptions() {
    const builtIns = el('optgroup'); builtIns.label = t('builtInThemes');
    for (const [id, theme] of Object.entries(themes)) builtIns.append(new Option(theme.name, id));
    themeSelector.replaceChildren(builtIns);
    for (const [kind, label] of [['theme', 'customThemes'], ['layout', 'importedLayouts']]) {
      const group = el('optgroup'); group.label = t(label);
      for (const [id, entry] of imported) if (entry.kind === kind) group.append(new Option(entry.name, id));
      if (group.childElementCount) themeSelector.append(group);
    }
    themeSelector.append(new Option(`${t('import')}\u2026`, importAction));
    themeSelector.value = themeChoice;
  }
  function setTheme(id, selection = id) {
    const custom = imported.get(id)?.value;
    const theme = custom ? themes[custom.base] : themes[id];
    palette = custom ? {...theme.colors, ...custom.colors} : theme.colors;
    paletteId = id; themeChoice = selection;
    themeSelector.value = selection;
    document.body.dataset.pixiuTheme = custom ? custom.base : id;
    document.documentElement.style.setProperty('color-scheme', theme.scheme);
    for (const [key, value] of Object.entries(palette)) document.body.style.setProperty(`--${key}`, value);
    sceneRevision++;
    schedule();
  }
  function applyImport(id) {
    const entry = imported.get(id);
    if (entry.kind === 'layout') {
      applyLayout(entry.value, id);
      setTheme(entry.value.theme, id);
    } else setTheme(id);
  }
  let importRevision = 0;
  themeSelector.addEventListener('change', () => {
    const choice = themeSelector.value;
    ++importRevision;
    layoutMessage.textContent = '';
    if (choice === importAction) {
      themeSelector.value = themeChoice;
      picker.click();
    } else if (imported.has(choice)) {
      applyImport(choice);
      savePreferences();
    } else if (own(themes, choice)) {
      setTheme(choice);
      savePreferences();
    }
  });
  picker.addEventListener('change', async () => {
    const file = picker.files[0];
    if (!file) return;
    picker.value = '';
    const revision = ++importRevision;
    try {
      if (file.size > fileLimit) throw Error(t('fileTooLarge'));
      const text = await file.text();
      let raw;
      try { raw = JSON.parse(text); } catch (_) { throw Error(t('invalidJson')); }
      const entry = validateImport(raw, file.name.replace(/\.json$/i, ''));
      if (revision === importRevision) {
        const id = remember(entry);
        renderThemeOptions();
        applyImport(id);
        const label = t(entry.kind === 'theme' ? 'themeImported' : 'layoutImported');
        layoutMessage.textContent = saveImports() ? label : t('importOnlyHere', {message: label});
        savePreferences();
      }
    } catch (error) {
      if (revision === importRevision) layoutMessage.textContent = t('displayNotChanged', {error: error.message});
    }
  });

  function renderSummary() {
    const expanded = summary.querySelector('details')?.open;
    summary.replaceChildren(el('h2', run.name));
    summary.append(el('p', `${run.symbol} / ${run.feed_timeframe} / ${run.currency} / ${code('status', run.execution_status)}`));
    const window = run.actual_window;
    if (window) summary.append(el('p', t('window', {start: utc(window.first_time), end: utc(window.last_time)}), 'px-numeric'));
    summary.append(el('p', t('source', {source: code('source', report.market.datasets[0]?.source)}), 'px-muted'));
    summary.append(el('p', t('costs', {spread: fmt(run.cost_model.spread_points), commission: fmt(run.cost_model.configured_commission),
      coverage: code('status', report.coverage.costs)}), 'px-muted'));
    if (run.execution_status !== 'complete') summary.append(el('p', t('partial', {error: run.errid}), 'px-error'));
    if (report.settlement.status === 'failed') summary.append(el('p', t('positionsRemain', {count: report.settlement.remaining_positions.length}), 'px-error'));
    const cards = el('div', null, 'px-metrics');
    for (const key of layout.summary_cards) {
      if (!Object.prototype.hasOwnProperty.call(report.native_report, key)) continue;
      const item = report.native_report[key], card = el('div', null, 'px-metric');
      card.append(el('span', t(`metric.${key}`, {}, item.desc)), el('strong', fmtMetric(item), item.value < 0 ? 'px-numeric px-negative' : 'px-numeric'));
      cards.append(card);
    }
    summary.append(cards);
    const full = el('details');
    full.open = Boolean(expanded);
    full.append(el('summary', t('allMetrics')));
    const rows = Object.entries(report.native_report).map(([key, item]) => [t(`metric.${key}`, {}, item.desc), fmtMetric(item)]);
    const derived = report.derived_report;
    rows.push([t('liquidationFills'), derived.terminal_fill_count.value],
              [t('liquidationNet'), derived.terminal_net.value],
              [t('netWithoutLiquidation'), derived.net_excluding_terminal.value]);
    if (derived.net_excluding_terminal.status !== 'available') {
      full.append(el('p', t('incompleteCosts'), 'px-muted'));
    }
    full.append(table([t('metric'), t('value')], rows));
    summary.append(full);
  }

  const markerTimes = fills.slice().sort((a, b) => a.time - b.time || a.event_seq - b.event_seq);
  const markerAxis = markerTimes.map(fill => fill.time);
  const nativePanes = new Map(chart.panes.map(pane => [pane.id, pane]));
  const orderGroups = new Map(), rootByUID = new Map();
  for (const event of executions) {
    const root = event.type === 'continuation' && rootByUID.has(event.from_uid)
      ? rootByUID.get(event.from_uid) : event.order_uid;
    rootByUID.set(event.order_uid, root);
    if (!orderGroups.has(root)) orderGroups.set(root, {uid: root, side: event.side, symbol: event.symbol, events: []});
    orderGroups.get(root).events.push(event);
  }
  const groups = Array.from(orderGroups.values());
  for (const group of groups) {
    group.entry = group.events.find(e => e.effect === 'open' || e.type === 'seed_position');
    group.exits = group.events.filter(e => e.effect === 'close');
    group.net = Object.prototype.hasOwnProperty.call(report.realized_net_by_group, group.uid)
      ? report.realized_net_by_group[group.uid] : null;
  }
  const selectedGroup = () => orderGroups.get(selected);
  const detail = el('div', null, 'px-order-detail');
  detail.setAttribute('aria-live', 'polite');
  const list = el('div');
  orders.append(ui('h2', 'orders'), list, detail);

  function showDetail() {
    const group = selectedGroup();
    detail.replaceChildren();
    if (!group) return;
    const exits = group.exits;
    const nav = el('div', null, 'px-controls');
    const entryButton = button(t('locateEntry'), () => focusWindow(group.entry.time));
    entryButton.disabled = !group.entry;
    const rangeButton = button(t('holdingInterval'), () => focusWindow(group.entry.time, exits[exits.length - 1].time));
    rangeButton.disabled = !group.entry || !exits.length;
    nav.append(entryButton, rangeButton);
    const rows = group.events.map(event => [event.event_seq, utc(event.time), code('event', event.effect || event.type),
      event.order_uid, event.volume, event.price, event.pnl?.trade_profit, event.pnl?.commission_cost,
      event.pnl?.swap_cash_effect, event.pnl?.net, event.reason ? code('reason', event.reason) :
        (event.type === 'modify' ? `SL ${event.before.stop_loss} -> ${event.after.stop_loss}; TP ${event.before.take_profit} -> ${event.after.take_profit}` : null),
      event.type === 'fill' ? button(t('locate'), () => focusWindow(event.time)) : '']);
    detail.append(el('h2', t('orderNumber', {uid: group.uid})), nav, table(
      [t('seq'), 'UTC', t('event'), 'UID', ...['lots', 'price', 'pricePnl', 'commission', 'swap', 'net', 'notes', 'chart'].map(key => t(key))], rows));
  }
  function renderOrders() {
    list.replaceChildren();
    if (!groups.length) { list.append(el('p', t('noOrders'), 'px-muted')); return; }
    const nav = el('div', null, 'px-controls');
    const prev = button(t('previous'), () => { page--; renderOrders(); });
    const next = button(t('next'), () => { page++; renderOrders(); });
    prev.disabled = page === 0; next.disabled = (page + 1) * pageSize >= groups.length;
    nav.append(prev, el('span', t('page', {start: page * pageSize + 1, end: Math.min((page + 1) * pageSize, groups.length), total: groups.length})), next);
    const rows = groups.slice(page * pageSize, (page + 1) * pageSize).map(group => {
      const pick = button(`#${group.uid}`, () => {
        selected = group.uid;
        sceneRevision++;
        if (group.entry) focusWindow(group.entry.time);
        else if (group.exits.length) focusWindow(group.exits[0].time);
        renderOrders(); showDetail(); schedule();
      });
      if (selected === group.uid) pick.classList.add('px-selected');
      return [pick, group.symbol, code('side', group.side), utc(group.entry?.time), group.exits.length, group.net];
    });
    list.append(nav, table([...['order', 'symbol', 'side', 'entryUtc', 'exitFills'].map(key => t(key)), t('realizedNet', {currency: run.currency})], rows));
  }

  function numericSeries(def) {
    const key = `${def.formula}:${def.formula_version}:${def.params.period}`;
    if (indicators.has(key)) return indicators.get(key);
    const period = def.params.period;
    const values = new Float64Array(frames.length).fill(NaN);
    let count = 0, sum = 0, previous = NaN, average = 0, gain = 0, loss = 0;
    for (let i = 0; i < frames.length; i++) {
      const price = frames.close[i];
      if (!Number.isFinite(price)) { count = 0; sum = average = gain = loss = 0; previous = NaN; continue; }
      if (def.formula === 'rsi') {
        if (Number.isFinite(previous)) {
          const delta = price - previous, up = Math.max(0, delta), down = Math.max(0, -delta);
          if (count < period) {
            gain += up / period; loss += down / period; count++;
          } else {
            gain += (up - gain) / period; loss += (down - loss) / period;
          }
          if (count === period) values[i] = gain + loss === 0 ? 0 : 100 * gain / (gain + loss);
        }
        previous = price;
      } else if (def.formula === 'ema') {
        if (count < period) {
          sum += price;
          if (++count === period) values[i] = average = sum / period;
        } else values[i] = average += (price - average) * 2 / (period + 1);
      } else {
        sum += price;
        if (++count > period) sum -= frames.close[i - period];
        if (count >= period) values[i] = sum / period;
      }
    }
    if (indicators.size >= 12) indicators.delete(indicators.keys().next().value);
    indicators.set(key, values);
    return values;
  }

  const nav = el('div', null, 'px-controls');
  const tooltip = el('p', '', 'px-tooltip');
  tooltip.setAttribute('role', 'status');
  const hoverTip = el('div', null, 'px-hover-card');
  hoverTip.setAttribute('role', 'tooltip');
  hoverTip.hidden = true;
  let hover = null;
  const slider = el('input');
  slider.type = 'range'; slider.min = '0'; slider.step = '1';
  bindText(slider, 'firstCandle', 'aria-label');
  slider.addEventListener('input', () => setWindow(Number(slider.value), span));
  const paneMenu = el('details', null, 'px-pane-menu');
  const paneMenuToggle = ui('summary', 'panels'), paneChoices = el('div', null, 'px-pane-choices');
  const paneStatus = el('div', '', 'px-sr-only');
  paneStatus.setAttribute('role', 'status');
  paneMenu.append(paneMenuToggle, paneChoices);
  const saveDefaultButton = control('saveDisplayDefault', saveDefaultPreferences);
  saveDefaultButton.id = 'px-save-display-default';
  nav.append(layoutLabel, selector, themeControl, languageControl, saveDefaultButton, picker,
             control('zoomIn', () => zoom(0.72, 0.5)), control('zoomOut', () => zoom(1.4, 0.5)),
             control('resetView', () => setWindow(Math.max(0, frames.length - 180), 180)), paneMenu, layoutMessage);
  const container = el('div'), legend = el('div', null, 'px-controls');
  chartSlot.append(ui('h2', 'market'), nav, legend, slider, container, tooltip, paneStatus);
  let panels = [], paneDrag = null;
  const resize = typeof ResizeObserver === 'function' ? new ResizeObserver(() => schedule()) : null;
  if (resize) resize.observe(chartSlot);
  else window.addEventListener('resize', () => schedule());

  const preferenceKey = `pixiu.report.view.v1:${run.run_id}:${run.case_id}`;
  const defaultPreferenceKey = 'pixiu.report.default-view.v1';
  function readPreferences(key) {
    try {
      const text = localStorage.getItem(key);
      if (text && text.length <= fileLimit) {
        const saved = JSON.parse(text);
        if (saved && typeof saved === 'object' && !Array.isArray(saved)) return saved;
      }
    } catch (_) { /* Offline documents may not have storage access. */ }
    return null;
  }
  function displaySettings() {
    return {language, theme: paletteId, customTheme: imported.get(paletteId)?.value,
      panes: panels.filter(panel => !panel.fixed).slice(0, 256).map(panel => [panel.key, !panel.root.hidden])};
  }
  function savePreferences(notify = true) {
    const view = {...displaySettings(), theme: themeChoice, layout: layoutChoice, lines: [...hiddenSeries].slice(0, 256)};
    try { localStorage.setItem(preferenceKey, JSON.stringify(view)); }
    catch (_) { if (notify && !layoutMessage.textContent) layoutMessage.textContent = t('preferencesUnavailable'); }
  }
  function saveDefaultPreferences() {
    try {
      localStorage.setItem(defaultPreferenceKey, JSON.stringify(displaySettings()));
      savePreferences(false);
      layoutMessage.textContent = t('defaultDisplaySaved');
    } catch (_) {
      layoutMessage.textContent = t('defaultDisplayUnavailable');
    }
  }
  function restoreCustomTheme(saved) {
    if (typeof saved.theme !== 'string' || !saved.theme.startsWith('theme:') || imported.has(saved.theme)) return;
    try {
      const entry = validateImport(saved.customTheme);
      if (entry.kind === 'theme' && saved.theme === `theme:${entry.name}`) remember(entry);
    } catch (_) { /* Use the built-in palette if the saved theme is unavailable. */ }
  }
  function restorePanes(saved) {
    if (!Array.isArray(saved)) return;
    const remaining = new Map(panels.filter(panel => !panel.fixed).map(panel => [panel.key, panel]));
    const order = panels.filter(panel => panel.fixed);
    for (const entry of saved.slice(0, 256)) {
      if (!Array.isArray(entry) || typeof entry[0] !== 'string' || typeof entry[1] !== 'boolean') continue;
      const panel = remaining.get(entry[0]);
      if (!panel) continue;
      panel.root.hidden = !entry[1];
      panel.checkbox.checked = entry[1];
      remaining.delete(panel.key);
      order.push(panel);
    }
    order.push(...remaining.values());
    panels = order;
    for (const panel of panels) container.append(panel.root);
  }
  function setLanguage(next, redraw = true) {
    if (!own(locales, next)) return;
    language = next;
    languageSelector.value = next;
    document.documentElement.lang = next;
    document.title = t('title', {name: run.name});
    for (const update of translated) update();
    for (const [id, heading] of [['review', 'reviewHeading'], ['compact', 'compactHeading']]) {
      const header = document.querySelector(`body[data-pixiu-template="${id}"] .${id}-heading`);
      if (header) {
        header.querySelector('h1').textContent = t(heading);
        header.querySelector('p').textContent = t('offline');
      }
    }
    renderThemeOptions();
    if (redraw) {
      layoutMessage.textContent = '';
      paneStatus.textContent = '';
      for (const item of legend.querySelectorAll('.px-indicator-unavailable')) item.textContent = t('indicatorUnavailable');
      const empty = container.querySelector('.px-no-bars');
      if (empty) empty.textContent = t('noBars');
      for (const panel of panels) translatePanel(panel);
      renderSummary(); renderOrders(); showDetail(); renderTimeline(); renderSettings(); schedule();
    }
  }
  function applyLayout(next, choice = null) {
    importRevision++;
    layout = next; layoutChoice = choice;
    selector.value = next.template;
    document.body.dataset.pixiuLayout = next.template;
    layoutMessage.textContent = '';
    renderSummary(); renderPanels(); schedule();
  }
  function renderPanels() {
    endPaneDrag();
    clearHover();
    container.replaceChildren(); legend.replaceChildren(); paneChoices.replaceChildren(); panels = [];
    paneMenu.hidden = true;
    paneStatus.textContent = '';
    if (!frames.length) {
      container.append(el('p', t('noBars'), 'px-muted px-no-bars'));
      slider.disabled = true;
      return;
    }
    const panes = layout.panes.slice();
    const declared = new Set(layout.panes.map(pane => pane.id));
    for (const series of seriesView) {
      if (!declared.has(series.pane)) {
        declared.add(series.pane);
        panes.push({id: series.pane, role: nativePanes.get(series.pane)?.type === 'price' ? 'price' : 'indicator', visible: true,
                    height_ratio: .18, title: nativePanes.get(series.pane)?.title || series.pane});
      }
      const input = el('input'); input.type = 'checkbox'; input.checked = !hiddenSeries.has(series.id);
      input.addEventListener('change', () => {
        if (input.checked) hiddenSeries.delete(series.id); else hiddenSeries.add(series.id);
        sceneRevision++;
        savePreferences();
        schedule();
      });
      const label = el('label'); label.append(input, document.createTextNode(` ${series.name}`));
      legend.append(label);
    }
    const primary = panes.find(pane => pane.role === 'price' && pane.visible);
    for (const pane of [primary, ...panes.filter(item => item !== primary)]) {
      const definitions = layout.indicators.filter(ind => ind.pane_id === pane.id);
      const supported = definitions.filter(ind => ['active', 'primary'].includes(ind.dataset));
      if (definitions.length !== supported.length) legend.append(el('span', t('indicatorUnavailable'), 'px-muted px-indicator-unavailable'));
      const name = pane.title || (pane.role === 'price' ? run.symbol : pane.id === 'rsi' ? 'RSI' : pane.id);
      const height = Math.max(108, Math.round(pane.height_ratio * 540));
      addPanel(pane, name, height, supported, pane === primary);
      if (pane.role === 'account') addPanel({...pane, role: 'drawdown'}, '', 112, []);
    }
  }
  function addPanel(pane, name, height, definitions, fixed = false) {
    const root = el('section', null, 'px-chart-pane'), header = el('header', null, 'px-pane-header');
    const title = el('h3', name, 'px-pane-title');
    root.id = `px-chart-pane-${panels.length}`;
    title.id = `${root.id}-title`;
    root.setAttribute('aria-labelledby', title.id);
    root.hidden = !pane.visible;
    const stack = el('div', null, 'px-canvas-stack');
    const canvas = el('canvas'), overlay = el('canvas', null, 'px-overlay');
    overlay.setAttribute('aria-hidden', 'true');
    canvas.tabIndex = 0;
    canvas.height = height;
    stack.append(canvas, overlay);
    header.append(title);
    root.append(header, stack);
    container.append(root);
    const key = pane.role === 'drawdown' ? `drawdown:${pane.id}` : pane.id;
    const panel = {key, root, canvas, overlay, stack, pane, name, baseName: name, title, height, definitions, fixed,
      legacy: seriesView.filter(series => series.pane === pane.id)};
    panels.push(panel);
    bindCanvas(panel);
    if (fixed) { translatePanel(panel); return; }
    paneMenu.hidden = false;
    const checkbox = el('input');
    checkbox.type = 'checkbox'; checkbox.checked = pane.visible;
    checkbox.setAttribute('aria-controls', root.id);
    const choice = el('label');
    panel.choiceLabel = el('span');
    choice.append(checkbox, panel.choiceLabel);
    paneChoices.append(choice);
    panel.checkbox = checkbox;
    checkbox.addEventListener('change', () => setPaneVisible(panel, checkbox.checked));
    panel.hide = button(null, () => {
      setPaneVisible(panel, false);
      paneMenu.open = true;
      checkbox.focus({preventScroll: true});
    });
    const handle = button('\u2195');
    handle.className = 'px-pane-handle';
    panel.handle = handle;
    header.append(handle, panel.hide);
    translatePanel(panel);
    bindPaneHandle(panel);
  }
  function translatePanel(panel) {
    const key = panel.pane.role === 'account' ? 'equityBalance' : panel.pane.role === 'drawdown' ? 'equityDrawdown' : null;
    panel.name = key ? t(key) : panel.baseName;
    panel.title.textContent = panel.name;
    panel.canvas.setAttribute('aria-label', panel.name);
    if (panel.fixed) return;
    panel.choiceLabel.textContent = panel.name;
    panel.hide.textContent = t('hide');
    panel.hide.setAttribute('aria-label', t('hidePane', {name: panel.name}));
    panel.handle.setAttribute('aria-label', t('reorderPane', {name: panel.name}));
    panel.handle.title = t('reorderHint');
  }
  function setPaneVisible(panel, visible) {
    if (paneDrag?.panel === panel || paneDrag?.target === panel) endPaneDrag();
    panel.root.hidden = !visible;
    panel.checkbox.checked = visible;
    if (!visible && hover?.panel === panel) { clearHover(); cursor = null; }
    paneStatus.textContent = t(visible ? 'paneShown' : 'paneHidden', {name: panel.name});
    savePreferences();
    schedule();
  }
  function movePane(panel, target, after) {
    const from = panels.indexOf(panel), edge = panels.indexOf(target) + Number(after);
    const to = edge - Number(from < edge);
    if (from === to) return;
    const focused = document.activeElement === panel.handle;
    container.insertBefore(panel.root, after ? target.root.nextSibling : target.root);
    panels.splice(from, 1);
    panels.splice(to, 0, panel);
    if (focused) panel.handle.focus({preventScroll: true});
    paneStatus.textContent = t(after ? 'movedBelow' : 'movedAbove', {name: panel.name, target: target.name});
    savePreferences();
  }
  function endPaneDrag() {
    if (!paneDrag) return;
    paneDrag.target?.root.removeAttribute('data-drop-edge');
    paneDrag.panel.root.classList.remove('px-pane-dragging');
    paneDrag = null;
  }
  function bindPaneHandle(panel) {
    const handle = panel.handle;
    handle.addEventListener('keydown', event => {
      if (!['ArrowUp', 'ArrowDown'].includes(event.key)) return;
      event.preventDefault();
      const visible = panels.filter(item => !item.fixed && !item.root.hidden);
      const direction = event.key === 'ArrowUp' ? -1 : 1;
      const target = visible[visible.indexOf(panel) + direction];
      if (target) {
        movePane(panel, target, direction > 0);
        handle.scrollIntoView({block: 'nearest'});
      }
    });
    handle.addEventListener('pointerdown', event => {
      if (event.button !== 0 || paneDrag) return;
      handle.setPointerCapture(event.pointerId);
      paneDrag = {panel, id: event.pointerId, startY: event.clientY, active: false, target: null, after: false};
    });
    const currentDrag = event => paneDrag?.panel === panel && paneDrag.id === event.pointerId;
    handle.addEventListener('pointermove', event => {
      if (!currentDrag(event)) return;
      if (!paneDrag.active) {
        if (Math.abs(event.clientY - paneDrag.startY) < 5) return;
        paneDrag.active = true;
        panel.root.classList.add('px-pane-dragging');
      }
      const hit = document.elementFromPoint(event.clientX, event.clientY)?.closest('.px-chart-pane');
      const target = panels.find(item => item.root === hit && !item.fixed && item !== panel);
      const rect = target?.root.getBoundingClientRect();
      const after = rect ? event.clientY >= rect.top + rect.height / 2 : false;
      if (paneDrag.target === target && paneDrag.after === after) return;
      paneDrag.target?.root.removeAttribute('data-drop-edge');
      paneDrag.target = target;
      paneDrag.after = after;
      if (target) target.root.dataset.dropEdge = after ? 'bottom' : 'top';
    });
    handle.addEventListener('pointerup', event => {
      if (!currentDrag(event)) return;
      const {target, after} = paneDrag;
      endPaneDrag();
      if (target) movePane(panel, target, after);
    });
    for (const type of ['pointercancel', 'lostpointercapture']) {
      handle.addEventListener(type, event => { if (currentDrag(event)) endPaneDrag(); });
    }
  }
  function clamp(value, min, max) { return Math.max(min, Math.min(max, value)); }
  const plotFraction = (x, width) => clamp((x - 10) / Math.max(1, width - 82), 0, 1);
  function pointAt(x, width) {
    return left + clamp(Math.floor(plotFraction(x, width) * span), 0, span - 1);
  }
  function setWindow(start, width) {
    if (!frames.length) return;
    span = clamp(Math.round(width), Math.min(5, frames.length), frames.length);
    left = clamp(Math.round(start), 0, frames.length - span);
    if (hover) cursor = pointAt(hover.x, hover.panel.canvas.clientWidth);
    slider.max = String(frames.length - span); slider.value = String(left);
    slider.disabled = frames.length <= span;
    schedule();
  }
  function zoom(factor, anchor) {
    const width = clamp(Math.round(span * factor), Math.min(5, frames.length), frames.length);
    setWindow(left + (span - width) * anchor, width);
  }
  function focusWindow(first, last) {
    if (!frames.length) return;
    const a = Math.max(0, bound(frames.time, first, true) - 1);
    if (last == null) setWindow(a - span / 2, span);
    else {
      const b = Math.max(a, bound(frames.time, last, true) - 1);
      setWindow(a - 10, Math.max(60, b - a + 21));
    }
    cursor = a; schedule();
  }
  function schedule() {
    if (scheduled) return;
    scheduled = true;
    requestAnimationFrame(() => { scheduled = false; draw(); });
  }
  function clearHover() {
    if (!hover) return;
    hover = null;
    hoverTip.hidden = true;
    hoverTip.remove();
  }
  function bindCanvas(panel) {
    const {canvas} = panel;
    canvas.addEventListener('wheel', event => {
      if (!span) return;
      event.preventDefault();
      zoom(event.deltaY < 0 ? .84 : 1.19, plotFraction(event.clientX - canvas.getBoundingClientRect().left, canvas.clientWidth));
    }, {passive: false});
    canvas.addEventListener('pointerdown', event => {
      if (event.button !== 0) return;
      canvas.setPointerCapture(event.pointerId);
      drag = {canvas, id: event.pointerId, x: event.clientX, left};
    });
    canvas.addEventListener('pointermove', event => {
      if (drag?.canvas === canvas && drag.id === event.pointerId) {
        setWindow(drag.left - (event.clientX - drag.x) * span / Math.max(1, canvas.clientWidth - 82), span);
      }
      const rect = canvas.getBoundingClientRect();
      if (hover?.panel !== panel) {
        hover = {panel, key: null, values: null};
        panel.stack.append(hoverTip);
      }
      hover.x = event.clientX - rect.left;
      hover.y = event.clientY - rect.top;
      cursor = pointAt(hover.x, canvas.clientWidth);
      schedule();
    });
    const leave = () => {
      if (hover?.panel === panel && !drag) { clearHover(); cursor = null; schedule(); }
    };
    canvas.addEventListener('pointerleave', leave);
    canvas.addEventListener('lostpointercapture', () => {
      if (drag?.canvas !== canvas) return;
      drag = null;
      if (!canvas.matches(':hover')) leave();
    });
    canvas.addEventListener('keydown', event => {
      if (!['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'].includes(event.key)) return;
      event.preventDefault();
      if (event.key === 'ArrowLeft') setWindow(left - Math.max(1, span / 10), span);
      if (event.key === 'ArrowRight') setWindow(left + Math.max(1, span / 10), span);
      if (event.key === 'ArrowUp') zoom(.8, .5);
      if (event.key === 'ArrowDown') zoom(1.25, .5);
    });
  }

  function barValues(index) {
    return ['open', 'high', 'low', 'close'].map(key => `${t(key)} ${fmt(frames[key][index])}`);
  }
  function renderHover(focused) {
    if (!hover) return;
    hoverTip.hidden = !focused;
    if (!focused) return;
    const {panel, x} = hover, {pane, canvas} = panel;
    const w = canvas.clientWidth;
    const edge = x > w / 2;
    const offset = `${Math.max(8, (edge ? w - x : x) + 12)}px`;
    hoverTip.style.left = edge ? 'auto' : offset;
    hoverTip.style.right = edge ? offset : 'auto';
    const key = `${cursor}:${language}:${sceneRevision}`;
    if (hover.key === key) return;
    hover.key = key;
    const time = frames.time[cursor], items = [];
    const add = (name, value, format) => items.push(`${name} ${Number.isFinite(value) ? format(value) : t('unavailable')}`);
    if (pane.role === 'price') items.push(...barValues(cursor));
    if (pane.role === 'account' || pane.role === 'drawdown') {
      const i = bound(account.time, time, true) - 1;
      const money = value => `${value.toFixed(2)} ${run.currency}`;
      if (pane.role === 'account') {
        add(t('equity'), account.equity[i], money);
        add(t('balance'), account.balance[i], money);
      } else {
        add(t('drawdown'), account.drawdown[i], money);
        add(t('drawdownRate'), account.drawdown_rate[i], value => `${(value * 100).toFixed(2)}%`);
      }
    }
    if (!hover.values) hover.values = panel.definitions.map(numericSeries);
    for (const [i, def] of panel.definitions.entries()) {
      add(`${def.formula.toUpperCase()} (${def.params.period})`, hover.values[i][cursor],
        value => def.formula === 'rsi' ? value.toFixed(2) : String(Number(value.toPrecision(8))));
    }
    for (const series of panel.legacy) {
      if (hiddenSeries.has(series.id)) continue;
      const {time: axis, available_time: available, value} = series.columns;
      const i = bound(axis, time, true) - 1;
      add(series.name, available[i] > time ? null : value[i], point => String(Number(point.toPrecision(8))));
    }
    hoverTip.textContent = `${utc(time)} UTC\n${items.length ? items.join('  |  ') : t('unavailable')}`;
  }

  function lineBuckets(start, end, maxCount, index, value) {
    const result = [];
    const step = Math.max(1, Math.ceil((end - start) / maxCount));
    for (let i = start; i < end; i += step) {
      let low = Infinity, high = -Infinity, iLow = -1, iHigh = -1;
      for (let j = i; j < Math.min(end, i + step); j++) {
        const v = value(j);
        if (!Number.isFinite(v)) continue;
        if (v < low) { low = v; iLow = j; }
        if (v >= high) { high = v; iHigh = j; }
      }
      if (iLow < 0) result.push(null);
      else if (iLow === iHigh) result.push([index(iLow), low]);
      else if (iLow < iHigh) result.push([index(iLow), low], [index(iHigh), high]);
      else result.push([index(iHigh), high], [index(iLow), low]);
    }
    return result;
  }
  function candles(end, maxCount) {
    const out = [], step = Math.max(1, Math.ceil(span / maxCount));
    for (let i = left; i < end; i += step) {
      let first = null, last = null, high = -Infinity, low = Infinity;
      for (let j = i; j < Math.min(i + step, end); j++) {
        const open = frames.open[j], close = frames.close[j], hi = frames.high[j], lo = frames.low[j];
        if (!Number.isFinite(open) || !Number.isFinite(hi) || !Number.isFinite(lo) || !Number.isFinite(close)) continue;
        if (first === null) first = open;
        last = close; high = Math.max(high, hi); low = Math.min(low, lo);
      }
      if (first !== null) out.push({index: i + (Math.min(i + step, end) - i - 1) / 2, open: first, close: last, high, low});
    }
    return out;
  }
  function draw() {
    if (!span || !frames.length) return;
    const end = left + span;
    const startTime = frames.time[left], endTime = frames.time[end - 1];
    const index = time => clamp(bound(frames.time, time, true) - 1, left, end - 1);
    const {line, ink} = palette;
    const seriesColor = index => palette[`series-${index % 4 + 1}`];
    const activeFill = (event) => selected !== null && rootByUID.get(event.order_uid) === selected;
    for (const panel of panels) {
      if (panel.root.hidden) continue;
      const {canvas, overlay, pane, height, definitions, legacy} = panel;
      const w = canvas.clientWidth;
      if (w < 88) continue;
      const dpr = Math.min(2, window.devicePixelRatio || 1), deviceWidth = Math.round(w * dpr);
      const deviceHeight = Math.round(height * dpr);
      if (canvas.width !== deviceWidth || canvas.height !== deviceHeight) {
        canvas.width = deviceWidth; canvas.height = deviceHeight;
        canvas.style.height = `${height}px`;
      }
      const g = canvas.getContext('2d');
      if (!g) continue;
      const plotWidth = w - 82, bottom = height - 23;
      const maxCount = Math.max(16, Math.floor(plotWidth / 2));
      const x = i => 10 + (i - left + .5) * plotWidth / span;
      if (overlay.width !== deviceWidth || overlay.height !== deviceHeight) {
        overlay.width = deviceWidth; overlay.height = deviceHeight;
      }
      const crosshair = overlay.getContext('2d');
      if (crosshair) {
        crosshair.setTransform(dpr, 0, 0, dpr, 0, 0); crosshair.clearRect(0, 0, w, height);
        if (cursor !== null && cursor >= left && cursor < end) {
          crosshair.beginPath(); crosshair.setLineDash([4, 3]); crosshair.strokeStyle = ink;
          crosshair.moveTo(x(cursor), 10); crosshair.lineTo(x(cursor), bottom);
          if (hover?.panel === panel && hover.y >= 10 && hover.y <= bottom) {
            crosshair.moveTo(10, hover.y); crosshair.lineTo(w - 72, hover.y);
          }
          crosshair.stroke();
        }
      }
      const key = `${left}:${span}:${deviceWidth}:${deviceHeight}:${sceneRevision}`;
      if (panel.sceneKey === key) continue;
      panel.sceneKey = key;
      g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, w, height);
      const bars = pane.role === 'price' ? candles(end, maxCount) : [];
      const visibleFills = pane.role === 'price' ? markerTimes.slice(bound(markerAxis, startTime), bound(markerAxis, endTime, true)) : [];
      const lines = definitions.map((def, i) => {
        const values = numericSeries(def);
        return [seriesColor(i), lineBuckets(left, end, maxCount, j => j, j => values[j])];
      });
      for (const series of legacy.filter(item => !hiddenSeries.has(item.id))) {
        lines.push([seriesColor(lines.length), lineBuckets(
          bound(series.columns.time, startTime), bound(series.columns.time, endTime, true), maxCount,
          j => index(series.columns.time[j]), j => series.columns.value[j])]);
      }
      if (pane.role === 'account' || pane.role === 'drawdown') {
        const a = bound(account.time, startTime), b = bound(account.time, endTime, true);
        for (const key of pane.role === 'account' ? ['equity', 'balance'] : ['drawdown']) {
          lines.push([palette[key],
            lineBuckets(a, b, maxCount, j => index(account.time[j]), j => account[key][j])]);
        }
      }
      let low = Infinity, high = -Infinity;
      const extent = value => { if (Number.isFinite(value)) { low = Math.min(low, value); high = Math.max(high, value); } };
      for (const bar of bars) { extent(bar.low); extent(bar.high); }
      for (const [, entries] of lines) for (const pt of entries) if (pt) extent(pt[1]);
      for (const fill of visibleFills) if (activeFill(fill) && fill.price != null) extent(Number(fill.price));
      if (pane.role === 'drawdown') extent(0);
      if (!Number.isFinite(low)) { low = 0; high = 1; }
      const pad = (high - low || Math.max(Math.abs(high) * .0001, .00001)) * .09;
      high += pad; low -= pad;
      const y = v => 10 + (high - v) / (high - low) * (bottom - 10);
      g.font = '11px monospace'; g.fillStyle = ink; g.strokeStyle = line; g.lineWidth = 1;
      for (let i = 0; i < 5; i++) {
        const value = high - (high - low) * i / 4, yy = y(value);
        g.beginPath(); g.moveTo(10, yy); g.lineTo(w - 72, yy); g.stroke();
        g.fillText(value.toPrecision(6), w - 67, yy + 4);
      }
      g.fillText(utc(startTime).slice(5, 16), 10, height - 5);
      if (plotWidth > 175) g.fillText(utc(endTime).slice(5, 16), w - 155, height - 5);
      g.save(); g.beginPath(); g.rect(10, 10, plotWidth, bottom - 10); g.clip();
      const width = Math.max(1, Math.min(12, plotWidth / Math.max(bars.length, 1) * .62));
      for (const bar of bars) {
        const cx = x(bar.index), open = y(bar.open), close = y(bar.close);
        g.fillStyle = g.strokeStyle = bar.close >= bar.open ? palette.up : palette.down;
        g.beginPath(); g.moveTo(cx, y(bar.high)); g.lineTo(cx, y(bar.low)); g.stroke();
        g.fillRect(cx - width / 2, Math.min(open, close), width, Math.max(1, Math.abs(close - open)));
      }
      for (const [color, entries] of lines) {
        g.beginPath(); g.strokeStyle = color;
        let connected = false;
        for (const pt of entries) {
          if (!pt) { connected = false; continue; }
          if (connected) g.lineTo(x(pt[0]), y(pt[1])); else g.moveTo(x(pt[0]), y(pt[1]));
          connected = true;
        }
        g.stroke();
      }
      const seen = new Set();
      for (const event of visibleFills) {
        if (event.price == null) continue;
        const cx = x(index(event.time)), cy = y(Number(event.price));
        const pixel = `${Math.floor(cx / 4)}:${Math.floor(cy / 4)}:${event.effect}`;
        if (seen.has(pixel) && !activeFill(event)) continue;
        seen.add(pixel);
        g.fillStyle = event.effect === 'open' ? palette.entry : palette.exit;
        g.beginPath(); g.arc(cx, cy, activeFill(event) ? 5 : 3, 0, Math.PI * 2); g.fill();
      }
      g.restore();
    }
    const focused = cursor != null && cursor >= left && cursor < end;
    renderHover(focused);
    const caption = focused && !hover ? `${utc(frames.time[cursor])} UTC  |  ${barValues(cursor).join('  ')}`
      : t('visibleBars', {visible: span, total: frames.length});
    if (tooltip.textContent !== caption) tooltip.textContent = caption;
  }

  for (const section of [summary, chartSlot, orders, slot('timeline'), slot('settings')]) if (section) section.classList.add('px-panel');
  const timeline = slot('timeline');
  let renderTimeline = () => {};
  if (timeline) {
    const collapsible = el('details');
    const title = el('summary', t('timeline', {count: executions.length}));
    collapsible.append(title);
    let offset = 0;
    const list = el('div');
    const render = () => list.replaceChildren(table([t('seq'), 'UTC', t('event'), t('order')], executions.slice(offset, offset + 50)
      .map(item => [item.event_seq, utc(item.time), code('event', item.effect || item.type), item.order_uid])));
    const previous = control('previous', () => { offset = Math.max(0, offset - 50); render(); });
    const next = control('next', () => { if (offset + 50 < executions.length) { offset += 50; render(); } });
    collapsible.append(previous, next, list);
    collapsible.addEventListener('toggle', () => { if (collapsible.open && !list.childNodes.length) render(); });
    timeline.append(collapsible);
    renderTimeline = () => {
      title.textContent = t('timeline', {count: executions.length});
      if (list.childNodes.length) render();
    };
  }
  const settings = slot('settings');
  function renderSettings() {
    if (!settings) return;
    settings.replaceChildren(el('h2', t('runSettings')), table([t('field'), t('value')], [
      [t('symbol'), run.symbol], [t('timeframe'), run.feed_timeframe], [t('currency'), run.currency],
      [t('spreadPoints'), run.cost_model.spread_points], [t('configuredCommission'), run.cost_model.configured_commission],
      [t('dynamicCurrencyConversion'), t(run.cost_model.dynamic_currency_conversion ? 'yes' : 'no')],
      [t('costCoverage'), code('status', report.coverage.costs)]]));
  }
  loadImports();
  const reportView = readPreferences(preferenceKey);
  const defaults = reportView ? null : readPreferences(defaultPreferenceKey);
  const saved = reportView || defaults || {};
  restoreCustomTheme(saved);
  setLanguage(typeof saved.language === 'string' && own(locales, saved.language) ? saved.language : initial.language, false);
  const savedLayout = imported.get(reportView?.layout);
  const preset = typeof reportView?.layout === 'string' && own(presets, reportView.layout) ? presets[reportView.layout] : initial;
  const compatibleLayout = savedLayout?.kind === 'layout' ? savedLayout.value : preset;
  if (Array.isArray(saved.lines)) {
    const ids = new Set(seriesView.map(series => series.id));
    for (const id of saved.lines.slice(0, 256)) if (ids.has(id)) hiddenSeries.add(id);
  }
  applyLayout(compatibleLayout, compatibleLayout === initial ? null : saved.layout);
  restorePanes(saved.panes);
  if (saved.theme === saved.layout && savedLayout?.kind === 'layout') setTheme(compatibleLayout.theme, saved.theme);
  else if (typeof saved.theme === 'string' && (own(themes, saved.theme) || imported.get(saved.theme)?.kind === 'theme')) setTheme(saved.theme);
  else setTheme(compatibleLayout.theme);
  if (!reportView) savePreferences(false);
  renderOrders(); renderTimeline(); renderSettings();
  setWindow(left, span);
})();
