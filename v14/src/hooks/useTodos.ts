import { useCallback, useState } from 'react';
import type { Todo } from '../types';

export interface UseTodosApi {
  todos: Todo[];
  addTodo: (text: string) => void;
  toggleTodo: (id: number) => void;
  removeTodo: (id: number) => void;
}

/**
 * 只封装增删改的状态逻辑，不负责持久化：
 * 初始数据由调用方决定（TodoPage 传 loadTodos 惰性读盘，ArchivePage 传空数组），
 * 存盘也由页面自己用 useEffect 做。Hook 管逻辑，页面管数据从哪来、到哪去。
 */
export function useTodos(initialTodos: Todo[] | (() => Todo[]) = []): UseTodosApi {
  const [todos, setTodos] = useState<Todo[]>(initialTodos);

  // 依赖写 [] 是安全的：三个函数只用函数式更新拿到的 prev 和稳定的 setTodos，
  // 不读闭包里的 todos；页面拿不到 setTodos，所以只能在这里把它们稳住。
  const addTodo = useCallback((text: string) => {
    setTodos((prev) => [...prev, { id: Date.now(), text, completed: false }]);
  }, []);

  const toggleTodo = useCallback((id: number) => {
    setTodos((prev) =>
      prev.map((todo) => (todo.id === id ? { ...todo, completed: !todo.completed } : todo)),
    );
  }, []);

  const removeTodo = useCallback((id: number) => {
    setTodos((prev) => prev.filter((todo) => todo.id !== id));
  }, []);

  return { todos, addTodo, toggleTodo, removeTodo };
}
