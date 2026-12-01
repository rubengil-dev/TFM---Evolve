/** Small grey bubble with an info icon, for notes that matter less than the screen. */

import { IconInfoCircle } from '@tabler/icons-react'
import type { ReactNode } from 'react'

export default function GreyNote({ text, className = '' }: { text: ReactNode; className?: string }) {
  return (
    <p
      className={`mx-auto flex w-fit max-w-sm items-center gap-2 rounded-2xl border border-line bg-line/20 px-3 py-2 text-left text-xs text-moss ${className}`}
    >
      <IconInfoCircle aria-hidden="true" size={16} className="shrink-0" />
      <span>{text}</span>
    </p>
  )
}
