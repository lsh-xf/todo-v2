import { useState } from 'react';
import TodoForm from '../components/TodoForm';
import TodoList from '../components/TodoList';
import { traceRender } from '../devLog';
import { useTodos } from '../hooks/useTodos';

/**
 * 第三个调用点（模板里标注为选做）：和 ArchivePage 一样是纯内存演示页，
 * 不做草稿发布流程，只用来证明「同一套增删改逻辑可以被第三个页面复用，
 * 而三份状态依旧各归各的」。
 */
function DraftPage() {
  const { todos, addTodo, toggleTodo, removeTodo } = useTodos();
  const [text, setText] = useState('');

  traceRender('DraftPage', `todos=${todos.length}`);

  function handleSubmit() {
    const trimmed = text.trim();
    if (trimmed === '') return;
    addTodo(trimmed);
    setText('');
  }

  const done = todos.filter((todo) => todo.completed).length;

  return (
    <main className="app">
      <header className="app-header">
        <div>
          <h1>草稿（第三个调用点）</h1>
          <p className="subtitle">纯内存 · 不做发布流程 · 与另外两页互不相通</p>
        </div>
      </header>

      <p className="page-note">
        这一页是选做项：代码只有一行 useTodos()，规则与前两页完全相同，但数据是第三份。
        在三个页面里各加一条任务再互相切换，谁也不会看到别人的数据——复用的是一个函数，不是一份数据。
      </p>

      <TodoForm value={text} onChange={setText} onSubmit={handleSubmit} />
      <TodoList todos={todos} onToggle={toggleTodo} onDelete={removeTodo} />

      <footer className="app-footer">
        共 {todos.length} 条 · 已写完 {done} 条
      </footer>
    </main>
  );
}

export default DraftPage;
