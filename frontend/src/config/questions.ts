/** Questions asked after the PDF, in order: sex and age only if the PDF lacks them, body measures, habits in the full mode. */

import type { Question } from '../types'
import { HEIGHT, SEDENTARY_HOURS, SLEEP_HOURS, WEIGHT } from './limits'

// Ages the slider allows: wider than the ones calculated, so a 14-year-old finds their age and gets the error
const ASKED_AGE = [10, 100]

// Answer values match the categories the model was trained with (study.py)
export const QUESTIONS: Question[] = [
  {
    id: 'sex',
    kind: 'choice',
    title: '¿Cuál es tu sexo?',
    modes: ['quick', 'full'],
    onlyIfMissing: true,
    options: [
      { value: 'female', label: 'Mujer', icon: 'female' },
      { value: 'male', label: 'Hombre', icon: 'male' },
    ],
  },
  {
    id: 'age',
    kind: 'number',
    title: '¿Cuántos años tenías cuando te hiciste la analítica?',
    modes: ['quick', 'full'],
    onlyIfMissing: true,
    min: ASKED_AGE[0],
    max: ASKED_AGE[1],
    step: 1,
    start: 45,
    unit: 'años',
  },
  {
    id: 'weight',
    kind: 'number',
    title: '¿Cuánto pesas?',
    modes: ['quick', 'full'],
    min: WEIGHT[0],
    max: WEIGHT[1],
    step: 1,
    start: 70,
    unit: 'kg',
  },
  {
    id: 'height',
    kind: 'number',
    title: '¿Cuánto mides?',
    modes: ['quick', 'full'],
    min: HEIGHT[0],
    max: HEIGHT[1],
    step: 1,
    start: 170,
    unit: 'cm',
  },
  {
    id: 'smoking',
    kind: 'choice',
    title: '¿Fumas?',
    hint: 'Cualquier forma de tabaco o vapeo.',
    modes: ['full'],
    options: [
      { value: 'never', label: 'Nunca he fumado', detail: 'Si solo lo has probado', icon: 'never' },
      { value: 'former', label: 'Fumaba, pero lo dejé', detail: 'Llevas al menos 2 meses sin fumar', icon: 'former' },
      { value: 'current', label: 'Sí, fumo', detail: 'Incluso si es solo una vez al mes', icon: 'current' },
    ],
  },
  {
    id: 'physical_activity',
    kind: 'choice',
    title: '¿Haces ejercicio?',
    hint: 'Con una sesión a la semana ya cuenta. Cualquier tipo: fuerza, cardio, deportes de equipo, caminar a paso ligero…',
    modes: ['full'],
    options: [
      { value: 'intense', label: 'Ejercicio intenso', detail: 'Te deja sin aliento: correr, fútbol, pesas…', icon: 'intense' },
      { value: 'moderate', label: 'Ejercicio suave', detail: 'Respiras algo más rápido: caminar a paso ligero, bici tranquila…', icon: 'moderate' },
      { value: 'sedentary', label: 'Nada de ejercicio', detail: 'O menos de una vez a la semana', icon: 'none' },
    ],
  },
  {
    id: 'sedentary_hours',
    kind: 'number',
    title: '¿Cuántas horas pasas sentado al día?',
    hint: 'Tumbado, sin dormir, también cuenta. Piensa en tu trabajo, estudio, coche, tiempo libre…',
    modes: ['full'],
    min: SEDENTARY_HOURS[0],
    max: SEDENTARY_HOURS[1],
    step: 0.5,
    start: 8,
    unit: 'h',
  },
  {
    id: 'sleep_hours',
    kind: 'number',
    title: '¿Cuántas horas duermes normalmente?',
    hint: 'En promedio semanal.',
    modes: ['full'],
    min: SLEEP_HOURS[0],
    max: SLEEP_HOURS[1],
    step: 0.5,
    start: 8,
    unit: 'h',
  },
]
