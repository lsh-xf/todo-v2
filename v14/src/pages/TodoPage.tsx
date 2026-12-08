import { useEffect, useMemo, useState } from 'react';
import TodoForm from '../components/TodoForm';
import TodoList from '../components/TodoList';
import { traceRender } from '../devLog';
import { useTodos } from '../hooks/useTodos';
import { loadTodos, saveTodos } from '../storage';
import type { Todo } from '../types';

type Filter = 'all' | 'active' | 'done';

const FILTER_LABELS: Array<{ key: Filter; label: string }> = [
  { key: 'all', label: '全部' },
  { key: 'active', label: '未完成' },
  { key: 'done', label: '已完成' },
];

function TodoPage() {
  const { todos, addTodo, toggleTodo, removeTodo } = useTodos(loadTodos);
  const [text, setText] = useState('');
  const [filter, setFilter] = useState<Filter>('all');

  traceRender('TodoPage', `todos=${todos.length} text=${text.length}`);

  useEffect(() => {
    saveTodos(todos);
  }, [todos]);

  function handleSubmit() {
    const trimmed = text.trim();
    if (trimmed === '') return;
    addTodo(trimmed);
    setText('');
  }

  // 缓存过滤结果：打字时 todos 与 filter 都没变，直接复用上一次的数组，
  // 也让 TodoList 拿到的 todos 引用保持稳定。
  const visibleTodos: Todo[] = useMemo(() => {
    if (filter === 'active') return todos.filter((todo) => !todo.completed);
    if (filter === 'done') return todos.filter((todo) => todo.completed);
    return todos;
  }, [todos, filter]);

  // 未完成条数是简单计算，不缓存：为它加 useMemo 只会多一层依赖数组要维护。
  const remaining = todos.filter((todo) => !todo.completed).length;

  return (
    <main className="app">
      <header className="app-header">
        <div>
          <h1>待办清单</h1>
          <p className="subtitle">useTodos 复用增删改 · 单 Effect 持久化</p>
        </div>
      </header>

      <TodoForm value={text} onChange={setText} onSubmit={handleSubmit} />

      <div className="filter-bar">
        {FILTER_LABELS.map((item) => (
          <button
            key={item.key}
            className={`filter-btn${filter === item.key ? ' is-active' : ''}`}
            onClick={() => setFilter(item.key)}
          >
            {item.label}
          </button>
        ))}
      </div>

      <TodoList todos={visibleTodos} onToggle={toggleTodo} onDelete={removeTodo} />

      <footer className="app-footer">
        共 {todos.length} 条 · 未完成 {remaining} 条
      </footer>
    </main>
  );
}

export default TodoPage;
