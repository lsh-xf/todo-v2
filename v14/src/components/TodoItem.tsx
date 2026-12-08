import { memo } from 'react';
import { useTheme } from '../context/ThemeContext';
import { traceRender } from '../devLog';
import type { Todo } from '../types';

interface TodoItemProps {
  todo: Todo;
  onToggle: (id: number) => void;
  onDelete: (id: number) => void;
}

/**
 * memo 在组件层面比较前后 Props（默认逐属性 Object.is）：
 * todo 引用、onToggle、onDelete 三个都不变就跳过这次由父组件引起的渲染。
 * 注意它不是 Hook，不进 Hook 链，也挡不住自身 State 或 Context 的变化。
 */
const TodoItem = memo(function TodoItem({ todo, onToggle, onDelete }: TodoItemProps) {
  const { theme } = useTheme();
  traceRender('TodoItem', `${todo.id} ${todo.text}`);

  return (
    <li className={`todo-item${todo.completed ? ' is-done' : ''}`} data-theme={theme}>
      <label className="todo-label">
        <input
          type="checkbox"
          checked={todo.completed}
          onChange={() => onToggle(todo.id)}
          aria-label={`标记 ${todo.text}`}
        />
        <span className="todo-text">{todo.text}</span>
      </label>
      <button className="btn-delete" onClick={() => onDelete(todo.id)}>
        删除
      </button>
    </li>
  );
});

export default TodoItem;
