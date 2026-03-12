# FocusTracker — Contexto del Proyecto

## Visión general

Plataforma personal de ejecución y productividad que mide **tiempo real de trabajo y nivel de foco**, no solo gestión de tareas.

Concepto central:
```
Intention → Execution → Distraction
```

El objetivo final es un "fitness tracker del foco mental" que mida:
- Planned Work vs Actual Execution vs Distractions
- Focus Time / Distraction Time / Deep Work Score

---

## Arquitectura general

```
Web App (Lovable) — ya construida
      │
      │ HTTP (llamadas a servidor local)
      │
Servidor local Python (Flask)  ← este es el proyecto a construir
      │
      ├── Cámara web (OpenCV + MediaPipe + YOLOv8)
      │     ├── Detecta teléfono visible en cámara
      │     └── Detecta cabeza girada (head rotation > 30°)
      │
      └── Backend / Supabase
            └── Almacena métricas de sesión
```

---

## Web App (ya implementada en Lovable)

### Concepto principal: Focus Areas

En vez de tareas, el sistema usa Focus Areas con:
- `weekly_target_hours`
- `logged_hours`
- `remaining_hours`
- `sessions`
- `insights`

### Flujo principal
1. Usuario define focos semanales (ej: SaaS → 30h, Agency → 15h)
2. Inicia sesión de trabajo desde la web
3. Timer registra el tiempo
4. Al terminar, agrega comentarios
5. IA genera insights

### Dashboard estilo Monday.com
```
Focus Area | Target | Logged | Remaining | Action
SaaS       | 30h    | 12h    | 18h       | Start Session
Agency     | 15h    | 4h     | 11h       | Start Session
```

---

## Script Python — Detección de distracciones (a construir)

### Decisión de arquitectura

La app móvil iOS fue descartada por ahora (requiere Apple Developer Account $99/año + Xcode en Mac).

**Solución elegida:** script Python local que usa la cámara web de la laptop para detectar distracciones visualmente.

### Por qué funciona
- El teléfono no siempre es visible desde la cámara (está en el escritorio)
- Por eso se combina detección de teléfono + head rotation
- No necesita precisión del 99%, solo sirve como señal útil

### Señales de detección

| Señal | Método | Precisión esperada |
|---|---|---|
| Teléfono visible en cámara | YOLOv8 (detección de objetos) | ~85–90% |
| Cabeza girada / no mirando pantalla | MediaPipe Face Mesh (head rotation > 30°) | ~75–85% |
| Se levantó del escritorio | MediaPipe Pose | ~95% |

### Stack técnico
```
opencv-python   — captura de cámara
mediapipe       — face mesh + pose detection
ultralytics     — YOLOv8 para detección de teléfono
flask           — servidor local HTTP
requests        — enviar métricas al backend
```

---

## Flujo de integración web ↔ script local

### 1. Web inicia sesión
```
POST http://localhost:5000/start-session
{ "session_id": "abc123" }
```
→ Script arranca cámara, empieza a loggear eventos en memoria

### 2. Script corre en background
```
Mientras sesión activa:
  - Analiza cada frame
  - Loggea timestamps de eventos de distracción
  - No manda nada todavía, solo acumula
```

### 3. Web termina sesión
```
POST http://localhost:5000/end-session
{ "session_id": "abc123" }
```
→ Script cierra cámara, procesa todo lo acumulado, envía resumen al backend

### Payload que se envía al backend
```json
{
  "session_id": "abc123",
  "duration_seconds": 7200,
  "distraction_events": [
    { "type": "phone_detected", "timestamp": "14:23", "duration_seconds": 45 },
    { "type": "looking_away",   "timestamp": "15:01", "duration_seconds": 120 }
  ],
  "total_distraction_seconds": 1840,
  "focus_score": 74
}
```

### Output final en la web
```
Session Duration: 4h

Teléfono detectado:   8 veces  (12 min)
Mirada desviada:     31 veces  (24 min)

Tiempo efectivo: 3h 24m
```

---

## Estructura del proyecto a construir

```
focus-tracker-vision/
├── CLAUDE.md               ← este archivo
├── main.py                 ← entry point del servidor Flask
├── server/
│   ├── app.py              ← Flask routes (/start-session, /end-session)
│   └── session_manager.py  ← manejo de estado de sesión activa
├── vision/
│   ├── camera.py           ← captura de cámara con OpenCV
│   ├── phone_detector.py   ← YOLOv8 detección de teléfono
│   └── gaze_detector.py    ← MediaPipe head rotation
├── tracking/
│   └── distraction_logger.py ← acumula eventos durante sesión
├── api/
│   └── backend_client.py   ← envía métricas al backend de Lovable
├── requirements.txt
└── config.py               ← URL del backend, thresholds, etc.
```

---

## Roadmap de iteraciones

### Iteración 1 — Servidor local + integración web
- Flask server con `/start-session` y `/end-session`
- La web puede iniciar y terminar sesiones
- Sin cámara aún, solo confirmar que el flujo funciona

### Iteración 2 — Detección básica (teléfono)
- Integrar YOLOv8 para detectar teléfono en cámara
- Loggear eventos con timestamp

### Iteración 3 — Head rotation (gaze básico)
- Integrar MediaPipe Face Mesh
- Detectar cuando la cabeza gira más de 30°

### Iteración 4 — Procesamiento y envío de métricas
- Al terminar sesión, calcular `focus_score`
- Enviar resumen al backend de Lovable

### Iteración 5 — Refinamiento
- Calibración opcional al inicio de sesión
- Ajuste de thresholds según condiciones de luz
- UI de estado (systray o ventana pequeña)

---

## Notas importantes

- El script corre **localmente en la laptop** del usuario, no en ningún servidor
- La cámara solo se activa durante sesiones de trabajo activas
- Los frames de video **nunca salen de la laptop** — solo se envían métricas procesadas
- El usuario trabaja siempre en el mismo escritorio (condiciones consistentes)
- Windows como sistema operativo de desarrollo