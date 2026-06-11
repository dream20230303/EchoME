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

export interface SynthesizeRequest {
  voice_id: string;
  text: string;
  model_id?: string;
  voice_settings?: {
    stability: number;
    similarity_boost: number;
  };
}

export type RecordingState = 'idle' | 'recording' | 'paused';
