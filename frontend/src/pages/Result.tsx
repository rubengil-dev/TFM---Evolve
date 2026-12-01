/** Result screen: biological age with its margin, the gap to the real age, the tables of years, a note that it comes
 * from the risk, share / download and, below, where the age comes from. */

import { type MouseEvent, useRef } from 'react'
import GreyNote from '../components/GreyNote'
import ShareButtons from '../components/ShareButtons'
import YearsTable from '../components/YearsTable'
import { BLOOD_GROUPS, HABIT_GROUPS } from '../config/groups'
import { DATA_MIN_AGE } from '../config/limits'
import type { Result as ResultData } from '../types'

type Props = { result: ResultData }

// Biological ages outside these are shown as limits
const LOWEST_AGE = DATA_MIN_AGE
const HIGHEST_AGE = 90
// Margin from which the result gets a note asking for caution (years)
const CAUTION_MARGIN = 5
const NHANES = 'https://www.cdc.gov/nchs/nhanes/'
const PHENOAGE = 'https://pmc.ncbi.nlm.nih.gov/articles/PMC5940111/'
const LINK = 'text-emerald underline'

export default function Result({ result }: Props) {
  const { age, bio_age, margin } = result
  // Whole years, .5 up; a margin of 0, or next to a limit ("<18", ">90"), is not shown
  const roundMargin = margin === null ? 0 : Math.round(margin)
  const shownMargin = isLimit(bio_age) ? 0 : roundMargin
  const cardRef = useRef<HTMLDivElement>(null)

  return (
    <>
      <main className="mx-auto w-full max-w-2xl px-6 pt-8">
        <div ref={cardRef} className="rounded-3xl border border-line/70 bg-deep/80 px-5 py-8 sm:px-8">
          <div className="flex items-baseline justify-center gap-3">
            <span className="font-display text-[8rem] leading-none font-medium text-mist sm:text-[10rem]">{shownAge(bio_age)}</span>
            {shownMargin > 0 && <span className="text-xl text-moss">± {shownMargin}</span>}
          </div>
          <p className="mt-4 text-center text-base">
            <Gap age={age} bio_age={bio_age} /> que tu edad real
          </p>
          {roundMargin >= CAUTION_MARGIN && (
            <GreyNote text="Este resultado es más impreciso de lo habitual." className="mt-3" />
          )}

          <YearsTable title="Tu analítica" groups={BLOOD_GROUPS} years={result.blood} />
          {result.habits && <YearsTable title="Tus hábitos" groups={HABIT_GROUPS} years={result.habits} />}
          <GreyNote text={<RiskText />} className="mt-8" />
        </div>

        <ShareButtons cardRef={cardRef} />
      </main>
      <WhereItComesFrom />
    </>
  )
}

function RiskText() {
  return (
    <>
      Realmente no calculo tu edad: calculo tu riesgo de mortalidad y lo traduzco a edad
      <a
        href="#de-donde-sale"
        onClick={showOrigin}
        aria-label="Ver de dónde sale la edad"
        className="ml-0.5 align-super text-[10px] text-emerald hover:underline">
        1
      </a>
      .
    </>
  )
}

function WhereItComesFrom() {
  return (
    <footer id="de-donde-sale" className="mx-auto max-w-2xl space-y-3 px-6 pt-12 pb-32 text-xs leading-relaxed text-moss/80">
      <h2 className="text-xs font-medium tracking-widest text-moss uppercase">¿De dónde sale tu edad?</h2>
      <ol className="list-decimal space-y-3 pl-4">
        <li>
          Primero, he entrenado un modelo de inteligencia artificial utilizando los datos públicos de encuestas de salud americanas (
          <a href={NHANES} target="_blank" rel="noreferrer" className={LINK}>
            NHANES, 1999-2018
          </a>
          ). Pa' quien sepa del tema: un análisis de supervivencia de Cox.
        </li>
        <li>El modelo no predice la edad: predice el riesgo que tiene una persona con tu analítica de morir en los próximos 10 años.</li>
        <li>
          Después, ese riesgo se traduce a años comparándolo con el de la gente de tu sexo en cada edad: si estás mejor que tu generación,
          sales más joven, y si estás peor, más mayor.
        </li>
        <li>
          Esto, que parece hacer malabares con los números (y un poco sí lo es), está fundamentado en un estudio bastante conocido llamado{' '}
          <a href={PHENOAGE} target="_blank" rel="noreferrer" className={LINK}>
            PhenoAge
          </a>
          . Vamos, que no me lo he inventado.
        </li>
      </ol>
      <p>
        <span className="font-medium text-moss">Nota:</span> por cómo funciona el modelo y los datos con los que se ha entrenado, el cálculo
        es más impreciso cuanto más joven eres.
      </p>
      <p>
        <span className="font-medium text-moss">IMPORTANTE:</span> y por esto, esta aplicación no cuenta como diagnóstico médico, y la edad
        no refleja al 100 % tu estado de salud, igual que no lo hacen los años que suman o restan tus hábitos u órganos.
      </p>
    </footer>
  )
}

/** Scrolls to the explanation without leaving #de-donde-sale in the address, so a reload opens at the top. */
function showOrigin(event: MouseEvent<HTMLAnchorElement>) {
  event.preventDefault()
  document.getElementById('de-donde-sale')?.scrollIntoView({ behavior: 'smooth' })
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
