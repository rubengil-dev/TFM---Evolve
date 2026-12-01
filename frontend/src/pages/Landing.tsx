/** Home screen: title, the two buttons that pick the mode and open the file picker, and the fine print below. */

import { useRef, type ChangeEvent, type MouseEvent } from 'react'
import WarningBar from '../components/WarningBar'
import { MAX_AGE, MIN_AGE } from '../config/limits'
import type { Mode } from '../types'

type Props = { onStart: (mode: Mode, file: File) => void }

export default function Landing({ onStart }: Props) {
  const inputRef = useRef<HTMLInputElement>(null)
  const modeRef = useRef<Mode>('full')

  function pick(chosen: Mode) {
    modeRef.current = chosen
    inputRef.current?.click()
  }

  function handleFile(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0]
    event.target.value = ''
    if (file) onStart(modeRef.current, file)
  }

  return (
    <>
      <section className="relative flex min-h-svh flex-col items-center justify-center px-6 pt-10 pb-24 text-center">
        <h1 className="font-display text-5xl leading-[1.05] font-medium text-mist sm:text-6xl">
          Calcula tu
          <br />
          <em className="text-emerald">edad biológica</em>
        </h1>
        <p className="mt-4 text-base text-moss">De {MIN_AGE} a {MAX_AGE} años.</p>

        <div className="mt-8 flex w-full max-w-md flex-col-reverse gap-3 sm:w-auto sm:max-w-none sm:flex-row">
          <button
            type="button"
            onClick={() => pick('quick')}
            className="rounded-full border border-line px-6 py-3 text-sm text-mint transition hover:border-emerald hover:text-emerald focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald"
          >
            Solo analítica
          </button>
          <button
            type="button"
            onClick={() => pick('full')}
            className="rounded-full bg-emerald px-6 py-3 text-sm font-medium text-emerald-ink transition hover:brightness-110 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-mint"
          >
            Analítica y hábitos
          </button>
        </div>
        <p className="mt-4 text-xs text-moss">
          Sube un PDF con tu analítica y calcula tu edad biológica
          <a
            href="#letra-pequena"
            onClick={showFinePrint}
            aria-label="Ver la letra pequeña"
            className="ml-0.5 align-super text-[10px] text-emerald hover:underline">
            1
          </a>
          .
        </p>

        <input ref={inputRef} type="file" accept="application/pdf,.pdf" className="hidden" onChange={handleFile} />
        <WarningBar placement="bottom-of-section" />
      </section>

      <FinePrint />
    </>
  )
}

function FinePrint() {
  return (
    <footer id="letra-pequena" className="mx-auto max-w-2xl space-y-5 px-6 pt-10 pb-16 text-xs leading-relaxed text-moss/80">
      <h2 className="text-xs font-medium tracking-widest text-moss uppercase">Así se manejan tus datos</h2>
      <section className="space-y-3">
        <p>
          Esta es la típica letra pequeña sobre qué pasa con tus datos. Pero no es tan típica, porque la he escrito pensando en que puedas
          entenderla.
        </p>
        <p className="font-medium text-moss">Eso sí, cuando envías el PDF, estás aceptando esta política, así que léela bien ;)</p>
      </section>
      <section className="space-y-3">
        <h3 className="mb-1 font-medium text-moss">¿Qué ocurre con tus datos?</h3>
        <p className="font-medium text-moss">En resumen... NADA.</p>
        <p>
          Esto es un proyecto personal y académico. Tus datos solo se usan para calcular tu edad biológica y, una vez hecho, se eliminan.
          No los guardo, no los envío a terceros y no los uso para mejorar el modelo de IA que calcula la edad.
        </p>
        <p>Lo único que guardo son registros de errores para poder mejorar la web, y eso no son datos tuyos :)</p>
        <p>
          Si no me crees (estás en todo tu derecho), puedes comprobar el código con tus propios ojos (o con tu IA de confianza) aquí:{' '}
          <a href={REPOSITORY} target="_blank" rel="noreferrer" className="text-emerald underline">
            GitHub
          </a>
          .
        </p>
      </section>
      <section className="space-y-3">
        <h3 className="mb-1 font-medium text-moss">¿Qué guarda el hosting?</h3>
        <p>
          Para que puedas estar leyendo esto, la web tiene que estar en algún sitio (hosting). Yo he elegido{' '}
          <a href={HOST} target="_blank" rel="noreferrer" className="text-emerald underline">
            Vercel
          </a>{' '}
          (que me sale gratis).
        </p>
        <p>
          Como la mayoría de hostings, guarda datos por su cuenta y no puedo evitarlo. Hasta donde llega mi conocimiento, solo se queda con
          datos técnicos, como tu IP (igual que cualquier otra web). Tus datos de salud no debería guardarlos en ningún caso.
        </p>
        <p>
          Aun así, si tienes dudas, aquí te dejo su{' '}
          <a href={HOST_PRIVACY} target="_blank" rel="noreferrer" className="text-emerald underline">
            política de privacidad
          </a>{' '}
          para que puedas asegurarte.
        </p>
      </section>
    </footer>
  )
}

const REPOSITORY = 'https://github.com/rubengil-dev/TFM---Evolve'
const HOST = 'https://vercel.com'
const HOST_PRIVACY = 'https://vercel.com/legal/privacy-policy'

/** Scrolls to the fine print without leaving #letra-pequena in the address, so a reload opens at the top. */
function showFinePrint(event: MouseEvent<HTMLAnchorElement>) {
  event.preventDefault()
  document.getElementById('letra-pequena')?.scrollIntoView({ behavior: 'smooth' })
}
