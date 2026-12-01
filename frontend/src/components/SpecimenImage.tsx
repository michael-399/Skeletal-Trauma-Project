import React, { useState } from 'react';

interface SpecimenImageProps {
  src: string | null | undefined;
  alt: string;
  className?: string;
}

export const SpecimenImage: React.FC<SpecimenImageProps> = ({
  src,
  alt,
  className = '',
}) => {
  const [failed, setFailed] = useState(false);

  if (!src || failed) {
    return (
      <div
        className={`flex flex-col items-center justify-center bg-slate-100 text-slate-400 text-xs p-4 text-center ${className}`}
      >
        <span className="font-mono text-[11px] uppercase tracking-wider">No Scan Image</span>
        <span className="mt-1 text-[11px] text-slate-400">
          {failed ? 'Failed to load from MinIO' : 'Unattached specimen photo'}
        </span>
      </div>
    );
  }

  return (
    <img
      src={src}
      alt={alt}
      loading="lazy"
      onError={() => setFailed(true)}
      className={`object-cover ${className}`}
    />
  );
};