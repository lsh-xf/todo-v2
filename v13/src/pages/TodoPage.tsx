import { useEffect, useState } from 'react';
import TodoForm from '../components/TodoForm';
import TodoList from '../components/TodoList';
import { loadTodos, saveTodos } from '../storage';
import type { Todo } from '../types';

/**
 * 从 W12 的 TodoApp 整体搬过来，业务组件与持久化逻辑一行没改。
 * 路由切换会卸载本组件：useState 重置、useEffect 重跑，数据靠 localStorage 恢复。
 */
function TodoPage() {
  const [todos, setTodos] = useState<Todo[]>(loadTodos);

  useEffect(() => {
    saveTodos(todos);
  }, [todos]);

  function addTodo(text: string) {
    setTodos((prev) => [...prev, { id: Date.now(), text, completed: false }]);
  }

  function toggleTodo(id: number) {
    setTodos((prev) =>
      prev.map((todo) => (todo.id === id ? { ...todo, completed: !todo.completed } : todo)),
    );
  }

  function deleteTodo(id: number) {
    setTodos((prev) => prev.filter((todo) => todo.id !== id));
  }

  const remaining = todos.filter((todo) => !todo.completed).length;

  return (
    <main className="app">
      <header className="app-header">
        <div>
          <h1>待办清单</h1>
          <p className="subtitle">Context 主题切换 + 单 Effect 持久化</p>
        </div>
      </header>

      <TodoForm onAdd={addTodo} />
      <TodoList todos={todos} onToggle={toggleTodo} onDelete={deleteTodo} />

      <footer className="app-footer">
        共 {todos.length} 条 · 未完成 {remaining} 条
      </footer>
    </main>
  );
}

export default TodoPage;
