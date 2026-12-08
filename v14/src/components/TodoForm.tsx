interface TodoFormProps {
  value: string;
  onChange: (value: string) => void;
  onSubmit: () => void;
}

/**
 * 受控输入框：text 状态由页面持有。
 * W13 时 text 在表单内部，打字只重渲染表单自己；本周要观察列表是否跟着渲染，
 * 状态就得回到页面层，表单只负责把输入事件抛出去。
 */
function TodoForm({ value, onChange, onSubmit }: TodoFormProps) {
  function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    onSubmit();
  }

  return (
    <form className="todo-form" onSubmit={handleSubmit}>
      <input
        className="todo-input"
        value={value}
        onChange={(event) => onChange(event.target.value)}
        placeholder="输入任务后回车"
        aria-label="新任务"
      />
      <button type="submit" className="btn-add">
        添加
      </button>
    </form>
  );
}

export default TodoForm;
