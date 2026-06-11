import { useState, useEffect, useCallback } from 'react';
import { VoiceRecorder } from './components/VoiceRecorder';
import { VoiceList } from './components/VoiceList';
import { TextToSpeech } from './components/TextToSpeech';
import { api } from './api/client';
import type { Voice } from './types';

export default function App() {
  const [voices, setVoices] = useState<Voice[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const fetchVoices = useCallback(async () => {
    try {
      const data = await api.listVoices();
      setVoices(data);
    } catch (e) {
      console.error('Failed to fetch voices:', e);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchVoices();
  }, [fetchVoices]);

  const handleVoiceCreated = (voice: Voice) => {
    setVoices((prev) => [...prev, voice]);
    setSelectedId(voice.id);
  };

  const handleClone = async (id: string) => {
    setVoices((prev) =>
      prev.map((v) => (v.id === id ? { ...v, clone_status: 'cloning' as const } : v))
    );
    try {
      const updated = await api.cloneVoice(id);
      setVoices((prev) => prev.map((v) => (v.id === id ? updated : v)));
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : '克隆失败';
      setVoices((prev) =>
        prev.map((v) =>
          v.id === id ? { ...v, clone_status: 'failed' as const, clone_error: msg } : v
        )
      );
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await api.deleteVoice(id);
      setVoices((prev) => prev.filter((v) => v.id !== id));
      if (selectedId === id) setSelectedId(null);
    } catch (e) {
      console.error('Failed to delete voice:', e);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-6xl mx-auto px-4 py-4">
          <h1 className="text-2xl font-bold text-gray-900">EchoMe</h1>
          <p className="text-sm text-gray-500">用你自己的声音去听</p>
        </div>
      </header>

      {/* Main content */}
      <main className="max-w-6xl mx-auto px-4 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left: Recording + Voice List */}
          <div className="space-y-6">
            <VoiceRecorder onVoiceCreated={handleVoiceCreated} />
            <VoiceList
              voices={voices}
              selectedId={selectedId}
              onSelect={setSelectedId}
              onClone={handleClone}
              onDelete={handleDelete}
              loading={loading}
            />
          </div>

          {/* Right: TTS */}
          <div className="lg:col-span-2">
            <TextToSpeech voices={voices} selectedId={selectedId} />
          </div>
        </div>
      </main>
    </div>
  );
}
