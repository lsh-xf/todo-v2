import { useState } from 'react';
import TodoForm from '../components/TodoForm';
import TodoList from '../components/TodoList';
import { traceRender } from '../devLog';
import { useTodos } from '../hooks/useTodos';

/**
 * 最小演示页：只验证「同一套增删改逻辑能否被第二个页面复用、且状态互不相通」。
 * 纯内存，不读也不写 localStorage，也不做真正的归档流程（不做「从待办移入归档」）。
 */
function ArchivePage() {
  const { todos, addTodo, toggleTodo, removeTodo } = useTodos();
  const [text, setText] = useState('');

  traceRender('ArchivePage', `todos=${todos.length}`);

  function handleSubmit() {
    const trimmed = text.trim();
    if (trimmed === '') return;
    addTodo(trimmed);
    setText('');
  }

  const archived = todos.filter((todo) => todo.completed).length;

  return (
    <main className="app">
      <header className="app-header">
        <div>
          <h1>归档（最小演示页）</h1>
          <p className="subtitle">纯内存 · 不做归档流程 · 与待办清单状态独立</p>
        </div>
      </header>

      <p className="page-note">
        本页和待办清单调用的是同一个 useTodos，但各自 useState 独立。在这里加的任务不会出现在
        /todos，反之亦然；刷新页面后本页数据清空，因为这里没有接持久化。
      </p>

      <TodoForm value={text} onChange={setText} onSubmit={handleSubmit} />
      <TodoList todos={todos} onToggle={toggleTodo} onDelete={removeTodo} />

      <footer className="app-footer">
        共 {todos.length} 条 · 已完成 {archived} 条
      </footer>
    </main>
  );
}

export default ArchivePage;
