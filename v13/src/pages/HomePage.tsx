import { Link } from 'react-router-dom';

const ROUTES = [
  { path: '/', page: 'HomePage', desc: '当前页面' },
  { path: '/todos', page: 'TodoPage', desc: '承载 W12 的 Todo 业务' },
  { path: '*', page: 'NotFoundPage', desc: '兜底路由' },
];

function HomePage() {
  return (
    <main className="app">
      <header className="app-header">
        <div>
          <h1>Todo · V4.0 RC</h1>
          <p className="subtitle">多页面路由 · 生产构建 · 候选版本</p>
        </div>
      </header>

      <p className="home-lead">
        在 W12 的 React + TypeScript 工程上接入 React Router，把单页面拆成三个页面。Todo 的业务组件与 localStorage 持久化逻辑保持不变，只是从 App.tsx 搬到了 /todos 路由下面。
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
        <Link className="btn-ghost" to="/no-such-page">
          测试兜底路由
        </Link>
      </div>
    </main>
  );
}

export default HomePage;
