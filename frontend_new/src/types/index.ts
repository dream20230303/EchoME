export interface SampleInfo {
  id: string;
  filename: string;
  duration_sec: number;
}

export interface Voice {
  id: string;
  name: string;
  description: string;
  samples: SampleInfo[];
  elevenlabs_voice_id: string | null;
  clone_status: 'pending' | 'cloning' | 'ready' | 'failed';
  clone_error: string | null;
  created_at: string;
}

export interface VoiceListResponse {
  voices: Voice[];
}

export interface ProviderConfig {
  provider: 'elevenlabs' | 'mimo' | 'openai_compatible';
  base_url: string;
  api_key: string;
  model: string;
}

export interface AppSettings {
  provider: ProviderConfig;
}

export type RecordingState = 'idle' | 'recording' | 'paused';
