/**
 * 本周性能观察用的渲染日志开关。
 * 只影响控制台输出，不参与任何业务逻辑；测量结束后改成 false 即可全部关闭。
 */
const TRACE_RENDER = true;

export function traceRender(label: string, detail?: string): void {
  if (!TRACE_RENDER) return;
  console.log(detail ? `[render] ${label} ${detail}` : `[render] ${label}`);
}
