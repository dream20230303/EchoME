import type { Voice, VoiceListResponse, AppSettings } from '../types';

const BASE = '/api';

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${url}`, options);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || 'Request failed');
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

export const api = {
  // Settings
  async getSettings(): Promise<AppSettings> {
    return request<AppSettings>('/settings');
  },

  async updateSettings(settings: Partial<AppSettings>): Promise<AppSettings> {
    return request<AppSettings>('/settings', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(settings),
    });
  },

  // Voices
  async createVoice(name: string, description: string, files: File[]): Promise<Voice> {
    const form = new FormData();
    form.append('name', name);
    form.append('description', description);
    for (const f of files) {
      form.append('files', f);
    }
    return request<Voice>('/voices', { method: 'POST', body: form });
  },

  async listVoices(): Promise<Voice[]> {
    const data = await request<VoiceListResponse>('/voices');
    return data.voices;
  },

  async getVoice(id: string): Promise<Voice> {
    return request<Voice>(`/voices/${id}`);
  },

  async cloneVoice(id: string): Promise<Voice> {
    return request<Voice>(`/voices/${id}/clone`, { method: 'POST' });
  },

  async deleteVoice(id: string): Promise<void> {
    return request<void>(`/voices/${id}`, { method: 'DELETE' });
  },

  // Synthesis
  async synthesize(voiceId: string, text: string): Promise<Blob> {
    const res = await fetch(`${BASE}/synthesize`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ voice_id: voiceId, text }),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(err.detail || 'Synthesis failed');
    }
    return res.blob();
  },
};
