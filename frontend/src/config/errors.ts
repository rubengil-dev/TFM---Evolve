/** Texts of each error screen: title (plain and highlighted line), what happened, what to do, an optional warning and
 * its buttons: the main one (action) and the second one (second; "Volver al inicio" if not given). */

import { MIN_AGE } from './limits'

export type ErrorKind = 'unreadable' | 'too_few' | 'impossible' | 'impossible_bmi' | 'too_young' | 'too_old' | 'unavailable' | 'failed'

export type ErrorAction = 'upload' | 'retry' | 'correct'

type ErrorText = { title: [string, string]; text: string; steps: string[]; warning?: string; action?: ErrorAction; second?: ErrorAction }

// unreadable also covers a file that is not a PDF or a PDF that is not a blood test;
// The backend does not send unavailable (no answer, worth retrying) nor failed (it answered with an error it cannot explain)
export const ERRORS: Record<ErrorKind, ErrorText> = {
  unreadable: {
    title: ['No puedo', 'leer este PDF'],
    text: "Solo sé leer PDFs “reales” (no me da pa' más), así que no puedo leer fotos ni escaneos. Además, necesito que sea una analítica de sangre.",
    steps: ['Prueba a descargar el análisis directamente desde la web del laboratorio o desde tu aplicación de salud.'],
    action: 'upload',
  },
  too_few: {
    title: ['No puedo', 'calcular tu edad'],
    text: 'Tu analítica no trae suficientes valores para que pueda calcular tu edad con fiabilidad.',
    steps: [
      'Es imprescindible que tu analítica tenga las secciones “Bioquímica” y “Hemograma”.',
      'Si las tiene y aun así sale este aviso, perdón. Aún no sé leer los PDF de tu laboratorio :)',
    ],
    action: 'upload',
  },
  impossible: {
    title: ['No puedo', 'calcular tu edad'],
    text: 'Calcularte la edad con un valor así es... engañarte. Un valor así no es que sea raro, es que es imposible en una analítica de rutina.',
    steps: [
      'Si por lo que sea el valor no es correcto y te has equivocado al revisarlo, corrígelo otra vez. Si no, sube otro PDF si quieres intentarlo de nuevo.',
    ],
    warning: 'Si el valor es real, acude a un médico con urgencia.',
    action: 'correct',
    second: 'upload',
  },
  impossible_bmi: {
    title: ['¡Eso no me lo', 'esperaba!'],
    text: '¡Wow! Tienes una combinación de altura y peso tan única que no puedo calcular tu edad.',
    steps: ['¡Lo siento!'],
  },
  too_young: {
    title: ['No puedo', 'calcular tu edad'],
    text: `Los marcadores biológicos son muy distintos entre adolescentes y adultos, así que no puedo calcular tu edad. Pero mira el lado bueno: una cosa más que desbloqueas a los ${MIN_AGE} ;)`,
    steps: ['¡Te espero cuando los tengas!'],
  },
  too_old: {
    title: ['No puedo', 'calcular tu edad'],
    text: 'Los datos con los que he entrenado mi modelo no tenían gente tan longeva como tú. Te has salido de la calculadora...',
    steps: ['¡Enhorabuena! (y a seguir cumpliendo)'],
  },
  unavailable: {
    title: ['No puedo', 'calcular tu edad'],
    text: 'Ups, no consigo conectar con el servidor.',
    steps: ['Vuelve a intentarlo en unos segundos.', 'Si sigue sin funcionar, te sugiero que le des un golpe al móvil.'],
    action: 'retry',
  },
  failed: {
    title: ['No puedo', 'calcular tu edad'],
    text: 'Ups, algo ha fallado con tu analítica.',
    steps: ['Prueba con otro PDF.', 'Si sigue sin funcionar, te sugiero que le des un golpe al móvil.'],
    action: 'upload',
  },
}
