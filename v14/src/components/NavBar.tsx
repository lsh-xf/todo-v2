import { NavLink } from 'react-router-dom';
import { useTheme } from '../context/ThemeContext';

interface NavClassArgs {
  isActive: boolean;
}

function navClass({ isActive }: NavClassArgs): string {
  return isActive ? 'nav-link nav-link-active' : 'nav-link';
}

function NavBar() {
  const { theme, toggleTheme } = useTheme();

  return (
    <nav className="nav">
      <span className="nav-brand">Todo</span>
      <div className="nav-links">
        {/* end: 让 "/" 只在首页高亮，否则所有路由都会命中它 */}
        <NavLink to="/" end className={navClass}>
          首页
        </NavLink>
        <NavLink to="/todos" className={navClass}>
          待办清单
        </NavLink>
        <NavLink to="/archive" className={navClass}>
          归档
        </NavLink>
        <NavLink to="/draft" className={navClass}>
          草稿
        </NavLink>
        <button className="btn-theme" onClick={toggleTheme}>
          {theme === 'light' ? '切换到深色' : '切换到浅色'}
        </button>
      </div>
    </nav>
  );
}

export default NavBar;
