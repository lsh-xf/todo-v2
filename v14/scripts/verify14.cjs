/**
 * 第14周功能验证：状态独立、过滤、持久化边界，并出图。
 */
const { chromium } = require('playwright-core');
const fs = require('fs');
const path = require('path');

const BASE = 'http://localhost:4173';
const outDir = path.join(__dirname, '..', 'shots');
fs.mkdirSync(outDir, { recursive: true });

(async () => {
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  const context = await browser.newContext({
    viewport: { width: 760, height: 500 },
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

  // 截图前让焦点落定：点击导航后 <a> 上会留焦点环，看起来像两项同时高亮
  async function settle() {
    await page.evaluate(() => {
      if (document.activeElement instanceof HTMLElement) document.activeElement.blur();
    });
    await page.mouse.move(12, 320);
    await page.waitForTimeout(120);
  }


  // ---------- TodoPage 加任务 A ----------
  await page.goto(BASE + '/todos', { waitUntil: 'networkidle' });
  await page.evaluate(() => localStorage.clear());
  await page.reload({ waitUntil: 'networkidle' });
  await page.waitForSelector('.todo-form');

  for (const t of ['任务A-写周报', '任务A-跑构建']) {
    await page.fill('.todo-input', t);
    await page.press('.todo-input', 'Enter');
  }
  await settle();
  await page.screenshot({ path: path.join(outDir, 'w14-todos.png') });
  r.todosTexts = await page.locator('.todo-text').allTextContents();
  r.todosStorage = await page.evaluate(() => localStorage.getItem('todos'));

  // ---------- 切到 ArchivePage：不应看到 A ----------
  await page.click('.nav-link[href="/archive"]');
  await page.waitForSelector('.page-note');
  r.archiveAfterTodosTexts = await page.locator('.todo-text').allTextContents();
  r.archiveEmptyBeforeAdd = await page.locator('.empty').count();
  // 这一张是任务3 的直接证据：TodoPage 有两条任务A 时，归档页是空的
  await settle();
  await page.screenshot({ path: path.join(outDir, 'w14-archive-empty.png') });

  for (const t of ['任务B-打草稿']) {
    await page.fill('.todo-input', t);
    await page.press('.todo-input', 'Enter');
  }
  r.archiveTexts = await page.locator('.todo-text').allTextContents();
  r.archiveStorageUnchanged = await page.evaluate(() => localStorage.getItem('todos'));
  await settle();
  await page.screenshot({ path: path.join(outDir, 'w14-archive.png') });

  // ---------- 回到 TodoPage：不应看到 B ----------
  await page.click('.nav-link[href="/todos"]');
  await page.waitForSelector('.todo-item');
  r.todosBackTexts = await page.locator('.todo-text').allTextContents();
  await settle();
  await page.screenshot({ path: path.join(outDir, 'w14-todos-back.png') });

  // ---------- ArchivePage 刷新即清空（纯内存） ----------
  await page.click('.nav-link[href="/archive"]');
  await page.waitForSelector('.page-note');
  await page.reload({ waitUntil: 'networkidle' });
  await page.waitForSelector('.page-note');
  r.archiveAfterReloadCount = await page.locator('.todo-item').count();
  r.archiveAfterReloadEmpty = await page.locator('.empty').count();

  // ---------- TodoPage 刷新后仍在 ----------
  await page.click('.nav-link[href="/todos"]');
  await page.waitForSelector('.todo-item');
  r.todosAfterRoundTrip = await page.locator('.todo-text').allTextContents();

  // ---------- 过滤：勾一条后看三种过滤的条数 ----------
  await page.locator('.todo-item input[type=checkbox]').first().check();
  r.filterAllCount = await page.locator('.todo-item').count();

  await page.click('.filter-btn:nth-child(3)');
  r.filterDoneCount = await page.locator('.todo-item').count();
  r.filterDoneTexts = await page.locator('.todo-text').allTextContents();
  await settle();
  await page.screenshot({ path: path.join(outDir, 'w14-filter-done.png') });

  await page.click('.filter-btn:nth-child(2)');
  r.filterActiveCount = await page.locator('.todo-item').count();

  // 已完成过滤下删掉唯一一条，验证空状态
  await page.click('.filter-btn:nth-child(3)');
  await page.locator('.btn-delete').first().click();
  r.filterDoneAfterDelete = await page.locator('.todo-item').count();
  r.filterDoneEmptyShown = await page.locator('.empty').count();
  await settle();
  await page.screenshot({ path: path.join(outDir, 'w14-filter-empty.png') });

  await page.click('.filter-btn:nth-child(1)');
  r.filterAllAfterDelete = await page.locator('.todo-item').count();

  // ---------- 选做：草稿页是第三个调用点 ----------
  await page.click('.nav-link[href="/draft"]');
  await page.waitForSelector('.page-note');
  r.draftEmptyBeforeAdd = await page.locator('.todo-item').count();
  r.draftAfterTodosTexts = await page.locator('.todo-text').allTextContents();
  await page.fill('.todo-input', '任务C');
  await page.press('.todo-input', 'Enter');
  r.draftTexts = await page.locator('.todo-text').allTextContents();
  r.draftStorage = await page.evaluate(() => localStorage.getItem('todos'));
  await settle();
  await page.screenshot({ path: path.join(outDir, 'w14-draft.png') });

  // 切回待办清单：仍只有任务A，任务C 没有混进来
  await page.click('.nav-link[href="/todos"]');
  await page.waitForSelector('.todo-form');
  r.todosAfterDraft = await page.locator('.todo-text').allTextContents();

  r.runtimeErrors = errors;
  console.log(JSON.stringify(r, null, 2));
  await browser.close();
})();
