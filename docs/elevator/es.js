import "../assets/settings.js";
import { spanish } from "../assets/language.js";

spanish({
  // Page
  "Elevator dynamics discovery | Live model": "Dinámica de un ascensor | Modelo en vivo",
  "Live digital twins": "Gemelos digitales en vivo",
  "Other live models": "Otros modelos en vivo",
  "Turbofan predictive maintenance": "Mantenimiento predictivo de un turbofán",
  "Air filter health monitor": "Estado del filtro de aire",
  "Elevator dynamics discovery": "Dinámica de un ascensor",
  "SINDy, sparse identification of nonlinear dynamics, finds the equations of motion of an elevator from a phone recording. This page solves them and compares the result with the real trip.":
    "SINDy, la identificación dispersa de dinámicas no lineales, encuentra las ecuaciones de movimiento de un ascensor a partir de una grabación del móvil. Esta página las resuelve y compara el resultado con el viaje real.",
  "Trip replay": "Reproducción del viaje",
  "Time": "Tiempo",
  "Trip": "Viaje",
  "Ascent, 7.7 m": "Subida, 7,7 m",
  "Descent, 8.8 m": "Bajada, 8,8 m",
  "Equations, by number of terms": "Ecuaciones, por número de términos",
  "Start from": "Empieza",
  "Motion": "En marcha",
  "Rest": "En reposo",
  "Change in initial speed": "Cambio de velocidad inicial",
  "Velocity": "Velocidad",
  "Change in height each second, from the barometer of the phone.": "Cambio de altura en cada segundo, según el barómetro del móvil.",
  "SINDy starts from a list of possible terms and drops the ones below a threshold. A model passes if its error stays under 10% of the range in height and 15% in velocity. The one with the fewest terms was kept. Errors are root mean squares.":
    "SINDy parte de una lista de términos posibles y descarta los que quedan por debajo de un umbral. Un modelo cumple si su error no llega al 10 % del rango en altura ni al 15 % en velocidad. Se eligió el que tiene menos términos. Los errores son medias cuadráticas.",
  "Each trip has 12 or 14 points and there is no third trip for testing, so the equations describe two recordings and not the elevator in general. The shafts are drawn to scale, with a cab of assumed size.":
    "Cada viaje tiene 12 o 14 puntos y no hay un tercer viaje para probar, así que las ecuaciones describen dos grabaciones y no el ascensor en general. Los huecos están dibujados a escala, con un tamaño de cabina supuesto.",
  "The motor decides when to start and brake, and height and velocity do not contain that order. Start the ascent from rest to see the model leave too early.":
    "El motor decide cuándo arrancar y frenar, y la altura y la velocidad no contienen esa orden. Empieza la subida en reposo para ver que el modelo sale demasiado pronto.",
  "All candidates": "Todas las opciones",
  "Two trips recorded with the barometer of a phone.": "Dos viajes grabados con el barómetro de un móvil.",

  // Figures, charts and table
  "Elevator shafts, to scale, with the measured cab next to the cab simulated with the equations. The arrow keys turn them.":
    "Huecos de ascensor, a escala, con la cabina medida junto a la simulada con las ecuaciones. Las flechas del teclado los giran.",
  "Drag to turn them": "Arrastra para girarlos",
  "Elevator shafts with the measured cab next to the cab simulated with the equations": "Huecos de ascensor con la cabina medida junto a la simulada con las ecuaciones",
  "Measured": "Medido",
  "Equations": "Ecuaciones",
  "Height error": "Error de altura",
  "Velocity error": "Error de velocidad",
  "Error limits": "Límites de error",
  "Terms": "Términos",
  "Diverges": "Diverge",
  "diverges": "diverge",
  "Passed": "Cumple",
  "Not passed": "No cumple",
  "kept": "elegida", "selected option": "opción elegida",
  "passes": "cumple",
  "does not pass": "no cumple",
  "Height, m": "Altura, m",
  "Velocity, m/s": "Velocidad, m/s",
  "{quantity}: measured and integrated": "{quantity}: medida e integrada",
  "Second of the trip": "Segundo del viaje",
  "Degree {degree}": "Grado {degree}",
  "Degree {degree}, threshold {threshold}. Shaded options pass the limits when the trip starts in motion, with no speed change.":
    "Grado {degree}, umbral {threshold}. Las opciones sombreadas cumplen los límites si el viaje empieza en marcha y sin cambio de velocidad.",
  "Degree {degree}, threshold {threshold}: 1 term, {result}": "Grado {degree}, umbral {threshold}: 1 término, {result}",
  "Degree {degree}, threshold {threshold}: {terms} terms, {result}": "Grado {degree}, umbral {threshold}: {terms} términos, {result}",
  "Degree, threshold": "Grado; umbral",
  "Height": "Altura",
  "Result": "Resultado",
});
