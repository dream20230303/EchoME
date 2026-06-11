import type { Voice } from '../types';
import { api } from '../api/client';

interface Props {
  voices: Voice[];
  selectedId: string | null;
  onSelect: (id: string) => void;
  onClone: (id: string) => void;
  onDelete: (id: string) => void;
  loading: boolean;
}

export function VoiceList({ voices, selectedId, onSelect, onClone, onDelete, loading }: Props) {
  if (loading) {
    return (
      <div className="bg-white rounded-2xl shadow-sm border border-gray-200 p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">🗣️ 我的声音</h2>
        <p className="text-gray-400 text-sm">加载中...</p>
      </div>
    );
  }

  if (voices.length === 0) {
    return (
      <div className="bg-white rounded-2xl shadow-sm border border-gray-200 p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">🗣️ 我的声音</h2>
        <p className="text-gray-400 text-sm">还没有录制声音，请先在左侧录制</p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-gray-200 p-6">
      <h2 className="text-xl font-semibold text-gray-900 mb-4">🗣️ 我的声音</h2>
      <div className="space-y-3">
        {voices.map((voice) => (
          <div
            key={voice.id}
            onClick={() => onSelect(voice.id)}
            className={`p-4 rounded-xl border-2 cursor-pointer transition-colors ${
              selectedId === voice.id
                ? 'border-indigo-500 bg-indigo-50'
                : 'border-gray-200 hover:border-gray-300'
            }`}
          >
            <div className="flex items-center justify-between mb-2">
              <span className="font-medium text-gray-900">{voice.name}</span>
              <StatusBadge status={voice.clone_status} />
            </div>

            <div className="text-xs text-gray-400 mb-3">
              {voice.samples.length} 段录音
            </div>

            <div className="flex gap-2">
              {voice.clone_status === 'pending' && (
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    onClone(voice.id);
                  }}
                  className="px-3 py-1 text-xs bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors"
                >
                  克隆声音
                </button>
              )}
              <button
                onClick={(e) => {
                  e.stopPropagation();
                  onDelete(voice.id);
                }}
                className="px-3 py-1 text-xs text-red-500 hover:bg-red-50 rounded-lg transition-colors"
              >
                删除
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function StatusBadge({ status }: { status: string }) {
  const styles: Record<string, string> = {
    pending: 'bg-gray-100 text-gray-600',
    cloning: 'bg-yellow-100 text-yellow-700',
    ready: 'bg-green-100 text-green-700',
    failed: 'bg-red-100 text-red-700',
  };
  const labels: Record<string, string> = {
    pending: '待克隆',
    cloning: '克隆中...',
    ready: '已就绪',
    failed: '克隆失败',
  };
  return (
    <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${styles[status] || styles.pending}`}>
      {labels[status] || status}
    </span>
  );
}
