/**
 * 重渲染计数：在任务输入框里逐字打字，统计各组件执行了几次组件函数。
 * 用法：node scripts/perf-probe.cjs <label>
 * 结果写到 logs/perf-<label>.json
 */
const { chromium } = require('playwright-core');
const fs = require('fs');
const path = require('path');

const BASE = process.env.PROBE_BASE || 'http://localhost:4173';
const label = process.argv[2] || 'run';
const outDir = path.join(__dirname, '..', 'logs');
fs.mkdirSync(outDir, { recursive: true });

const TYPE_TEXT = 'abcde';

(async () => {
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  const context = await browser.newContext({ viewport: { width: 760, height: 620 }, locale: 'zh-CN' });
  const page = await context.newPage();

  let lines = [];
  page.on('console', (msg) => {
    const text = msg.text();
    if (text.startsWith('[render]')) lines.push(text);
  });

  await page.goto(BASE + '/todos', { waitUntil: 'networkidle' });
  await page.evaluate(() => localStorage.clear());
  await page.reload({ waitUntil: 'networkidle' });
  await page.waitForSelector('.todo-form');

  const tasks = ['任务一', '任务二', '任务三'];
  for (const task of tasks) {
    await page.fill('.todo-input', task);
    await page.press('.todo-input', 'Enter');
  }

  // 计数只统计「打字」这一段，把挂载与新增任务产生的日志清掉
  lines = [];
  // Profiler 的提交记录也一并清空，只保留打字这一段
  await page.evaluate(() => {
    if (window.__commits) window.__commits.length = 0;
  });
  const started = Date.now();
  await page.type('.todo-input', TYPE_TEXT, { delay: 60 });
  await page.waitForTimeout(400);
  const elapsed = Date.now() - started;

  const commits = await page.evaluate(() => (window.__commits || []).slice());
  const durations = commits.map((c) => c.actualDuration);
  const count = (name) => lines.filter((l) => l.startsWith(`[render] ${name} `)).length;

  const result = {
    label,
    typed: TYPE_TEXT,
    taskCount: tasks.length,
    elapsedMs: elapsed,
    renders: {
      TodoPage: count('TodoPage'),
      TodoList: count('TodoList'),
      TodoItem: count('TodoItem'),
    },
    totalRenderLines: lines.length,
    itemDetail: lines.filter((l) => l.startsWith('[render] TodoItem ')).slice(0, 6),
    // 保留原始输出，报告里要贴的是真实终端文字，不是复述
    allLines: lines,
    // React Profiler 自己测的提交耗时（毫秒）
    commitStats: {
      commits: commits.length,
      totalActual: +durations.reduce((a, b) => a + b, 0).toFixed(3),
      maxActual: durations.length ? +Math.max(...durations).toFixed(3) : 0,
      avgActual: durations.length
        ? +(durations.reduce((a, b) => a + b, 0) / durations.length).toFixed(3)
        : 0,
    },
    commitDetail: commits.map((c) => `${c.phase} actual=${c.actualDuration.toFixed(2)}ms`),
  };

  fs.writeFileSync(path.join(outDir, `perf-${label}.json`), JSON.stringify(result, null, 2));
  console.log(JSON.stringify(result, null, 2));
  await browser.close();
})();
