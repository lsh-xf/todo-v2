# -*- coding: utf-8 -*-
"""按 W11/W13 同一套版式，生成第14周 AI 协作日志。"""
import os

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

OUT = r"E:\webppt\刘仕豪2024150223AI协作日志W14.docx"
SHOT = r"E:\webppt\todo-v4\shots"
CACHE = os.path.join(SHOT, "_report")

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


def code(lines, keep=False):
    """整段代码放进一个段落，行间用软换行（w:br）。
    一行一个带底纹的段落会让 converter 逐个算背景框，几百个下来明显变慢。"""
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(7)
    pf.line_spacing = 1.0
    if keep:
        pf.keep_together = True
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), "F2F3F5")
    pPr.append(shd)
    for i, line in enumerate(lines):
        run = p.add_run(line if line else " ")
        run.font.name = "Consolas"
        run.font.size = Pt(9.5)
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        if i < len(lines) - 1:
            run.add_break()
    return p


def quote(lines):
    last = None
    for line in lines:
        last = add(line, kind="quote", size=10.5, bold=False, sa=0)
    if last is not None:
        last.paragraph_format.space_after = Pt(7)


def no_split_rows(table, header=True):
    for index, row in enumerate(table.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if header and index == 0:
            trPr.append(OxmlElement("w:tblHeader"))


def _embedded(filename):
    """把截图量化成 256 色再嵌进 docx：尺寸不变、观感不变，体积约降到四成。
    原图留在 shots/ 里不动，转换用的副本放 shots/_report/。"""
    os.makedirs(CACHE, exist_ok=True)
    dst = os.path.join(CACHE, filename)
    src = os.path.join(SHOT, filename)
    if (not os.path.exists(dst)) or os.path.getmtime(dst) < os.path.getmtime(src):
        from PIL import Image

        im = Image.open(src).convert("RGB")
        im.quantize(colors=256, method=Image.MEDIANCUT, dither=Image.NONE).save(
            dst, "PNG", optimize=True
        )
    return dst


def picture(filename, caption, width=4.0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(_embedded(filename), width=Inches(width))
    add(caption, align=WD_ALIGN_PARAGRAPH.CENTER, size=10.5, font="Arial", sa=10)


def make_table(headers, rows, widths, caption, center_cols=(0,), caption_text=None, keep=False):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for i, w in enumerate(widths):
        table.columns[i].width = Inches(w)
    for i, (cell, text) in enumerate(zip(table.rows[0].cells, headers)):
        cell.width = Inches(widths[i])
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(10.5)
        run.font.name = "Times New Roman"
    for row_data in rows:
        row = table.add_row()
        for i, text in enumerate(row_data):
            cell = row.cells[i]
            cell.width = Inches(widths[i])
            p = cell.paragraphs[0]
            p.alignment = (
                WD_ALIGN_PARAGRAPH.CENTER if i in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            )
            run = p.add_run(text)
            run.font.size = Pt(10.5)
            run.font.name = "Times New Roman"
    no_split_rows(table)
    if keep:
        # 整表绑定：不让表格被拆到两页（配合表头重复，跨页时也不会丢标题）
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    para.paragraph_format.keep_with_next = True
    cap = add(caption, align=WD_ALIGN_PARAGRAPH.CENTER, size=10.5, font="Arial", sa=10)
    cap.paragraph_format.space_before = Pt(4)
    return table


# ================= 抬头 =================
h_title("AI协作日志W14")
h_sub("文件命名：刘仕豪2024150223AI协作日志W14.docx")
field("姓名：刘仕豪")
field("学号：2024150223")
field(
    "使用的AI工具及方式：WorkBuddy（对话式）。任务 1 让 AI 给 useTodos 的封装边界与三个操作函数的模板，"
    "我自己定「Hook 不碰持久化」这条边界、把初始值改成参数；任务 2 用 Playwright 逐字打字数渲染日志，"
    "把 memo / useCallback / useMemo 拆成四组分别构建测量；任务 3 先写判断再问 AI，对它的「改 Hook 读 Context」"
    "这条建议做了实测反驳。"
)
field(
    "Git 仓库链接：https://github.com/lsh-xf/todo-v2"
    "（代码在 v14/，main 与 feature/w14-hooks 均已同步）"
)

task("任务：完成 V4.0 正式版本 —— 在 V4.0 RC 项目上做工程完善，不重新开发 Todo。包括：")
bullet("用自定义 Hook 复用增删改逻辑；本周新建 ArchivePage（最小演示页），验证与既有 TodoPage 状态独立。")
bullet("观察输入框打字引发的重渲染，用 React.memo、useCallback、useMemo 优化并判断优化是否真有收益。")
bullet("完成 AI 方案比较与架构审查，比较两种状态方案并作出独立技术决策。")

# ================= 任务1 =================
h1("一、任务 1：自定义 Hooks 与状态独立")
body(
    "任务要求：V4.0 RC 只有 HomePage / TodoPage / NotFoundPage，本周新建最小演示页 ArchivePage"
    "（纯内存、不做归档流程），不重写已有组件。新建 src/hooks/useTodos.ts，函数式更新封装 addTodo、"
    "toggleTodo、removeTodo；两页分别调用验证状态互不干扰。沿用已有 Todo 类型、Props 和 ID 约定；"
    "该 Hook 不负责持久化。DraftPage 选做。"
)
label("1. 我让 AI 做了（Hook 抽离中 AI 做了什么）")
para_indent(
    "让 AI 按 PPT 第 18 页的模板给出 useTodos 的骨架：useState 放什么、三个操作函数怎么写、"
    "返回值形状（todos 加三个函数）怎么定；再让它说 ArchivePage 作为「最小演示页」信息量该到哪为止。"
    "AI 给的初版把 loadTodos / saveTodos 一起收进了 Hook，理由是「既然都封装了，持久化也顺手收进来」。"
)
label("2. 我做了（我自己完成了什么）")
para_indent(
    "第一，把持久化从 Hook 里拿出去。理由不是洁癖：如果 Hook 内部写 saveTodos，ArchivePage 一加任务就会覆盖"
    "TodoPage 的数据；如果内部写 loadTodos，ArchivePage 会直接显示 TodoPage 的任务，看起来像「共享」，"
    "任务 1 要验证的「状态独立」当场就验不出来。所以初始值做成参数 useTodos(initialTodos)："
    "TodoPage 传 loadTodos（惰性，只执行一次），ArchivePage 不传，纯内存。"
    "第二，确认 useState 的惰性初始化可以直接接函数——useState<Todo[]>(loadTodos) 只在首次挂载时调一次，"
    "不需要再套一层 Effect 去读盘。"
    "第三，沿用原有的 Todo 类型、Date.now() 的 ID 约定，以及三个业务组件不动；ArchivePage 直接复用了"
    "TodoForm 与 TodoList，说明这套组件本身是可复用的。"
    "第四，给 TodoPage 加了「全部 / 未完成 / 已完成」三个过滤按钮——不是为了加功能，是任务 2 的 useMemo"
    "需要一个真实的过滤对象，否则缓存一个恒定不变的数组毫无意义。"
)

h2("3. 核心代码片段")
cond("① useTodos（含 useState 与三个操作函数）：tsx")
code([
    "// src/hooks/useTodos.ts",
    "export interface UseTodosApi {",
    "  todos: Todo[];",
    "  addTodo: (text: string) => void;",
    "  toggleTodo: (id: number) => void;",
    "  removeTodo: (id: number) => void;",
    "}",
    "",
    "export function useTodos(",
    "  initialTodos: Todo[] | (() => Todo[]) = [],",
    "): UseTodosApi {",
    "  const [todos, setTodos] = useState<Todo[]>(initialTodos);",
    "",
    "  // 依赖 [] 是安全的：三个函数只用 prev 与稳定的 setTodos，",
    "  // 不读闭包里的 todos；页面拿不到 setTodos，只能在这里稳住引用。",
    "  const addTodo = useCallback((text: string) => {",
    "    setTodos((prev) => [",
    "      ...prev, { id: Date.now(), text, completed: false },",
    "    ]);",
    "  }, []);",
    "",
    "  const toggleTodo = useCallback((id: number) => {",
    "    setTodos((prev) => prev.map((todo) =>",
    "      todo.id === id ? { ...todo, completed: !todo.completed } : todo,",
    "    ));",
    "  }, []);",
    "",
    "  const removeTodo = useCallback((id: number) => {",
    "    setTodos((prev) => prev.filter((todo) => todo.id !== id));",
    "  }, []);",
    "",
    "  return { todos, addTodo, toggleTodo, removeTodo };",
    "}",
])
cond("② 两个页面分别调用 useTodos：tsx")
code([
    "// TodoPage：初始值传 loadTodos，惰性读盘只执行一次；存盘留在页面",
    "const { todos, addTodo, toggleTodo, removeTodo } = useTodos(loadTodos);",
    "const [text, setText] = useState('');",
    "useEffect(() => {",
    "  saveTodos(todos);",
    "}, [todos]);",
    "",
    "// ArchivePage：不传初始值，纯内存，既不读盘也不写盘",
    "const { todos, addTodo, toggleTodo, removeTodo } = useTodos();",
    "const [text, setText] = useState('');",
    "",
    "// 两页渲染同一套组件，只有数据来源不同",
    "<TodoForm value={text} onChange={setText} onSubmit={handleSubmit} />",
    "<TodoList todos={todos} onToggle={toggleTodo} onDelete={removeTodo} />",
])

h2("4. 运行截图")
picture("w14-todos-back.png", "图 1  TodoPage 两条任务A；此帧摄于 ArchivePage 加过任务B 之后，仍无任务B")
picture("w14-archive.png", "图 2  ArchivePage 只有自己加的「任务B」：任务A 一条都没有出现，页脚「共 1 条」")
body(
    "选做项也做了：DraftPage 作为第三个调用点，代码同样只有一行 useTodos()。图 3 是它加完「任务C」的样子——"
    "此时 TodoPage 里躺着任务A、ArchivePage 加过任务B，这一页仍是干净的第三份数据，页脚「共 1 条」只数它自己的。"
    "三份状态分别挂在三个组件位置的 Hook 记录上，谁都不认识谁。"
)
picture("w14-draft.png", "图 3  DraftPage（第三个调用点）只有自己的「任务C」，页脚「共 1 条 · 已写完 0 条」")

h2("5. 踩的坑（选填）")
label("坑一：Hook 里一旦掺进持久化，「状态独立」就验不出来了。")
para_indent(
    "最初想让 useTodos 顺手把 localStorage 也管了，写起来少两行。但这样一来 ArchivePage 加载时会读到"
    "TodoPage 的数据，两页看起来「共享」了——那不是 Hook 的功劳，是读盘读到了同一份数据。"
    "把持久化留在页面之后，ArchivePage 的 todos 才是真的从空数组开始，独立性才可验证。"
)
label("坑二：把 TodoForm 改成受控后，所有调用点都得跟着改。")
para_indent(
    "W13 的 TodoForm 是 onAdd 一个 Prop、text 在内部。改成 value / onChange / onSubmit 之后，"
    "TodoPage、ArchivePage、DraftPage 三个调用点都必须传齐三个 Prop，少一个 tsc 直接报 props 不匹配。"
    "这是「沿用已有 Props」这条约束的真实代价：共用组件的接口一改，所有调用方都要一起动，"
    "调用点越多改得越多——这也正是「复用逻辑」与「复用组件」各自的成本。"
    "代价可以接受，因为它换来的是任务 2 要观察的现象：输入状态回到页面层之后，打字才会牵动整个页面。"
)
label("坑三（设计取舍，不是缺陷）：ArchivePage 刷新就清空。")
para_indent(
    "这一条反过来是最好的证据：同一套增删改逻辑，换个页面就没有持久化，说明「刷新后数据还在」"
    "靠的是页面的 useEffect 加 localStorage，而不是 useTodos。Hook 只管逻辑，数据从哪来、到哪去由页面决定。"
)

# ================= 任务2 =================
h1("二、任务 2：重渲染观察与性能优化")
body(
    "任务要求：TodoItem 加 console.log 后输入文字观察重渲染；再用 React.memo、useCallback、useMemo 优化。"
    "useCallback 须放在 useTodos 内部（页面拿不到 setTodos），依赖数组不可随意省略；简单计算不必缓存。"
    "先观察、再测量、后优化。"
)

h2("1. 优化前后的渲染日志与观察")
body(
    "先让现象出现。W13 的 text 状态在 TodoForm 内部，打字只会重渲染表单自己，TodoList 与 TodoItem "
    "一次都不会执行——PPT 描述的现象在当前代码里根本不会发生。所以第一步是把 text 提到 TodoPage，"
    "TodoForm 改成受控。这一步不产生任何性能收益，它只是让问题先能被看见。"
)
body(
    "观察方式：把三处日志统一走 src/devLog.ts 的 traceRender（一个开关控制，不散落 console.log），"
    "然后用 Playwright 在任务输入框里逐字敲 5 个键（每键间隔 60ms），统计各类日志的行数。"
    "为了分清三项优化各自的贡献，我把它拆成四组分别构建、分别测量（优化前的三个文件留档在 experiments/baseline/）："
)
label("优化前，控制台原文（此处贴前两个键，实际共 25 行 = 5 个键 × 5 行）：")
code(
    [
        "[render] TodoPage todos=3 text=1",
        "[render] TodoList count=3",
        "[render] TodoItem 1796712552638 任务一",
        "[render] TodoItem 1796712552675 任务二",
        "[render] TodoItem 1796712552722 任务三",
        "[render] TodoPage todos=3 text=2",
        "[render] TodoList count=3",
        "[render] TodoItem 1796712552638 任务一",
        "[render] TodoItem 1796712552675 任务二",
        "[render] TodoItem 1796712552722 任务三",
    ]
)
label("优化后，控制台原文（全部 10 行 = 5 个键 × 2 行，TodoItem 一次都没执行）：")
code(
    [
        "[render] TodoPage todos=3 text=1",
        "[render] TodoList count=3",
        "[render] TodoPage todos=3 text=2",
        "[render] TodoList count=3",
        "[render] TodoPage todos=3 text=3",
        "[render] TodoList count=3",
        "[render] TodoPage todos=3 text=4",
        "[render] TodoList count=3",
        "[render] TodoPage todos=3 text=5",
        "[render] TodoList count=3",
    ]
)
make_table(
    ["配置", "TodoPage", "TodoList", "TodoItem", "日志总行"],
    [
        ["基准：三项都没加", "5", "5", "15", "25"],
        ["只加 React.memo", "5", "5", "15", "25"],
        ["memo + useCallback", "5", "5", "0", "10"],
        ["memo + useCallback + useMemo", "5", "5", "0", "10"],
    ],
    [2.15, 1.02, 1.02, 1.02, 1.02],
    "表 1  敲 5 个键（3 条任务）时各组件的渲染次数",
)
body(
    "两组对照是最有价值的部分：只加 memo 时 TodoItem 依然是 15 次，等于白加；补上 useCallback 之后立刻"
    "变成 0；再加 useMemo，数字一点没动。也就是说，这三项里真正起作用的是 memo 与 useCallback 的组合，"
    "useMemo 在这次测量里的贡献是 0。"
)
body(
    "耗时方面，四组依次是 799 / 834 / 804 / 774 ms，差值全落在噪声里——5 个键本身就有 5×60=300ms 的"
    "固定输入间隔，剩下的差异说明不了任何问题。所以从「输入手感」这一层看不出差别。"
)
label("再往下问一层：次数少了，提交时间少了没有？")
body(
    "不能只凭直觉。我在 TodoPage 外面套了一层 <Profiler id=\"TodoPage\" onRender={traceCommit}>，"
    "让 React 自己在每次提交后报告 actualDuration。第一次加完却发现生产构建下回调了 0 次——"
    "React 的生产版默认关闭 profiling，这组数据只能在开发模式采。"
)
body(
    "开发模式还有 StrictMode 的双次执行，同一个动作的渲染次数是生产构建的两倍（表 1 里的 15 次，在这里变成 30 次），"
    "两套数字不能混着看。同样的 3 条任务、同样敲 5 个键，Profiler 记录到的是："
)
code(
    [
        "优化前  5 次提交   合计 11.3 ms   单次最长 4.0 ms   平均 2.26 ms",
        "优化后  5 次提交   合计  4.9 ms   单次最长 1.6 ms   平均 0.98 ms",
    ],
    keep=True,
)
body(
    "提交耗时确实降了约 57%，方向和渲染次数一致。但绝对量级是毫秒：省下的 6 毫秒放在一次 800 ms 的输入过程里，"
    "用户感知不到。这正是 PPT 第 31 页那条判断——「次数多但每次耗时很短」属于收益有限："
    "能把 TodoItem 的 15 次执行砍成 0 次，却砍不掉那 1 毫秒。要让它变成能感觉到的优化，"
    "前提是列表长到几十上百条。"
)

h2("2. 核心代码片段")
cond("① memo(TodoItem) 与 Hook 内的 useCallback：tsx")
code([
    "// src/components/TodoItem.tsx：memo 在组件层面比较 Props",
    "const TodoItem = memo(function TodoItem(",
    "  { todo, onToggle, onDelete }: TodoItemProps,",
    ") {",
    "  const { theme } = useTheme();",
    "  traceRender('TodoItem', `${todo.id} ${todo.text}`);",
    "  return (<li className={...} data-theme={theme}>...</li>);",
    "});",
    "",
    "// src/hooks/useTodos.ts：把函数引用稳住，memo 才有比较的意义",
    "const toggleTodo = useCallback((id: number) => {",
    "  setTodos((prev) => prev.map((todo) =>",
    "    todo.id === id ? { ...todo, completed: !todo.completed } : todo,",
    "  ));",
    "}, []);   // 只用 prev 与 setTodos，二者都稳定，所以是 []",
])
cond("② useMemo 缓存过滤结果：tsx")
code([
    "// src/pages/TodoPage.tsx",
    "const visibleTodos: Todo[] = useMemo(() => {",
    "  if (filter === 'active') return todos.filter((t) => !t.completed);",
    "  if (filter === 'done') return todos.filter((t) => t.completed);",
    "  return todos;",
    "}, [todos, filter]);",
    "",
    "// 未完成条数是简单计算，不缓存：为它加 useMemo 只会多一层依赖要维护",
    "const remaining = todos.filter((todo) => !todo.completed).length;",
])
body(
    "优化不能改行为。这一段 useMemo 换掉的是「每次渲染都重新过滤」，换不掉过滤结果本身，"
    "所以单独留一张图核对：选中「已完成」时列表里只剩被勾选的那一条，与选中态一致。"
)
picture("w14-filter-done.png", "图 4  useMemo 的过滤结果：选中「已完成」只剩勾选的那条，与选中态一致")

h2("3. 优化判断")
label("① 重渲染次数是否减少？")
para_indent(
    "减少了，但只在 TodoItem 这一层：3 条任务 × 5 个键，从 15 次降到 0 次，渲染日志总行数从 25 行降到 10 行。"
    "TodoPage 与 TodoList 各自还是 5 次，一次没少——页面本身必须跟着 text 变化重渲染，这是对的；"
    "TodoList 我也故意没加 memo，它只做一次 map，省下来的是 3 次函数调用，而给它加 memo 会把"
    "「Props 必须保持稳定」变成一条隐性契约，收益小于维护成本。"
)
label("② 是否一定有性能收益？")
para_indent(
    "不一定，而且这次的收益是「可测但不一定有感」。渲染次数减少是框架内部少做了工作，"
    "打字耗时四组都是 0.8 秒上下、差异在噪声内，所以不能声称交互变快了。真正需要它的场景是："
    "任务条数上去（比如 50 条以上）、或 TodoItem 里塞进了更重的渲染，这时省下的 15 次才会变成可感知的差别。"
    "按 PPT 的原则，这属于「先测量、再优化」，而测量结果恰好说明：这次优化是正确但收益有限的。"
)
label("③ memo 与 useCallback / useMemo 各自比较或缓存什么？")
para_indent(
    "React.memo 比较的是 Props：默认对每个属性做 Object.is，全部相同才跳过这次由父组件引起的渲染。"
    "useCallback 缓存的是函数引用：依赖数组没变就返回上一次那个函数，不重新创建；它不阻止函数被写出来，"
    "只决定返回旧引用还是新函数。useMemo 缓存的是计算结果：依赖没变就复用上次算出来的值，省掉重算。"
)
label("④ memo 为什么不是 Hook？")
para_indent(
    "因为它不参与 Hook 链。Hook 必须在函数组件体内按固定顺序调用，React 靠调用顺序把每次执行关联到对应的"
    "Hook 记录；而 React.memo 是组件包装，作用在组件外侧，决定「这个组件要不要因为父组件更新而重新执行」，"
    "既不占 Hook 槽位，也不依赖调用顺序，换个位置写、包在别的组件外面都一样。"
    "换个说法：memo 管的是组件级的更新决策，useCallback / useMemo 管的是组件内部的值复用，前者不在后者那套记录里。"
)
label("⑤ 一条比课本结论更硬的实测：没有 useCallback，memo 等于没加。")
para_indent(
    "表 1 第二行就是证据：只加 memo，TodoItem 还是 15 次。因为页面每次渲染都会重新创建"
    "toggleTodo / removeTodo，传给每个 TodoItem 的函数引用每次都是新的，Object.is 判定 Props 变了，"
    "memo 的跳过条件永远不成立。所以「加了 memo 就快了」是错的，它的前提是 Props 引用稳定。"
    "顺带说明 useMemo 在这里为什么贡献 0：memo 能不能跳过，看的是 todo、onToggle、onDelete 三个 Props，"
    "而 visibleTodos 这个数组是传给 TodoList 的，TodoList 又没 memo，所以缓存它改变不了任何渲染决定。"
)

h2("4. 踩的坑（选填）")
label("坑一：传新对象让 memo 失效，我用「去掉 useCallback」复现了同样的失效。")
para_indent(
    "PPT 提到的写法是 <TodoItem todo={{ ...todo }} />，每次渲染都是新对象，Object.is 一定为 false。"
    "我没有这么写，但用等价的方式验证了一次：把 useCallback 撤掉、只留 memo，渲染次数回到 15。"
    "结论是一样的——memo 的生死线不在 memo 自己身上，在 Props 的引用上。"
)
label("坑二：依赖数组写 [] 的前提，是函数体里不读闭包变量。")
para_indent(
    "三个操作函数能用 []，是因为它们只拿到 prev 和稳定的 setTodos；一旦写成 setTodos(todos.filter(...))"
    "去读闭包里的 todos，依赖就必须补上 todos，否则拿到的是首次渲染的旧值，删错任务都不报错。"
    "「依赖越短越好」是错的，正确的说法是「依赖要包含函数体里用到的所有响应式值」。"
)
label("坑三：测量脚本自己也会错。")
para_indent(
    "第一版验证脚本先点了「已完成」过滤、再去勾选任务，结果列表是空的，locator 直接超时 30 秒。"
    "这不是应用的问题，是我把操作顺序写反了。测量本身也是代码，同样要按「先看状态、再操作」来写。"
)

# ================= 任务3 =================
h1("三、任务 3：AI 方案比较与架构审查")
body(
    "任务要求：两页分别调用 useTodos，若要共享同一份 Todo 数据，是否只需调用同一个 Hook？"
    "先独立判断再向 AI 提问；比较方案 A（各页独立）与方案 B（状态提升 / Context 共享），结合 useState 机制解释，"
    "不改代码、不默认复杂架构更好。本周不要求完成 Context 改造。"
)
body("上下文代码（发给 AI 的原始代码）：")
code([
    "// TodoPage",
    "const { todos, addTodo, toggleTodo, removeTodo } = useTodos([...]);",
    "// ArchivePage",
    "const { todos, addTodo, toggleTodo, removeTodo } = useTodos([...]);",
])

h2("1. 我的独立判断与 Prompt（提问约束）")
body(
    "提问之前的判断：不会共享。每一次调用 useTodos 都是一次新的 useState 调用，而 useState 的状态挂在"
    "调用它的那个组件位置的运行时记录上——两个页面是两个位置，就是两份记录。Hook 名字相同只说明"
    "复用的是同一段函数定义，不是同一份数据。要让两页读到同一份数据，得让它们连到同一个状态来源："
    "提到共同父组件用 Props 传，或者放进 Context Provider，或者用外部 store。"
    "我的预判还有一条：本项目的 ArchivePage 恰恰需要独立（任务 1 刚验证过），所以不该共享。"
)
body("发给 AI 的 Prompt 原文：")
quote([
    "请审查我这个 React + TypeScript Todo 项目的状态归属方案。",
    "TodoPage 与 ArchivePage 都调用 useTodos()，但两页管的是不同数据。",
    "",
    "请回答：",
    "1. 两次调用 useTodos 会自动共享同一份 Todo 状态吗？为什么？",
    "2. 方案 A（各页独立，各自 useState）与方案 B（状态提升 / Context 共享）",
    "   分别适合什么业务场景？",
    "3. 我这个项目现在该选哪个？以后要做「把待办移进归档」时又该选哪个？",
    "",
    "约束：不要改代码，先给分析。请明确区分「逻辑复用」与「状态共享」这两件事，",
    "并说明如果选方案 B，状态应该放在哪一层、改动会波及哪些文件。",
])

h2("2. AI 的建议（核心结论摘录）")
body("AI 回复的原文片段（未改写）：")
quote([
    "1. 不会自动共享。useTodos 只是一个普通函数，每次调用都执行一次新的",
    "useState，状态分别挂到各自组件的 Hook 记录上。复用的是一个函数定义，",
    "不是一份数据。名字里带 use 不代表它会共享。",
    "",
    "2. 方案 A 适合数据集互相独立的场景，比如待办列表和归档列表本来就是",
    "两批任务；方案 B 适合同一批数据要在多个视图出现，或者跨层级、跨路由",
    "需要保持一致（登录态、主题这类）。判断标准是「谁在读写同一份数据」，",
    "不是「有几个页面调用同一个 Hook」。",
    "",
    "3. 现在这个项目选 A 是对的，因为 ArchivePage 是演示页，需要独立。",
    "但如果以后真做「把待办移进归档」，那实质上就是同一份数据的两个视图，",
    "应该改成 B。最省事的做法是把 useState 从 useTodos 里挪到 Context Provider，",
    "useTodos 内部改成 useContext 读它，这样两个页面自动同步，页面代码几乎不用动。",
    "改动量比你想的小：一个 Provider 文件 + Hook 里换一行。",
])

h2("3. 审查报告")
label("① AI 是否把「逻辑复用」误认为「状态共享」？两次调用 useTodos 是否各自建立独立 State？")
para_indent(
    "结论部分它没有误判：明确说了不会自动共享，也点出「复用函数定义不是复用数据」，和我提问前的判断一致。"
    "两次调用确实各自建立独立 State——实测能对上：TodoPage 加了两条任务A 之后切到 /archive，列表是空的"
    "（图 5 就是这一刻），localStorage 里只有任务A 的两条；ArchivePage 加任务B 后 localStorage 没变，"
    "切回 /todos 也只有任务A。"
)
para_indent(
    "但它有一处没说到，而这处恰好是最容易踩的：它建议「把 useState 挪进 Provider、useTodos 内部改成 useContext」，"
    "等于把「共享与否」的开关做进了 Hook 内部。这样一来所有调用方都被无差别地绑到同一份状态上，"
    "任务 1 刚验证过的独立性直接失效，以后想要一个独立页（草稿、回收站）还得再拆一个 Hook。"
    "正确的切法是：状态来源放 Provider，然后写两个 Hook——useSharedTodos 读 Context、useLocalTodos 自持 state，"
    "让调用方自己选。共享是一种状态归属的决策，不该藏在复用层的实现里。这一点 AI 略过不提。"
)
label("② 方案 A 与方案 B 分别适用什么业务场景？AI 是否过度推荐 Context 或 Store、引入不必要的复杂度？")
para_indent(
    "方案 A：各页面管各自的数据集，页面之间不需要实时同步。比如待办、归档、草稿本来就是三批任务，"
    "一个页面的增删不该影响另一个页面。成本最低，状态归属最清楚，每个页面自己能完全解释自己的数据。"
)
para_indent(
    "方案 B：同一份数据要在多个视图出现，或者跨层级、跨路由要一致。比如一个任务既要在待办列表出现、"
    "又要在归档视图里出现；或者登录态、主题这类全应用共享的东西。它换来一致性，代价是状态归属从"
    "「页面自己的事」变成「应用的事」，Provider 的位置、value 的稳定性、谁负责写盘都要另外约定。"
)
para_indent(
    "AI 这次没有无条件推 Context——它给了一个触发条件（「以后真做归档流程」），这一点是对的。"
    "但它的默认倾向仍然偏 B，而且是用「改动量比你想的小」来降低采纳门槛，只算了一个 Provider 文件的行数，"
    "没算上「共享之后 ArchivePage 就不再独立」这个业务代价，也没提 Provider 必须放在 <Routes> 之外"
    "（W13 验过：放进去切页就会重挂载）。复杂度的账不能只按文件数算。"
)
label("③ AI 的建议里我认为不必要或有风险的一条（写出具体内容）：")
para_indent(
    "「最省事的做法是把 useState 从 useTodos 里挪到 Context Provider，useTodos 内部改成 useContext 读它，"
    "这样两个页面自动同步，页面代码几乎不用动。」"
)
para_indent(
    "风险有三层。第一，它会让任务 1 刚验证过的状态独立立刻失效，而 ArchivePage 的定位就是「最小演示页、纯内存、"
    "独立」；第二，「自动同步」是不可逆的设计，Hook 内部一旦读 Context，所有调用方都被绑上，"
    "以后再想要独立状态就得拆第二个 Hook，等于把今天的省事变成明天的返工；第三，「页面代码几乎不用动」是低估——"
    "Provider 的摆放位置（必须在 Routes 外）、value 要不要 useMemo 稳住、谁负责调 saveTodos，"
    "这三件事都要额外决定，都不在「一个 Provider 文件 + 换一行」里。"
)

h2("4. 动手验证（必填）")
body(
    "验证方式：Playwright 走完整流程，既看界面也读 localStorage，避免只看界面时把「恰好没刷新」当成独立。"
)
make_table(
    ["检查项", "实测结果", "判定"],
    [
        ["/todos 加两条任务A", "列表 2 条，localStorage 写入 2 条任务A", "通过"],
        ["切到 /archive", "列表为空，显示空状态文案，无任务A", "通过"],
        ["/archive 加任务B", "只有 1 条任务B，localStorage 仍是任务A 两条", "通过"],
        ["切回 /todos（B 之后）", "仍是任务A 两条，无任务B", "通过"],
        ["/archive 刷新", "0 条（纯内存，未接持久化）", "通过"],
        ["/todos 刷新", "2 条任务A 仍在", "通过"],
        ["切到 /draft", "列表为空，无任务A（第三份状态）", "通过"],
        ["/draft 加任务C", "只有 1 条任务C；localStorage 未写入，仍是任务A", "通过"],
        ["切回 /todos（C 之后）", "仍是任务A，无任务C", "通过"],
        ["过滤三档", "全部 2 / 未完成 1 / 已完成 1；删掉已完成那条后该视图为空", "通过"],
        ["运行时错误", "pageerror 与 console.error 合计 0 条", "通过"],
    ],
    [1.88, 3.52, 0.83],
    "表 2  状态独立与功能验证结果",
    keep=True,
)
picture(
    "w14-archive-empty.png",
    "图 5  TodoPage 已有两条任务A 时切到 ArchivePage：列表为空、页脚「共 0 条」",
)
body(
    "共享状态应该把状态来源调整到哪：放到两页最近的共同祖先。本项目里两个页面都是 <Routes> 下的兄弟节点，"
    "共同祖先是 App——所以要么在 App 里 useState 再用 Props 传下去（页面一多就会退化成层层转发），"
    "要么新建一个 TodosProvider 包在 <Routes> 外面（与 ThemeProvider 同层，切页不会重挂载），"
    "useTodos 拆成读 Context 的版本由需要共享的页面使用，ArchivePage 继续用它自己那份独立 state。"
)
body(
    "功能 / 性能 / 类型三项结果：功能见表 2，十一项全通过，运行时零错误；性能见表 1，"
    "打字引发的 TodoItem 渲染从 15 次降到 0 次；类型检查 npx tsc --noEmit 无任何输出、退出码 0，"
    "npm run build 通过，47 modules transformed、dist/assets/index-CcQTVE39.js 172.62 kB（gzip 56.74 kB）。"
)
label("终端原文（v14 目录下执行；只省掉了 transforming / rendering / computing 三行进度提示）：")
code(
    [
        "$ npx tsc --noEmit",
        "$ echo $?",
        "0                     ← 无任何输出，即零类型错误",
        "",
        "$ npm run build",
        "vite v5.4.21 building for production...",
        "✓ 47 modules transformed.",
        "dist/index.html                   0.72 kB │ gzip:  0.46 kB",
        "dist/assets/index-D7obPgs4.css    5.41 kB │ gzip:  1.50 kB",
        "dist/assets/index-CcQTVE39.js   172.62 kB │ gzip: 56.74 kB",
        "✓ built in 1.91s",
    ],
    keep=True,
)

h2("5. 我的处置：接受、修改还是拒绝？")
body(
    "拒绝它那条「改 Hook 内部读 Context」，接受它的两条结论（两次调用不共享、现在该选方案 A），"
    "并把「以后真做归档流程再上方案 B」记为条件触发的待办，本周不动。"
)
body(
    "理由是这件事要按代价算，不能按文件数算。顺着 AI 的写法，代码确实只多一个 Provider、Hook 里换一行，"
    "但换掉的是「ArchivePage 可以独立」这个已经验证过的性质；而本周的交付目标是「能判断」，"
    "不是「上一个更复杂的架构」。方案 B 并没有被否定，它缺的是一个真实的业务前提——等到「归档就是把待办的"
    "任务移过去」真的要做，那时两个视图确实读同一份数据，方案 B 才是对的答案。"
)
body(
    "实际落到代码里的只有一处：在 useTodos 顶部写明它只封装逻辑、不产生共享状态，初始数据由调用方决定。"
    "这行注释防的是下一个读代码的人按 AI 那句话去改——把共享做进 Hook 里，比写在 Provider 里更难回头。"
)

# ================= 总结 =================
h1("四、一句话总结")
body("本周从「能复用」走到「会判断」，你在逻辑复用、性能优化和架构决策上最大的收获是什么？")
body(
    "复用的是一个函数，不是一份数据：Hook 把增删改的规则收成一份，但状态归谁所有，仍然由 useState 放在哪个"
    "组件位置决定；同理，memo 省下的是渲染次数而不是用户感知——这两件事都得落到能测的数字上才算数，"
    "而判断一个建议该不该采纳，先看它动的是代码量还是状态归属。"
)

doc.save(OUT)
print("saved:", OUT)
