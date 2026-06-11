import { useState } from 'react';
import type { Voice } from '../types';
import { api } from '../api/client';
import { AudioPlayer } from './AudioPlayer';

interface Props {
  voices: Voice[];
  selectedId: string | null;
}

export function TextToSpeech({ voices, selectedId }: Props) {
  const [text, setText] = useState('');
  const [loading, setLoading] = useState(false);
  const [audioUrl, setAudioUrl] = useState<string | null>(null);
  const [error, setError] = useState('');

  const selectedVoice = voices.find((v) => v.id === selectedId);
  const canSynthesize = selectedVoice?.clone_status === 'ready';

  const handleSynthesize = async () => {
    if (!selectedId || !text.trim()) return;

    setLoading(true);
    setError('');
    setAudioUrl(null);

    try {
      const blob = await api.synthesize(selectedId, text.trim());
      const url = URL.createObjectURL(blob);
      setAudioUrl(url);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : '合成失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-gray-200 p-6">
      <h2 className="text-xl font-semibold text-gray-900 mb-4">🔊 用你的声音听</h2>

      {!selectedId ? (
        <p className="text-gray-400 text-sm">请先在左侧选择一个声音</p>
      ) : !canSynthesize ? (
        <p className="text-gray-400 text-sm">
          声音 "{selectedVoice?.name}" 还未克隆，请先点击"克隆声音"
        </p>
      ) : (
        <>
          <p className="text-sm text-gray-500 mb-3">
            使用声音: <span className="font-medium text-gray-700">{selectedVoice?.name}</span>
          </p>

          <textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="输入你想听的文本..."
            rows={4}
            maxLength={5000}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none resize-none mb-3"
          />

          <div className="flex items-center gap-3 mb-4">
            <button
              onClick={handleSynthesize}
              disabled={loading || !text.trim()}
              className="px-5 py-2.5 bg-indigo-600 text-white rounded-lg font-medium hover:bg-indigo-700 transition-colors disabled:opacity-50"
            >
              {loading ? '合成中...' : '🔊 朗读'}
            </button>
            <span className="text-xs text-gray-400">{text.length}/5000</span>
          </div>

          {error && (
            <div className="mb-4 text-sm text-red-600 bg-red-50 rounded-lg px-3 py-2">
              {error}
            </div>
          )}

          <AudioPlayer src={audioUrl} label="合成结果" />
        </>
      )}
    </div>
  );
}
