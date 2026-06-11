interface Props {
  src: string | null;
  label?: string;
}

export function AudioPlayer({ src, label }: Props) {
  if (!src) return null;

  return (
    <div className="bg-gray-50 rounded-xl p-4">
      {label && <p className="text-sm text-gray-500 mb-2">{label}</p>}
      <audio controls src={src} className="w-full" />
    </div>
  );
}
