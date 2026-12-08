/**
 * 本周性能观察用的两个开关。只影响控制台输出与内存里的记录，不参与任何业务逻辑；
 * 测量结束后改成 false 即可全部关闭。
 */

/** 组件函数每执行一次，打一行 [render] 日志。 */
const TRACE_RENDER = true;

/** 每次提交结束后，记一条 React 自己测得的耗时（来自 <Profiler onRender>）。 */
const TRACE_COMMIT = true;

export interface CommitRecord {
  id: string;
  phase: string;
  /** 本次提交实际耗在渲染上的时间（毫秒），React Profiler 测得 */
  actualDuration: number;
  /** 若不做 memo 这类复用，本次提交预计要花的时间（毫秒） */
  baseDuration: number;
}

export const commitLog: CommitRecord[] = [];

export function traceRender(label: string, detail?: string): void {
  if (!TRACE_RENDER) return;
  console.log(detail ? `[render] ${label} ${detail}` : `[render] ${label}`);
}

/**
 * 给 <Profiler onRender> 用。React 在每次提交后回调，这里只记录，
 * 供测量脚本读 window.__commits；不改变渲染结果。
 */
export function traceCommit(
  id: string,
  phase: string,
  actualDuration: number,
  baseDuration: number,
): void {
  if (!TRACE_COMMIT) return;
  commitLog.push({ id, phase, actualDuration, baseDuration });
  if (commitLog.length > 200) commitLog.shift();
  (window as unknown as { __commits?: CommitRecord[] }).__commits = commitLog;
}
