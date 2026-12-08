import { BrowserRouter, Route, Routes } from 'react-router-dom';
import NavBar from './components/NavBar';
import { ThemeProvider } from './context/ThemeContext';
import ArchivePage from './pages/ArchivePage';
import DraftPage from './pages/DraftPage';
import HomePage from './pages/HomePage';
import NotFoundPage from './pages/NotFoundPage';
import TodoPage from './pages/TodoPage';

function App() {
  return (
    // 主题能跨页保持，靠的是 ThemeProvider 在 <Routes> 之外、不会被路由切换卸载；
    // 它和 BrowserRouter 谁在外层并无影响（对调实测主题照样保持）。
    // 反过来，若把 Provider 写进某个页面里，切页就会连带重挂载，主题掉回 light。
    <ThemeProvider>
      <BrowserRouter>
        <NavBar />
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/todos" element={<TodoPage />} />
          <Route path="/archive" element={<ArchivePage />} />
          <Route path="/draft" element={<DraftPage />} />
          <Route path="*" element={<NotFoundPage />} />
        </Routes>
      </BrowserRouter>
    </ThemeProvider>
  );
}

export default App;
