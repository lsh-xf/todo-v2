const { chromium } = require('playwright-core');
const fs = require('fs');
const path = require('path');

const BASE = 'http://localhost:4173';
const outDir = path.join(__dirname, '..', 'shots');
fs.mkdirSync(outDir, { recursive: true });

function ok(cond) {
  return cond ? 'PASS' : 'FAIL';
}

(async () => {
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  const context = await browser.newContext({
    viewport: { width: 760, height: 620 },
    deviceScaleFactor: 2.5,
    locale: 'zh-CN',
  });
  const page = await context.newPage();

  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push('console: ' + m.text());
  });

  const r = {};

  // ---------- ① 首页 ----------
  await page.goto(BASE + '/', { waitUntil: 'networkidle' });
  await page.evaluate(() => localStorage.clear());
  await page.reload({ waitUntil: 'networkidle' });
  r['1_home_heading'] = (await page.textContent('.app-header h1')).trim();
  r['1_home_url'] = page.url();
  r['1_nav_active'] = await page.evaluate(() =>
    Array.from(document.querySelectorAll('.nav-link'))
      .filter((a) => a.classList.contains('nav-link-active'))
      .map((a) => a.textContent.trim()),
  );
  await page.screenshot({ path: path.join(outDir, 'w13-home.png') });

  // ---------- ② Todo 页面 ----------
  await page.goto(BASE + '/todos', { waitUntil: 'networkidle' });
  await page.waitForSelector('.todo-form');
  r['2_todos_heading'] = (await page.textContent('.app-header h1')).trim();
  r['2_todos_empty'] = (await page.textContent('.empty')).trim();
  r['2_nav_active'] = await page.evaluate(() =>
    Array.from(document.querySelectorAll('.nav-link'))
      .filter((a) => a.classList.contains('nav-link-active'))
      .map((a) => a.textContent.trim()),
  );

  // ---------- ⑤ Todo 增 / 改 / 删 ----------
  const tasks = ['读懂 Router 的路径映射', '把 TodoApp 搬进 TodoPage', '跑通 tsc / build / preview'];
  for (const t of tasks) {
    await page.fill('.todo-input', t);
    await page.press('.todo-input', 'Enter');
  }
  r['5_after_add_count'] = await page.locator('.todo-item').count();
  r['5_after_add_footer'] = (await page.textContent('.app-footer')).trim();

  await page.locator('.todo-item input[type=checkbox]').nth(1).check();
  r['5_after_toggle_done'] = await page.locator('.todo-item.is-done').count();
  r['5_after_toggle_footer'] = (await page.textContent('.app-footer')).trim();

  await page.screenshot({ path: path.join(outDir, 'w13-todos.png') });

  // ---------- ⑥ 主题切换 ----------
  r['6_theme_before'] = await page.getAttribute('html', 'data-theme');
  await page.click('.btn-theme');
  await page.waitForTimeout(350);
  r['6_theme_after'] = await page.getAttribute('html', 'data-theme');

  // ---------- ③ 未知路径 → 404 ----------
  await page.goto(BASE + '/no-such-page', { waitUntil: 'networkidle' });
  r['3_404_code'] = (await page.textContent('.notfound-code')).trim();
  r['3_404_path'] = (await page.textContent('.notfound-path')).replace(/\s+/g, ' ').trim();
  r['3_404_url'] = page.url();
  r['3_nav_active'] = await page.evaluate(
    () => document.querySelectorAll('.nav-link-active').length,
  );
  await page.screenshot({ path: path.join(outDir, 'w13-404.png') });

  // ---------- ④ 导航切换：不整页刷新 ----------
  await page.goto(BASE + '/', { waitUntil: 'networkidle' });
  await page.evaluate(() => {
    window.__spaProbe = 'alive';
  });
  await page.click('.nav-link[href="/todos"]');
  await page.waitForSelector('.todo-form');
  r['4_spa_no_reload'] = await page.evaluate(() => window.__spaProbe === 'alive');
  r['4_url_after_nav'] = page.url();
  r['4_nav_active_after_nav'] = await page.evaluate(() =>
    Array.from(document.querySelectorAll('.nav-link'))
      .filter((a) => a.classList.contains('nav-link-active'))
      .map((a) => a.textContent.trim()),
  );

  // ---------- ⑦ 切到首页再返回，数据是否保留 ----------
  r['7_theme_cross_page'] = await page.getAttribute('html', 'data-theme');
  await page.click('.nav-link[href="/"]');
  await page.waitForSelector('.route-list');
  r['7_home_theme_kept'] = await page.getAttribute('html', 'data-theme');
  r['7_storage_while_home'] = await page.evaluate(() => localStorage.getItem('todos'));

  await page.click('.nav-link[href="/todos"]');
  await page.waitForSelector('.todo-item');
  r['7_back_count'] = await page.locator('.todo-item').count();
  r['7_back_texts'] = await page.locator('.todo-text').allTextContents();
  r['7_back_done'] = await page.locator('.todo-item.is-done').count();
  await page.screenshot({ path: path.join(outDir, 'w13-todos-returned.png') });

  // ---------- 删除一条 ----------
  await page.locator('.btn-delete').first().click();
  r['5_after_delete_count'] = await page.locator('.todo-item').count();

  // ---------- 刷新后仍停在 /todos ----------
  await page.reload({ waitUntil: 'networkidle' });
  await page.waitForSelector('.todo-item');
  r['8_after_reload_url'] = page.url();
  r['8_after_reload_count'] = await page.locator('.todo-item').count();
  r['8_after_reload_theme'] = await page.getAttribute('html', 'data-theme');

  // ---------- 前进 / 后退 ----------
  await page.goBack({ waitUntil: 'networkidle' });
  r['9_back_url'] = page.url();
  r['9_back_view'] = (await page.locator('.app-header h1').first().textContent()).trim();
  await page.goForward({ waitUntil: 'networkidle' });
  await page.waitForSelector('.todo-item');
  r['9_forward_url'] = page.url();
  r['9_forward_view'] = (await page.locator('.app-header h1').first().textContent()).trim();

  r['runtime_errors'] = errors;

  console.log(JSON.stringify(r, null, 2));
  await browser.close();
})();
