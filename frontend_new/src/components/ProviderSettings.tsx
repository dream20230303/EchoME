import { useState, useEffect } from 'react';
import type { ProviderConfig } from '../types';
import { api } from '../api/client';

interface Props {
  onSettingsSaved: () => void;
}

const PROVIDER_PRESETS: Record<string, Partial<ProviderConfig>> = {
  mimo: {
    provider: 'mimo',
    base_url: 'https://token-plan-cn.xiaomimimo.com/v1',
    model: 'mimo-v2.5-tts-voiceclone',
  },
  elevenlabs: {
    provider: 'elevenlabs',
    base_url: 'https://api.elevenlabs.io/v1',
    model: 'eleven_multilingual_v2',
  },
  openai_compatible: {
    provider: 'openai_compatible',
    base_url: '',
    model: '',
  },
};

const PROVIDER_LABELS: Record<string, string> = {
  mimo: '小米 MiMo TTS',
  elevenlabs: 'ElevenLabs',
  openai_compatible: '自定义 (OpenAI 兼容)',
};

export function ProviderSettings({ onSettingsSaved }: Props) {
  const [config, setConfig] = useState<ProviderConfig>({
    provider: 'mimo',
    base_url: '',
    api_key: '',
    model: '',
  });
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  useEffect(() => {
    api.getSettings().then((s) => {
      setConfig(s.provider);
      setLoading(false);
    }).catch(() => setLoading(false));
  }, []);

  const handleProviderChange = (provider: string) => {
    const preset = PROVIDER_PRESETS[provider] || {};
    setConfig((prev) => ({
      ...prev,
      provider: provider as ProviderConfig['provider'],
      base_url: preset.base_url ?? prev.base_url,
      model: preset.model ?? prev.model,
    }));
  };

  const handleSave = async () => {
    setSaving(true);
    setError('');
    setSuccess('');
    try {
      await api.updateSettings({ provider: config });
      setSuccess('保存成功');
      onSettingsSaved();
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : '保存失败');
    } finally {
      setSaving(false);
    }
  };

  if (loading) return null;

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-gray-200 p-6 mb-6">
      <h2 className="text-xl font-semibold text-gray-900 mb-4">⚙️ TTS 引擎配置</h2>

      {/* Provider selector */}
      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-700 mb-2">TTS 服务</label>
        <div className="flex flex-wrap gap-2">
          {Object.entries(PROVIDER_LABELS).map(([key, label]) => (
            <button
              key={key}
              onClick={() => handleProviderChange(key)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                config.provider === key
                  ? 'bg-indigo-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              {label}
            </button>
          ))}
        </div>
      </div>

      {/* Base URL */}
      <div className="mb-3">
        <label className="block text-sm font-medium text-gray-700 mb-1">Base URL</label>
        <input
          type="text"
          value={config.base_url}
          onChange={(e) => setConfig((prev) => ({ ...prev, base_url: e.target.value }))}
          placeholder="https://api.example.com/v1"
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none text-sm font-mono"
        />
      </div>

      {/* API Key */}
      <div className="mb-3">
        <label className="block text-sm font-medium text-gray-700 mb-1">API Key</label>
        <input
          type="password"
          value={config.api_key}
          onChange={(e) => setConfig((prev) => ({ ...prev, api_key: e.target.value }))}
          placeholder="sk-..."
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none text-sm font-mono"
        />
      </div>

      {/* Model */}
      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-700 mb-1">模型</label>
        <input
          type="text"
          value={config.model}
          onChange={(e) => setConfig((prev) => ({ ...prev, model: e.target.value }))}
          placeholder="模型名称"
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none text-sm font-mono"
        />
      </div>

      {/* Error / Success */}
      {error && (
        <div className="mb-3 text-sm text-red-600 bg-red-50 rounded-lg px-3 py-2">{error}</div>
      )}
      {success && (
        <div className="mb-3 text-sm text-green-600 bg-green-50 rounded-lg px-3 py-2">{success}</div>
      )}

      {/* Save */}
      <button
        onClick={handleSave}
        disabled={saving}
        className="px-5 py-2 bg-indigo-600 text-white rounded-lg font-medium hover:bg-indigo-700 transition-colors disabled:opacity-50"
      >
        {saving ? '保存中...' : '保存配置'}
      </button>
    </div>
  );
}
