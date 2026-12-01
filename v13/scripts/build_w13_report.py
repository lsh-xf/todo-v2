# -*- coding: utf-8 -*-
"""按 W11 生成版的版式，生成第13周 AI 协作日志。"""
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

OUT = r"E:\webppt\刘仕豪2024150223AI协作日志W13.docx"
SHOT = r"E:\webppt\todo-v4\shots"

doc = Document()
sec = doc.sections[0]
sec.page_width = Inches(8.27)
sec.page_height = Inches(11.69)
sec.left_margin = Inches(1.02)
sec.right_margin = Inches(1.02)
sec.top_margin = Inches(1.0)
sec.bottom_margin = Inches(1.0)

normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(12)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")


def add(text="", kind="body", align=None, indent=False, size=None, font=None, bold=None, sa=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    if align is not None:
        pf.alignment = align
    if indent:
        pf.first_line_indent = Pt(21)
    if sa is not None:
        pf.space_after = Pt(sa)
    if kind in ("code", "quote"):
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        pPr = p._p.get_or_add_pPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), "F2F3F5" if kind == "code" else "F7F8FA")
        pPr.append(shd)
    run = p.add_run(text)
    run.font.name = font or "Times New Roman"
    run.font.size = Pt(size if size else 12)
    if bold is not None:
        run.bold = bold
    if kind == "code":
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
    return p


def h_title(text):
    return add(text, align=WD_ALIGN_PARAGRAPH.CENTER, size=16, font="Arial", bold=True, sa=4)


def h_sub(text):
    return add(text, align=WD_ALIGN_PARAGRAPH.CENTER, size=10.5, sa=10)


def field(text):
    return add(text, indent=True, size=12, bold=False, sa=6)


def task(text):
    return add(text, size=12, bold=False, sa=6)


def bullet(text):
    return add("• " + text, sa=4)


def h1(text):
    p = add(text, size=14, font="Arial", bold=True, sa=8)
    p.paragraph_format.keep_with_next = True
    return p


def h2(text):
    p = add(text, size=12.5, font="Arial", bold=True, sa=6)
    p.paragraph_format.keep_with_next = True
    return p


def cond(text):
    return add(text, size=11, bold=True, sa=6)


def body(text):
    return add(text, sa=4.5)


def label(text):
    p = add(text, indent=True, bold=True, sa=2)
    p.paragraph_format.keep_with_next = True
    return p


def para_indent(text):
    return add(text, indent=True, sa=4.5)


def code(lines):
    last = None
    for line in lines:
        last = add(line if line else " ", kind="code", size=9.5, font="Consolas", bold=False, sa=0)
    if last is not None:
        last.paragraph_format.space_after = Pt(7)


def quote(lines):
    last = None
    for line in lines:
        last = add(line, kind="quote", size=10.5, bold=False, sa=0)
    if last is not None:
        last.paragraph_format.space_after = Pt(7)


