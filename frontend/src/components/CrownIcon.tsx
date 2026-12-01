/** Hand-drawn crown for this app: three uneven peaks and a loose base line. */

export default function CrownIcon({ size = 24, className }: { size?: number; className?: string }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" className={className} fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M4 19.6C3.6 15.5 3.3 10.6 3.2 7c1.7 2.9 3.6 6.2 5.6 8.9 1.4-3.3 2.9-6.7 4.6-9.8.4 3.1.9 6.2 1.7 9.2 1.9-3.7 3.8-7.4 6.1-11-.2 4.4-.8 9-1.8 13.2" />
      <path d="M3.4 20.1c5.4-.1 10.9.1 16.3.5" />
    </svg>
  )
}
