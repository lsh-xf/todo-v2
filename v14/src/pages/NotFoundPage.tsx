import { Link, useLocation } from 'react-router-dom';

function NotFoundPage() {
  const location = useLocation();

  return (
    <main className="app">
      <div className="notfound">
        <p className="notfound-code">404</p>
        <h1>页面不存在</h1>
        <p className="notfound-path">
          没有匹配到路径 <code>{location.pathname}</code>
        </p>
        <div className="actions actions-center">
          <Link className="btn-primary" to="/">
            回到首页
          </Link>
          <Link className="btn-ghost" to="/todos">
            去待办清单
          </Link>
        </div>
      </div>
    </main>
  );
}

export default NotFoundPage;
