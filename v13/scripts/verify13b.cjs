const { chromium } = require('playwright-core');
const path = require('path');

const BASE = 'http://localhost:4173';
const outDir = path.join(__dirname, '..', 'shots');

(async () => {
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  const context = await browser.newContext({
    viewport: { width: 760, height: 620 },
    deviceScaleFactor: 2.5,
    locale: 'zh-CN',
  });
  const page = await context.newPage();

  const bad = [];
  page.on('response', (res) => {
    if (res.status() >= 400) bad.push(res.status() + ' ' + res.url());
  });

  const r = {};

  // 从首页进入（整页加载一次，之后全部走客户端路由）
  await page.goto(BASE + '/', { waitUntil: 'networkidle' });
  await page.evaluate(() => localStorage.clear());
  await page.reload({ waitUntil: 'networkidle' });

  r.theme_on_home = await page.getAttribute('html', 'data-theme');

  // SPA 导航到 /todos，先加几条任务，再切深色
  await page.click('.nav-link[href="/todos"]');
  await page.waitForSelector('.todo-form');
  for (const t of ['读懂 Router 的路径映射', '把 TodoApp 搬进 TodoPage', '跑通 tsc / build / preview']) {
    await page.fill('.todo-input', t);
    await page.press('.todo-input', 'Enter');
  }
  await page.locator('.todo-item input[type=checkbox]').nth(1).check();
  await page.click('.btn-theme');
  await page.waitForTimeout(300);
  r.theme_on_todos_dark = await page.getAttribute('html', 'data-theme');
  await page.screenshot({ path: path.join(outDir, 'w13-todos-dark.png') });

  // SPA 导航回首页：ThemeProvider 在 BrowserRouter 外，不应重挂载
  await page.evaluate(() => {
    window.__themeProbe = 'alive';
  });
  await page.click('.nav-link[href="/"]');
  await page.waitForSelector('.route-list');
  r.theme_back_on_home = await page.getAttribute('html', 'data-theme');
  r.no_reload_on_return = await page.evaluate(() => window.__themeProbe === 'alive');

  // 首页无主题按钮，用 URL 再前进一次确认
  await page.click('.nav-link[href="/todos"]');
  await page.waitForSelector('.todo-form');
  r.theme_second_time_todos = await page.getAttribute('html', 'data-theme');

  // 数据仍在
  r.items_after_roundtrip = await page.locator('.todo-item').count();

  // 硬刷新后主题的行为（如实记录）
  await page.reload({ waitUntil: 'networkidle' });
  r.theme_after_hard_reload = await page.getAttribute('html', 'data-theme');
  r.storage_theme_key = await page.evaluate(() => localStorage.getItem('theme'));

  r.bad_responses = bad;

  console.log(JSON.stringify(r, null, 2));
  await browser.close();
})();
