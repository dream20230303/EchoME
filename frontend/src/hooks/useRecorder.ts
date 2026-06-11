import { useRef, useState, useCallback } from 'react';
import type { RecordingState } from '../types';

export interface UseRecorderReturn {
  state: RecordingState;
  duration: number;
  start: () => Promise<void>;
  stop: () => Promise<Blob | null>;
  cancel: () => void;
}

export function useRecorder(): UseRecorderReturn {
  const [state, setState] = useState<RecordingState>('idle');
  const [duration, setDuration] = useState(0);
  const mediaRecorder = useRef<MediaRecorder | null>(null);
  const chunks = useRef<Blob[]>([]);
  const stream = useRef<MediaStream | null>(null);
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const resolveRef = useRef<((blob: Blob | null) => void) | null>(null);

  const cleanup = useCallback(() => {
    if (timerRef.current) {
      clearInterval(timerRef.current);
      timerRef.current = null;
    }
    if (stream.current) {
      stream.current.getTracks().forEach((t) => t.stop());
      stream.current = null;
    }
    mediaRecorder.current = null;
    chunks.current = [];
  }, []);

  const start = useCallback(async () => {
    cleanup();
    const s = await navigator.mediaDevices.getUserMedia({ audio: true });
    stream.current = s;

    const mr = new MediaRecorder(s, {
      mimeType: MediaRecorder.isTypeSupported('audio/webm;codecs=opus')
        ? 'audio/webm;codecs=opus'
        : 'audio/webm',
    });
    mediaRecorder.current = mr;
    chunks.current = [];

    mr.ondataavailable = (e) => {
      if (e.data.size > 0) chunks.current.push(e.data);
    };

    mr.start();
    setState('recording');
    setDuration(0);

    timerRef.current = setInterval(() => {
      setDuration((d) => d + 1);
    }, 1000);
  }, [cleanup]);

  const stop = useCallback(async (): Promise<Blob | null> => {
    return new Promise((resolve) => {
      const mr = mediaRecorder.current;
      if (!mr || mr.state === 'inactive') {
        resolve(null);
        return;
      }

      resolveRef.current = resolve;
      mr.onstop = () => {
        const blob = new Blob(chunks.current, { type: 'audio/webm' });
        cleanup();
        setState('idle');
        setDuration(0);
        resolve(blob);
      };
      mr.stop();
    });
  }, [cleanup]);

  const cancel = useCallback(() => {
    const mr = mediaRecorder.current;
    if (mr && mr.state !== 'inactive') {
      mr.onstop = null;
      mr.stop();
    }
    cleanup();
    setState('idle');
    setDuration(0);
  }, [cleanup]);

  return { state, duration, start, stop, cancel };
}
