import { useState } from 'react';
import { useRecorder } from '../hooks/useRecorder';
import { api } from '../api/client';
import type { Voice } from '../types';

interface Props {
  onVoiceCreated: (voice: Voice) => void;
}

function formatDuration(sec: number): string {
  const m = Math.floor(sec / 60);
  const s = sec % 60;
  return `${m}:${s.toString().padStart(2, '0')}`;
}

export function VoiceRecorder({ onVoiceCreated }: Props) {
  const { state, duration, start, stop } = useRecorder();
  const [name, setName] = useState('');
  const [recordings, setRecordings] = useState<Blob[]>([]);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');

  const handleRecord = async () => {
    if (state === 'recording') {
      const blob = await stop();
      if (blob && blob.size > 0) {
        setRecordings((prev) => [...prev, blob]);
      }
    } else {
      setError('');
      try {
        await start();
      } catch {
        setError('无法访问麦克风，请检查浏览器权限设置');
      }
    }
  };

  const handleSubmit = async () => {
    if (!name.trim()) {
      setError('请输入声音名称');
      return;
    }
    if (recordings.length === 0) {
      setError('请至少录制一段音频');
      return;
    }

    setUploading(true);
    setError('');
    try {
      const files = recordings.map(
        (blob, i) => new File([blob], `recording_${i}.webm`, { type: 'audio/webm' })
      );
      const voice = await api.createVoice(name.trim(), '', files);
      onVoiceCreated(voice);
      setName('');
      setRecordings([]);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : '上传失败');
    } finally {
      setUploading(false);
    }
  };

  const removeRecording = (index: number) => {
    setRecordings((prev) => prev.filter((_, i) => i !== index));
  };

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-gray-200 p-6">
      <h2 className="text-xl font-semibold text-gray-900 mb-4">🎙️ 录制你的声音</h2>

      {/* Voice name input */}
      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-700 mb-1">声音名称</label>
        <input
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="例如：我的声音"
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none"
        />
      </div>

      {/* Record button */}
      <div className="flex items-center gap-4 mb-4">
        <button
          onClick={handleRecord}
          disabled={uploading}
          className={`flex items-center gap-2 px-5 py-2.5 rounded-lg font-medium transition-colors ${
            state === 'recording'
              ? 'bg-red-500 text-white hover:bg-red-600'
              : 'bg-indigo-600 text-white hover:bg-indigo-700'
          } disabled:opacity-50`}
        >
          {state === 'recording' ? (
            <>
              <span className="inline-block w-3 h-3 bg-white rounded-sm" />
              停止录制 {formatDuration(duration)}
            </>
          ) : (
            <>
              <span className="inline-block w-3 h-3 bg-white rounded-full" />
              开始录制
            </>
          )}
        </button>

        {recordings.length > 0 && (
          <span className="text-sm text-gray-500">
            已录制 {recordings.length} 段
          </span>
        )}
      </div>

      {/* Recordings list */}
      {recordings.length > 0 && (
        <div className="mb-4 space-y-2">
          {recordings.map((blob, i) => (
            <div
              key={i}
              className="flex items-center gap-3 bg-gray-50 rounded-lg px-3 py-2"
            >
              <span className="text-sm text-gray-600">录音 {i + 1}</span>
              <span className="text-xs text-gray-400">
                {(blob.size / 1024).toFixed(0)} KB
              </span>
              <button
                onClick={() => removeRecording(i)}
                className="ml-auto text-red-400 hover:text-red-600 text-sm"
              >
                删除
              </button>
            </div>
          ))}
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="mb-4 text-sm text-red-600 bg-red-50 rounded-lg px-3 py-2">
          {error}
        </div>
      )}

      {/* Submit */}
      <button
        onClick={handleSubmit}
        disabled={uploading || recordings.length === 0 || !name.trim()}
        className="w-full py-2.5 bg-green-600 text-white rounded-lg font-medium hover:bg-green-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {uploading ? '上传中...' : '保存声音'}
      </button>
    </div>
  );
}
