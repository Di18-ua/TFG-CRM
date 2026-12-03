# Plan de trabajo

Desarrollo iterativo: cada iteración entrega una parte funcional completa (SQL, rutas, plantillas) y se comprueba antes de pasar a la siguiente.

## Fase 0: preparación
- [x] Repositorio, estructura de carpetas y entorno
- [x] Esquema de base de datos (MySQL 8) y script de creación
- [x] ERS redactado (ampliado durante el desarrollo)

## Iteraciones
- [x] **0. Esqueleto**: app Flask, conexión a MySQL, configuración por `.env`
- [x] **1. Usuarios**: registro, inicio y cierre de sesión, contraseñas con hash
- [x] **2. Empresas**: alta, edición, borrado, búsqueda y ficha
- [x] **3. Contactos**: gestión de contactos por empresa
- [x] **4. Oportunidades**: pipeline Kanban, etapas, importe, arrastrar y soltar
- [x] **5. Interacciones**: historial de llamadas, correos, reuniones y notas
- [x] **6. Mejoras**: múltiples pipelines, notas con fecha por oportunidad, próxima acción, panel de inicio con indicadores, rediseño visual unificado
- [x] **7. Pruebas automáticas** del flujo completo (`tests/test_flujo.py`)

## Pendiente
- [ ] Validación: pruebas de aceptación y revisión de requisitos no funcionales
- [ ] Probar con 2 o 3 usuarios reales
- [ ] Memoria del TFG

## Cambios respecto al plan inicial
- El pipeline pasó de un único tablero a varios por usuario, con selector desplegable.
- Las notas de oportunidad pasaron de un campo de texto a una lista de notas con fecha.
- Se añadieron la próxima acción en cada oportunidad y el panel de inicio.
- Las etapas se renombraron (pendiente, contactado, interesado, propuesta, ganado, perdido).
- Se descartó el seguimiento diario en Git; se hacen commits por bloques de trabajo.
