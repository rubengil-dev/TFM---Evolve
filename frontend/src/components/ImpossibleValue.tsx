/** Window with values outside what is possible, already editable: correct them, or confirm them. Used after reading the PDF and for an impossible BMI. */

import { IconAlertTriangle } from '@tabler/icons-react'
import { useState } from 'react'
import { VARIABLE_NAMES } from '../config/variables'
import type { OddValue } from '../types'

/** What was typed for each corrected variable, in the unit of the lab. */
export type Corrections = Record<string, string>

// names: label of each variable; text: explanation instead of the one of the PDF; changeAll: every value must change before saving;
// problem: red line under the values
type Props = {
  odds: OddValue[]
  names?: Record<string, string>
  text?: [string, string]
  changeAll?: boolean
  problem?: string
  onCorrected: (corrections: Corrections) => void
  onConfirmed: () => void
}

const PDF_TEXT: [string, string] = [
  'Lo más seguro es que haya visto mal los valores (no sé leer). ¿Podrías corregirlos?',
  'Lo más seguro es que haya visto mal el valor (no sé leer). ¿Podrías corregirlo?',
]

export default function ImpossibleValue({ odds, names = VARIABLE_NAMES, text = PDF_TEXT, changeAll = true, problem, onCorrected, onConfirmed }: Props) {
  // Text in each box; a value still impossible after saving comes back with its new text
  const [typed, setTyped] = useState<Record<string, string>>({})
  const textOf = (odd: OddValue) => typed[odd.variable] ?? odd.text
  // Values changed (all or some) and every one with the decimals of the lab
  const isChanged = (odd: OddValue) => toNumber(textOf(odd)) !== toNumber(odd.text)
  const isReady = (changeAll ? odds.every(isChanged) : odds.some(isChanged)) && odds.every((odd) => matchesFormat(textOf(odd), odd.text))
  const several = odds.length > 1

  function save() {
    if (!isReady) return
    onCorrected(Object.fromEntries(odds.map((odd) => [odd.variable, textOf(odd).trim()])))
  }

  return (
    <div role="dialog" aria-modal="true" aria-labelledby="odd-title" className="fixed inset-0 z-20 flex overflow-y-auto bg-deep/40 px-6 py-6">
      <div className="animate-enter m-auto w-full max-w-sm rounded-3xl border border-rose/40 bg-deep p-6 shadow-2xl">
        <div className="flex items-center gap-2">
          <IconAlertTriangle aria-hidden="true" size={22} className="shrink-0 text-rose" />
          <h2 id="odd-title" className="font-display text-xl font-medium whitespace-nowrap text-mist">
            {several ? 'Comprueba estos valores' : 'Comprueba este valor'}
          </h2>
        </div>

        <p className="mt-4 text-sm leading-relaxed text-moss">
          {several ? text[0] : text[1]}
        </p>

        <div className="mt-4 space-y-3">
          {odds.map((odd) => (
            <Row key={odd.variable} odd={odd} name={names[odd.variable]} text={textOf(odd)} onType={(typedText) => setTyped({ ...typed, [odd.variable]: typedText })} />
          ))}
          {problem && <p className="px-1 text-xs text-rose">{problem}</p>}
        </div>

        <div className="mt-6 flex gap-3">
          <Button onClick={onConfirmed}>{several ? 'Están bien' : 'Está bien'}</Button>
          <Button primary disabled={!isReady} onClick={save}>
            {several ? 'Corregidos :)' : 'Corregido :)'}
          </Button>
        </div>
      </div>
    </div>
  )
}

type RowProps = { odd: OddValue; name: string; text: string; onType: (text: string) => void }

function Row({ odd, name, text, onType }: RowProps) {
  const [focused, setFocused] = useState(false)
  const decimals = decimalsOf(odd.text)
  const wellWritten = matchesFormat(text, odd.text)
  const id = `odd-${odd.variable}`

  return (
    <div>
      <label htmlFor={id} className="flex items-center justify-between gap-3 rounded-xl bg-line/25 px-4 py-3 text-sm">
        <span>{name}</span>
        <span className="flex items-center gap-2">
          <input
            id={id}
            type="text"
            inputMode="decimal"
            value={text}
            onChange={(event) => onType(event.target.value)}
            onFocus={() => setFocused(true)}
            onBlur={() => setFocused(false)}
            className="w-20 rounded-lg border border-emerald bg-deep px-2 py-1 text-right text-mist tabular-nums focus:outline-none"
          />
          <span className="text-moss">{odd.unit}</span>
        </span>
      </label>
      {(focused || !wellWritten) && (
        <p className={`mt-1 px-1 text-xs ${wellWritten ? 'text-moss' : 'text-rose'}`}>
          {decimals === 0 ? 'No debe haber decimales.' : decimals === 1 ? 'Debe haber 1 decimal.' : `Debe haber ${decimals} decimales.`}
        </p>
      )}
    </div>
  )
}

type ButtonProps = { primary?: boolean; disabled?: boolean; onClick: () => void; children: string }

function Button({ primary = false, disabled = false, onClick, children }: ButtonProps) {
  const look = primary ? 'bg-emerald font-medium text-emerald-ink hover:brightness-110' : 'border border-line text-mint hover:border-emerald hover:text-emerald'
  return (
    <button
      type="button"
      disabled={disabled}
      onClick={onClick}
      className={`flex-1 rounded-full px-5 py-3 text-sm whitespace-nowrap transition focus-visible:outline-2 focus-visible:outline-emerald disabled:cursor-not-allowed disabled:opacity-40 ${look}`}
    >
      {children}
    </button>
  )
}

function toNumber(text: string): number {
  return Number(text.trim().replace(',', '.'))
}

/** Lab results always keep the decimals of their analyte, so the correction must have the same number of them. */
function decimalsOf(text: string): number {
  const [, fraction = ''] = text.split(/[.,]/)
  return fraction.length
}

function matchesFormat(typed: string, original: string): boolean {
  const decimals = decimalsOf(original)
  const pattern = decimals === 0 ? /^\d+$/ : new RegExp(`^\\d+[.,]\\d{${decimals}}$`)
  return pattern.test(typed.trim())
}

