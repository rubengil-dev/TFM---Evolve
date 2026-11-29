/** Result screen: biological age with its margin, the gap to the real age, the tables of years, a note that it comes
 * from the risk, and share / download. */

import { IconInfoCircle } from '@tabler/icons-react'
import { useRef } from 'react'
import ShareButtons from '../components/ShareButtons'
import YearsTable from '../components/YearsTable'
import { BLOOD_GROUPS, HABIT_GROUPS } from '../config/groups'
import { DATA_MAX_AGE, DATA_MIN_AGE } from '../config/limits'
import type { Result as ResultData } from '../types'

type Props = { result: ResultData }

// Biological ages outside these are shown as limits
const LOWEST_AGE = DATA_MIN_AGE
const HIGHEST_AGE = 90
// Margin from which the result gets a note asking for caution (years)
const CAUTION_MARGIN = 5
const RISK_TEXT = 'No mido tu edad: calculo tu riesgo de mortalidad y lo traduzco a la edad de alguien con ese mismo riesgo'

export default function Result({ result }: Props) {
  const { age, bio_age, margin } = result
  // Whole years, .5 up; a margin of 0, or next to a limit ("<18", ">90"), is not shown
  const roundMargin = margin === null ? 0 : Math.round(margin)
  const shownMargin = isLimit(bio_age) ? 0 : roundMargin
  const cardRef = useRef<HTMLDivElement>(null)

  return (
    <main className="mx-auto w-full max-w-2xl px-6 pt-8 pb-32">
      <div ref={cardRef} className="rounded-3xl border border-line/70 bg-deep/80 px-5 py-8 sm:px-8">
        <div className="flex items-baseline justify-center gap-3">
          <span className="font-display text-[8rem] leading-none font-medium text-mist sm:text-[10rem]">{shownAge(bio_age)}</span>
          {shownMargin > 0 && <span className="text-xl text-moss">± {shownMargin}</span>}
        </div>
        <p className="mt-4 text-center text-base">
          <Gap age={age} bio_age={bio_age} /> que tu edad real
        </p>
        {roundMargin >= CAUTION_MARGIN && (
          <GreyNote text="Este resultado es menos preciso de lo normal: tómalo con más precaución" className="mt-3" />
        )}
        {bio_age > DATA_MAX_AGE && bio_age <= HIGHEST_AGE && (
          <p className="mt-2 text-center text-xs text-moss">Orientativo: por encima de {DATA_MAX_AGE} años hay pocos datos</p>
        )}

        <YearsTable title="Tu analítica" groups={BLOOD_GROUPS} years={result.blood} />
        {result.habits && <YearsTable title="Tus hábitos" groups={HABIT_GROUPS} years={result.habits} />}
        <GreyNote text={RISK_TEXT} className="mt-8" />
      </div>

      <ShareButtons cardRef={cardRef} />
    </main>
  )
}

function GreyNote({ text, className }: { text: string; className: string }) {
  return (
    <p
      className={`mx-auto flex w-fit max-w-sm items-center gap-2 rounded-2xl border border-line bg-line/20 px-3 py-2 text-left text-xs text-moss ${className}`}
    >
      <IconInfoCircle aria-hidden="true" size={16} className="shrink-0" />
      {text}
    </p>
  )
}

function Gap({ age, bio_age }: { age: number; bio_age: number }) {
  const years = Math.round(bio_age) - age
  if (years === 0) return <span className="text-emerald">Igual</span>
  const unit = Math.abs(years) === 1 ? 'año' : 'años'
  if (years < 0) return <span className="text-emerald">{`${-years} ${unit} menos`}</span>
  return <span className="text-rose">{`${years} ${unit} más`}</span>
}

function isLimit(bio_age: number): boolean {
  return bio_age < LOWEST_AGE || bio_age > HIGHEST_AGE
}

function shownAge(bio_age: number): string {
  if (bio_age < LOWEST_AGE) return `<${LOWEST_AGE}`
  if (bio_age > HIGHEST_AGE) return `>${HIGHEST_AGE}`
  return String(Math.round(bio_age))
}
