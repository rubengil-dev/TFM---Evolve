/** Impossible BMI: first a window to check weight and height, as with an impossible lab value; if they are confirmed, the crown screen. */

import { useState } from 'react'
import ImpossibleValue, { type Corrections } from '../components/ImpossibleValue'
import { HEIGHT, WEIGHT } from '../config/limits'
import type { Answers } from '../types'
import { isPossibleBmi } from '../utils/person'
import ErrorScreen from './ErrorScreen'

type Props = { answers: Answers; onCorrected: (weight: number, height: number) => void; onHome: () => void }

const NAMES = { weight: 'Peso', height: 'Altura' }
const TEXT: [string, string] = ['Esta combinación de peso y altura es muy poco común. ¿Podrías revisarlos?', '']

export default function ImpossibleBmi({ answers, onCorrected, onHome }: Props) {
  const [measures, setMeasures] = useState({ weight: String(answers.weight ?? ''), height: String(answers.height ?? '') })
  const [isConfirmed, setConfirmed] = useState(false)
  const [stillWrong, setStillWrong] = useState(false)

  if (isConfirmed) return <ErrorScreen kind="impossible_bmi" onUpload={onHome} onRetry={onHome} onHome={onHome} />

  // Still impossible or outside the range of the questions: back to the window with what was typed
  function save(corrections: Corrections) {
    const typed = { ...measures, ...corrections }
    const weight = toWhole(typed.weight, WEIGHT)
    const height = toWhole(typed.height, HEIGHT)
    if (weight !== null && height !== null && isPossibleBmi(weight, height)) return onCorrected(weight, height)
    setMeasures(typed)
    setStillWrong(true)
  }

  return (
    <ImpossibleValue
      key={`${measures.weight}-${measures.height}`}
      odds={[
        { variable: 'weight', text: measures.weight, unit: 'kg' },
        { variable: 'height', text: measures.height, unit: 'cm' },
      ]}
      names={NAMES}
      text={TEXT}
      changeAll={false}
      problem={stillWrong ? 'Siguen sin cuadrar.' : undefined}
      onCorrected={save}
      onConfirmed={() => setConfirmed(true)}
    />
  )
}

/** Whole number within the range of its question, or null. */
function toWhole(text: string, [min, max]: readonly number[]): number | null {
  if (!/^\d+$/.test(text.trim())) return null
  const value = Number(text)
  return value >= min && value <= max ? value : null
}