def no_split_rows(table, header=True):
    """禁止行内跨页断开；首行设为跨页重复的表头。"""
    for index, row in enumerate(table.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if header and index == 0:
            trPr.append(OxmlElement("w:tblHeader"))


def picture(filename, caption, width=4.45):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(rf"{SHOT}\{filename}", width=Inches(width))
    add(caption, align=WD_ALIGN_PARAGRAPH.CENTER, size=10.5, font="Arial", sa=10)


# ================= 抬头 =================
h_title("AI协作日志W13")
h_sub("文件命名：刘仕豪2024150223AI协作日志W13.docx")
field("姓名：刘仕豪")
field("学号：2024150223")
field(
    "使用的AI工具及方式：WorkBuddy（对话式）。任务 1 让 AI 给页面拆分与路由配置骨架，我自己定 TodoApp 的迁移方式、"
    "把主题按钮提到全局导航栏、补 404 的可点击入口；任务 2 用 Playwright 把 7 项检查写成断言脚本，"
    "并实际复现了 import 拼写错误与 tsc 单文件模式两种报错；任务 3 用结构化 Prompt 让 AI 先分析不改码，"
    "再逐条核对它的结论，其中一条它说对了但论证有漏洞，被我用实测纠正。"
)
field("Git 仓库链接：https://github.com/lsh-xf/todo-v2（代码在 v13/，main 与 feature/w13-router 均已同步）")

task("任务：完成 V4.0 RC —— 在 W12 已有的 React + TypeScript 项目上做工程升级，不是重新开发 Todo。包括：")
bullet("用 React Router 拆出 HomePage / TodoPage / NotFoundPage，配三个路由，用 Link / NavLink 导航并逐项验证。")
bullet("做类型检查、生产构建与生产预览，诊断构建错误并保留排错证据。")
bullet("审查 AI 的路由抽离建议，判断是否需要重构并说明理由。")

# ================= 任务1 =================
h1("一、任务 1：Router 接入与页面映射")
body(
    "任务要求：只新增三个页面，不重写 Todo 业务组件。TodoPage 接管原 TodoApp 的状态逻辑，"
    "完整保留 W12 的实现与 localStorage 持久化；/ → HomePage，/todos → TodoPage，* → NotFoundPage；"
    "BrowserRouter 包裹 Routes，站内导航用 Link / NavLink。"
)
label("1. 我让 AI 做了（页面拆分中 AI 做了什么）")
para_indent(
    "让 AI 按 PPT 任务 1–3 给一份骨架：三个 pages 文件各自返回什么、BrowserRouter 和 Routes 谁包谁、"
    "三条 Route 怎么写、导航用 NavLink 的当前状态怎么取；另外让它给一版 TodoPage 的迁移方案，"
    "约束是不改 TodoForm / TodoList / TodoItem 三个业务组件，持久化逻辑照搬 W12。"
)
label("2. 我做了（我自己完成了什么）")
para_indent(
    "第一，定迁移方式：把 TodoApp 整体搬成 TodoPage.tsx，然后删掉 TodoApp.tsx，而不是让 TodoPage 再包一层 TodoApp。"
    "后者只是给已有组件套个壳，路由表里多一个名字、实际没有页面层，还多一次无意义的渲染嵌套。"
    "第二，把主题按钮从页面头部提到全局导航栏——主题是应用级状态，按钮只挂在 /todos 上，"
    "在首页就没法切主题，「主题跨页保持」这件事也就没法在首页验证。"
    "第三，首页加了一个指向 /no-such-page 的入口，让 404 能在正常点击路径下复现，不用每次手改地址栏。"
    "第四，把 7 项检查写成 Playwright 断言脚本而不是靠肉眼，判据是 DOM 文本、html 上的 data-theme、"
    "以及一个挂在 window 上的探针（切页后探针还在，说明没有整页刷新）。"
)

h2("3. 核心代码片段")
cond("① 路由配置（BrowserRouter + 三个路由 + path=\"*\" 兜底）：tsx")
code([
    "// src/App.tsx",
    "import { BrowserRouter, Route, Routes } from 'react-router-dom';",
    "",
    "function App() {",
    "  return (",
    "    // 主题能跨页保持，靠的是 ThemeProvider 在 <Routes> 之外、",
    "    // 不会被路由切换卸载；它和 BrowserRouter 谁在外层并无影响。",
    "    <ThemeProvider>",
    "      <BrowserRouter>",
    "        <NavBar />",
    "        <Routes>",
    "          <Route path=\"/\" element={<HomePage />} />",
    "          <Route path=\"/todos\" element={<TodoPage />} />",
    "          <Route path=\"*\" element={<NotFoundPage />} />",
    "        </Routes>",
    "      </BrowserRouter>",
    "    </ThemeProvider>",
    "  );",
    "}",
])
cond("② 导航链接（至少两处 Link / NavLink，含一处当前状态）：tsx")
code([
    "// src/components/NavBar.tsx —— 两处 NavLink，用 isActive 渲染当前状态",
    "function navClass({ isActive }: { isActive: boolean }): string {",
    "  return isActive ? 'nav-link nav-link-active' : 'nav-link';",
    "}",
    "",
    "<NavLink to=\"/\" end className={navClass}>首页</NavLink>",
    "<NavLink to=\"/todos\" className={navClass}>待办清单</NavLink>",
    "",
    "// src/pages/HomePage.tsx —— 站内跳转一律用 Link，不用 <a>",
    "<Link className=\"btn-primary\" to=\"/todos\">进入待办清单</Link>",
    "<Link className=\"btn-ghost\" to=\"/no-such-page\">测试兜底路由</Link>",
])

h2("4. 运行截图")
picture("w13-home.png", "图 1  路由 / 首页：导航栏「首页」高亮，正文列出三条路由的路径与页面映射")
picture("w13-todos.png", "图 2  路由 /todos：三条任务，第二条已完成（删除线由 State 驱动）")
picture("w13-404.png", "图 3  未匹配路径 /no-such-page 进入兜底页，显示不存在的路径，导航项全部不高亮")

h2("5. 踩的坑（选填）")
label("坑一：import 路径写成 ./pages/TodoPages，tsc 直接报 TS2307。")
para_indent(
    "这是 PPT 预设的案例，我实际复现了一次。报错原文是 "
    "src/App.tsx(6,22): error TS2307: Cannot find module './pages/TodoPages' or its corresponding type declarations. "
    "行号列号都指到 import 那一句，一眼能判断是路径写错而不是逻辑问题——"
    "「找不到模块」和「模块里的东西没导出」是两回事，前者查文件名，后者查导出。"
)
label("坑二：build 里 tsc 失败会短路，dist/ 留着上一次的产物。")
para_indent(
    "本工程的 build 是 tsc --noEmit && vite build。上面那个 TS2307 的情况下 vite build 根本没执行，"
    "我核对了 dist/assets 里的文件名 hash 跟报错前一模一样，说明产物没变。这时如果直接去 npm run preview，"
    "看到的仍然是旧代码，很容易误判成「改了没用」。所以顺序必须是：看 tsc 退出码 → 重新 build → 再看 preview。"
)
label("坑三（一个被实测推翻的「惯例」）：to=\"/\" 加不加 end 其实一样。")
para_indent(
    "我原本以为根路径的 NavLink 必须加 end，否则 /todos 也会被判定为命中首页。为了确认，我把 end 去掉重新构建，"
    "在 /todos 上读 .nav-link-active，结果只有「待办清单」一个。也就是说 react-router-dom v6 对根路径做了特判，"
    "end 在这里只是把意图写明，并不是在修 bug。这条我保留 end 但按实测写结论——把惯例当事实写进报告，比不写更糟。"
)

# ================= 任务2 =================
h1("二、任务 2：工程构建与行为验证")
body(
    "任务要求：用 npx tsc --noEmit 做类型检查、npm run build 做生产构建、npm run preview 验证构建产物；"
    "逐项确认路由行为：切页不丢状态、刷新后仍显示 TodoPage、前进后退视图随 URL 切换、未知路径显示兜底页。"
)

h2("1. 类型检查与生产构建的终端输出")
body("下面三段是本机实际终端输出（tsc 无输出即代表无类型错误）。")
code([
    "$ npx tsc --noEmit",
    "（无任何输出）",
    "",
    "$ echo $?",
    "0",
    "",
    "$ npm run build",
    "",
    "> todo-v4@4.0.0 build",
    "> tsc --noEmit && vite build",
    "",
    "vite v5.4.21 building for production...",
    "transforming...",
    "✓ 43 modules transformed.",
    "rendering chunks...",
    "computing gzip size...",
    "dist/index.html                   0.72 kB │ gzip:  0.46 kB",
    "dist/assets/index-BWgsJX8u.css    4.72 kB │ gzip:  1.40 kB",
    "dist/assets/index-nxWLzYyE.js   169.72 kB │ gzip: 55.65 kB",
    "✓ built in 1.77s",
    "",
    "$ npm run preview",
    "",
    "  ➜  Local:   http://localhost:4173/",
    "",
])
body(
    "对照 W12：模块数从 37 增到 43（三个页面 + 一个导航栏 + 路由运行时），"
    "JS 体积从 55.6 kB 增到 55.65 kB（gzip），增量几乎全在路由库上；没有出现资源体积类警告。"
)

h2("2. 生产预览与行为验证")
body(
    "预览服务起来后，下面这张表是 Playwright 在 http://localhost:4173 上跑出来的实测结果，"
    "每一条都对应脚本里的一个断言，不是目测。"
)

table = doc.add_table(rows=1, cols=3)
table.style = "Table Grid"
table.alignment = WD_TABLE_ALIGNMENT.CENTER
table.autofit = False
widths = [Inches(1.42), Inches(3.98), Inches(0.83)]
for i, w in enumerate(widths):
    table.columns[i].width = w
headers = ["检查项", "实测证据", "判定"]
for i, (cell, text) in enumerate(zip(table.rows[0].cells, headers)):
    cell.width = widths[i]
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(10.5)
    run.font.name = "Times New Roman"

rows = [
    ["① / 首页", "标题为 Todo · V4.0 RC，.nav-link-active 仅「首页」一项", "通过"],
    ["② /todos", "标题为「待办清单」，空状态文案正常，导航高亮「待办清单」", "通过"],
    ["③ 未知路径", "/no-such-page 显示 404，页面回显该路径，导航无高亮项", "通过"],
    ["④ 导航切换", "切页后 window 探针仍在（未整页刷新），URL 变为 /todos", "通过"],
    ["⑤ 增删改", "加 3 条 → 共 3 条；勾选 1 条 → 未完成 2 条；删除 1 条 → 剩 2 条", "通过"],
    ["⑥ 主题切换", "点击按钮后 html[data-theme] 由 light 变 dark", "通过"],
    ["⑦ 切页返回", "回首页再进 /todos，仍是 3 条、其中 1 条带删除线", "通过"],
    ["刷新", "在 /todos 刷新后 URL 不变，仍是 TodoPage，2 条数据还在", "通过"],
    ["前进 / 后退", "后退回 / 显示首页，前进回 /todos 显示待办，视图随 URL 切换", "通过"],
    ["运行时错误", "pageerror 与 console.error 合计 0 条", "通过"],
]
for row_data in rows:
    row = table.add_row()
    for i, text in enumerate(row_data):
        cell = row.cells[i]
        cell.width = widths[i]
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i != 1 else WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(text)
        run.font.size = Pt(10.5)
        run.font.name = "Times New Roman"

no_split_rows(table)

cap = add("表 1  生产预览下的路由与行为验证结果", align=WD_ALIGN_PARAGRAPH.CENTER, size=10.5, font="Arial", sa=10)
cap.paragraph_format.space_before = Pt(4)

body(
    "关于「切页返回的数据是不是靠 localStorage 恢复」：是。路由切换会卸载 TodoPage，"
    "useState 随之重置，重新进入时由惰性初始化 useState<Todo[]>(loadTodos) 再读一次盘。"
    "我在首页时读 localStorage.getItem('todos')，拿到的正是那 3 条带完成态的 JSON，"
    "说明数据在离开页面就已经落盘，不是靠内存里的状态蒙混过关。"
)
body(
    "关于「改代码后有没有重新 build」：有。中途改了导航栏品牌文案和首页首段，改完先跑 tsc，"
    "再 rm -rf dist && npm run build，确认产物 hash 从 index-DG3dcrqo.js 变成 index-nxWLzYyE.js 之后才刷新预览。"
    "4173 只是 vite preview 的默认端口，不是固定端口——我启动时显式加了 --port 4173 --strictPort，"
    "如果 4173 被占用它会直接报错而不是悄悄换端口，这样报告里的地址和实测就对得上。"
)

h2("3. 运行截图")
picture("w13-todos-dark.png", "图 4  切到深色后回首页再进 /todos：主题仍为 dark，三条数据与完成态都在")
picture("w13-todos-returned.png", "图 5  切页返回后的 /todos：三条任务、一条已完成，页脚「共 3 条 · 未完成 2 条」")

h2("4. 踩的坑（选填）")
label("坑一：npx tsc --noEmit src/App.tsx 传了单文件，报一屏 Cannot find name 'Map'。")
para_indent(
    "PPT 专门提醒过不要传单个文件，我还是试了一次，结果确实是误导性的："
    "报错全在 node_modules 里的 .d.ts，内容都是 Cannot find name 'Map' / 'Set' / 'Iterable'，"
    "提示把 lib 改成 es2015 或更高。根因是单文件模式不走 tsconfig.json，lib 掉回默认的 ES5，"
    "于是路由库和 @types 里的 Map/Set 全成了未定义。这些报错跟我的代码一点关系都没有，"
    "照着它去改 tsconfig 的 lib 反而会把真正的配置搞乱。项目模式检查就一条：npx tsc --noEmit。"
)
label("坑二：运行期还有一个 404，来自 favicon。")
para_indent(
    "第一轮脚本跑完，pageerror 是 0，但 console.error 有一条 Failed to load resource: 404。"
    "加了 response 监听把状态码 >=400 的请求打出来，确认是浏览器自动请求 /favicon.ico。"
    "在 index.html 里补了一个内联 SVG 的 favicon（data URI，不额外产生请求），重跑之后 runtime_errors 变成空数组。"
    "这类噪音不处理，以后真正的 404 混在里面就看不出来了。"
)

# ================= 任务3 =================
h1("三、任务 3：AI 架构建议审查")
body(
    "任务要求：当前三个路由都集中在 App.tsx（见下）。把这段上下文发给 AI，问它「路由配置是否值得抽离成独立文件」；"
    "不要改代码，先让它分析，然后审查它的结论是否值得采纳。"
)
body("上下文代码（发给 AI 的原始代码）：tsx")
code([
    "function App() {",
    "  return (",
    "    <BrowserRouter>",
    "      <Routes>",
    "        <Route path=\"/\" element={<HomePage />} />",
    "        <Route path=\"/todos\" element={<TodoPage />} />",
    "        <Route path=\"*\" element={<NotFoundPage />} />",
    "      </Routes>",
    "    </BrowserRouter>",
    "  );",
    "}",
])

h2("1. 我的 Prompt（提问约束）")
body("发给 AI 的原文（连同上面的 App.tsx、src 目录树、三个页面的职责说明一起给）：")
quote([
    "请审查我当前 React + TypeScript + Vite Todo 项目的路由组织方案。",
    "当前只有首页、Todo 页面和 404 页面，三条路由都写在 App.tsx 里。",
    "",
    "请分析：",
    "1. 当前路由组织是否有实际问题？",
    "2. 是否有必要抽离路由配置？",
    "3. 抽离会引入什么复杂度？",
    "4. 路由调整会导致 Todo 状态丢失或 ThemeProvider 重新挂载吗？",
    "",
    "约束：不要改代码，先给出分析。",
    "另外请明确回答：如果我拒绝抽离，你会认为这是技术债吗？",
])

h2("2. AI 的建议（核心结论摘录）")
body("AI 回复的原文片段（未改写）：")
quote([
    "结论：当前三条扁平路由（/、/todos、*）不构成实际问题，",
    "不建议为了「看起来更工程化」而抽离。",
    "",
    "依据一，规模：3 条路由、无嵌套、无懒加载、无路由守卫、",
    "无动态参数，路由表本身 5 行。抽离不会降低任何一处复杂度，",
    "只是把这 5 行搬到另一个文件。",
    "依据二，收益：抽离的真实收益只有三条——多处复用同一份",
    "路由表、单测时可直接渲染路由、给路由加统一包装",
    "（鉴权/埋点/懒加载）。这三条在当前工程都不成立，",
    "因为只有 App.tsx 一个消费者。",
    "依据三，成本：多一个文件、多一次 import 跳转；",
    "排查「路由为什么没匹配」要在两个文件之间来回看。",
    "",
    "如果仍要抽离，推荐的最小形态是 src/routes.tsx 导出",
    "<AppRoutes />，App.tsx 保留 ThemeProvider + BrowserRouter，",
    "routes.tsx 只放 Routes/Route。",
    "不要把 BrowserRouter 一起搬进去——路由环境是应用级关注点，",
    "和路由表不是一回事。",
    "",
    "关于状态：抽离路由表不会导致 ThemeProvider 重新挂载，",
    "重挂载只看组件树位置，不看 JSX 写在哪个文件里。",
    "会变的是 TodoPage，路由切换时它本来就会被卸载重挂，",
    "这是 Router 的行为，与抽离无关；它的 todos 靠 localStorage",
    "惰性初始化恢复，所以数据不丢。真正的风险是有人顺手重构时",
    "把 Provider 挪进页面里。",
    "",
    "所以：抽离是可选的整理动作，不是修复。拒绝抽离不算技术债，",
    "但建议在 App.tsx 里留一行注释，说明路由集中在此。",
])

h2("3. 审查报告")
label("① 当前路由组织是否真有实际问题？（写出 AI 没提到的一个角度）")
para_indent(
    "有，但不是 AI 说的那个层面。AI 判断「只有 App.tsx 一个消费者」，这个前提在当前工程里是错的——"
    "路由信息其实散在三处：App.tsx 的 <Routes> 是「路径 → 页面组件」，NavBar.tsx 的两个 NavLink 是「路径 → 导航文案」，"
    "HomePage.tsx 里还有一个手写的 ROUTES 数组是「路径 → 页面名 → 说明」，专门给用户看路由表。"
    "现在要加一条 /about，得改三个文件、四处地方，漏一处就出现「页面能访问但导航里没有」或「导航里有但首页路由表少一行」。"
    "这才是真实的配置散落。但它的性质和 AI 讨论的「抽不抽文件」不是一回事：问题不在于文件数量，"
    "而在于同一份映射没有单一数据源。把 JSX 搬到 routes.tsx 并不能解决它——数据仍然要在 NavBar 和 HomePage 里各写一遍。"
)
para_indent(
    "第二个 AI 没提到的角度：ThemeProvider 必须在 <Routes> 之外这条约束，代码里原本一个字都没写。"
    "AI 在分析里说「Provider 在最外层所以安全」，但它没意识到这句话在代码里没有任何保护——"
    "下一个人重排 JSX 就会踩，而且踩了之后现象很隐蔽：页面不报错，只是切页后主题悄悄掉回浅色。"
    "修这个问题的成本是两行注释，收益比抽离路由表高得多。"
)
label("② 抽离是否引入不必要的复杂度（文件更多、层次更深）？")
para_indent(
    "是。按 AI 自己列的收益清单，三条收益在当前工程全都不成立，代价却是实打实的：多一个文件、"
    "多一层 import 跳转、多一处「路由为什么没匹配」要跨文件读的排查路径。三条扁平路由的抽离属于"
    "「结构上更整齐，行为上零变化」，这是我拒绝它的核心理由。"
)
para_indent(
    "但要把两种「集中」分开看。把 <Routes> 的 JSX 搬到独立组件，是层级搬家，收益为零；"
    "而把「路径 → 页面 → 导航文案」抽成一份数据（比如 src/routes.ts），让 Routes、NavBar、HomePage 都从它生成，"
    "消除的是重复，收益真实。AI 建议的是前者，我记下的是后者，但也不在本周 RC 里做——"
    "RC 阶段的改动原则是不引入新的行为面。"
)
label("③ 状态与主题是否跨页保持？我是怎么验证的？")
para_indent(
    "状态（todos）：保持，但机制不是 React 状态而是 localStorage。TodoPage 卸载后 useState 重置，"
    "惰性初始化重新读盘。实测：3 条任务、其中 1 条已完成，点「首页」再点「待办清单」，回来仍是 3 条、仍是 1 条带删除线；"
    "停在首页时读 localStorage.getItem('todos')，拿到的就是这 3 条带完成态的 JSON。"
)
para_indent(
    "主题：跨页导航保持。原因是 ThemeProvider 位于 <Routes> 之外，路由切换只替换 Routes 命中的那个页面组件，"
    "Provider 不参与替换。实测：在 /todos 切到 dark，回首页，再进 /todos，html[data-theme] 一路都是 dark。"
)
para_indent(
    "但有一处 AI 没提、我自己测出来的：硬刷新后主题回到 light。因为 W12 的 ThemeContext 只写 "
    "document.documentElement.dataset.theme，没有写 localStorage（实测 localStorage.getItem('theme') 为 null）。"
    "所以准确的说法是「主题跨页成立、跨刷新不成立」，这跟抽离毫无关系，是 W12 留下的未完成项。"
)
para_indent(
    "顺带纠正一个常见假设，也是这条审查里唯一一个我用实测推翻 AI 表述的地方："
    "AI 说「Provider 在最外层所以安全」，容易被读成「ThemeProvider 必须在 BrowserRouter 外层」。"
    "我把两者对调（BrowserRouter 包住 ThemeProvider）重新构建，切页后 theme 依然是 dark。"
    "真正起作用的是「Provider 在 Routes 之上、不会被路由切换卸载」，而不是它和 BrowserRouter 谁在外层。"
    "这条差别看似咬文嚼字，但它决定了以后想调整结构时到底哪条线不能动。"
)

h2("4. 我的处置：接受、拒绝还是部分修改？")
body(
    "部分修改。拒绝的是方案 B 的本体——把 <Routes> 的 JSX 抽成独立组件，三条扁平路由收益为零，"
    "代价是真实的跨文件阅读成本。接受的是它「不要把 BrowserRouter 一起搬进 routes 文件」这条："
    "路由环境是应用级关注点，和路由表确实不是一回事，混在一起以后想在最外层加东西还得再拆一次。"
)
body(
    "实际落地的修改只有一处：在 App.tsx 里把 Provider 的位置约束写成注释，并把实测结论（与 BrowserRouter 顺序无关）"
    "一并标出来，避免后人按错的理由去「保护」它。这一处改动零行为变化，但它防的是最难查的那类问题——不报错、只掉状态。"
)
body(
    "记为待办、不进本周 RC 的有两条：一是把「路径 → 页面 → 导航文案」抽成单一数据源（属于结构重构，"
    "会触碰三个文件，不该在接入路由这一周顺手做）；二是把主题持久化到 localStorage（属于 W12 遗留项，"
    "本周只需要如实记录它没做到，不应该顺手补完让验证结论变模糊）。"
)
body(
    "AI 建议里我认为有风险的一条：「抽离不会导致 ThemeProvider 重挂载，所以放心抽」。这句结论本身正确，"
    "但论证方式有隐患——它把「文件位置」和「组件树位置」分开讲了，却没说透「重挂载只看组件树」。"
    "如果照它的推荐把 BrowserRouter 留在 App.tsx，日后有人为了「更彻底」把 BrowserRouter 也搬进 routes 模块，"
    "App.tsx 就只剩一个 <AppRoutes />，Provider 和 Router 的嵌套关系被藏进另一个文件，"
    "届时想调整层级要同时改两个文件、还得先把这个隐式依赖读出来。这是「为了整齐」埋下的结构风险，我明确不采纳。"
)

# ================= 总结 =================
h1("四、一句话总结")
body("本周从「单页 Todo」走到「多页工程化」，你最大的收获是什么？")
body(
    "最大的收获是学会先分清一个建议改的是结构还是行为：抽离路由表属于整理，改完一行行为都不变，"
    "收益全在心理上；而 Provider 放在哪一层、数据放 URL 还是放 localStorage，才是真正会改变行为的修复。"
    "判断值不值得做，先问它动的是结构还是行为，再问坏了之后报不报错。"
)

doc.save(OUT)
print("saved:", OUT)
