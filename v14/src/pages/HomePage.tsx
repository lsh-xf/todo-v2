import { Link } from 'react-router-dom';

const ROUTES = [
  { path: '/', page: 'HomePage', desc: '当前页面' },
  { path: '/todos', page: 'TodoPage', desc: '待办清单，接持久化' },
  { path: '/archive', page: 'ArchivePage', desc: '归档演示页，纯内存' },
  { path: '/draft', page: 'DraftPage', desc: '草稿演示页，第三个调用点' },
  { path: '*', page: 'NotFoundPage', desc: '兜底路由' },
];

function HomePage() {
  return (
    <main className="app">
      <header className="app-header">
        <div>
          <h1>Todo · V4.0</h1>
          <p className="subtitle">自定义 Hook 复用 · 渲染优化 · 正式版本</p>
        </div>
      </header>

      <p className="home-lead">
        在 V4.0 RC 上把增删改逻辑收进 useTodos：两个页面复用同一套规则，但各自持有独立状态；
        优化按渲染次数判断，不按感觉判断。
      </p>

      <ul className="route-list">
        {ROUTES.map((route) => (
          <li key={route.path}>
            <code className="route-code">{route.path}</code>
            <span className="route-page">{route.page}</span>
            <span className="route-desc">{route.desc}</span>
          </li>
        ))}
      </ul>

      <div className="actions">
        <Link className="btn-primary" to="/todos">
          进入待办清单
        </Link>
        <Link className="btn-ghost" to="/archive">
          进入归档演示页
        </Link>
        <Link className="btn-ghost" to="/draft">
          进入草稿演示页
        </Link>
        <Link className="btn-ghost" to="/no-such-page">
          测试兜底路由
        </Link>
      </div>
    </main>
  );
}

export default HomePage;
