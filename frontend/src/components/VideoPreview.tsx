import { useRef } from 'react'
import { api } from '../api/client'

function storageUrl(filePath: string) {
  return '/storage' + filePath.replace('/app/storage', '')
}

export default function VideoPreview({ videos, projectId }: { videos: any[]; projectId: string }) {
  const fileRef = useRef<HTMLInputElement>(null)
  const uploadVideo = videos.find(v => v.video_type === 'upload')
  const outputVideo = videos.find(v => v.video_type === 'output')

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    await api.uploadVideo(projectId, file)
    window.location.reload()
  }

  return (
    <div className="bg-white rounded-lg shadow p-4">
      <h3 className="font-medium text-sm mb-3">视频预览</h3>

      {outputVideo ? (
        <div className="space-y-2">
          <p className="text-xs text-green-600 font-medium">成品视频</p>
          <video src={storageUrl(outputVideo.file_path)} controls className="w-full rounded" />
        </div>
      ) : uploadVideo ? (
        <div className="space-y-2">
          <p className="text-xs text-gray-500">已上传视频</p>
          <video src={storageUrl(uploadVideo.file_path)} controls className="w-full rounded" />
        </div>
      ) : (
        <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center">
          <p className="text-sm text-gray-400 mb-2">上传你的视频</p>
          <p className="text-xs text-gray-300 mb-4">1-2 分钟，无需说话</p>
          <button
            onClick={() => fileRef.current?.click()}
            className="bg-blue-600 text-white px-4 py-2 rounded text-sm"
          >
            选择视频
          </button>
          <input ref={fileRef} type="file" accept="video/mp4,video/mov,video/avi,video/webm" onChange={handleUpload} className="hidden" />
        </div>
      )}
    </div>
  )
}
