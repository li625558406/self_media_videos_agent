export default function ProgressBar({ task, progress, message }: { task?: string; progress?: number; message?: string }) {
  const p = progress ?? 0
  const isError = message?.startsWith('错误')

  return (
    <div className="bg-white rounded-lg shadow p-4">
      <div className="flex justify-between items-center mb-2">
        <span className="text-sm font-medium">{task ? `[${task}]` : ''} {message}</span>
        <span className="text-xs text-gray-400">{p}%</span>
      </div>
      <div className="w-full bg-gray-200 rounded-full h-2">
        <div
          className={`h-2 rounded-full transition-all duration-500 ${isError ? 'bg-red-500' : 'bg-blue-500'}`}
          style={{ width: `${p}%` }}
        />
      </div>
    </div>
  )
}
