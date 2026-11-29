# Plan de trabajo

Documento vivo: se marca cada casilla al terminar y se commitea.
Requisitos de referencia: ERS (18 requisitos, 4 módulos). Cada tarea apunta a su RSW/UC.

## Flujo de trabajo (para cada requisito)
1. Leer la ficha del requisito en el ERS (flujo principal, alternativos, pruebas de aceptación).
2. Escribir la consulta SQL / función en el módulo `app/<modulo>.py`.
3. Crear la ruta Flask y su plantilla HTML.
4. Probar a mano los casos de las pruebas de aceptación del ERS.
5. Marcar la casilla en este fichero y hacer commit (`feat: <requisito>`).

Reglas: un commit por requisito, mensajes en español con prefijo `feat:`, `fix:`, `docs:`, `test:` o `chore:`. Hacer `git push` al terminar cada sesión.

## Fase 0 · Documentación (hecha)
- [x] ERS (IEEE 830 + UML)
- [x] Repositorio y estructura de carpetas
- [ ] Rellenar `docs/diagramas/*.puml` con el Anexo A del ERS

## Iteración 0 · Preparación
- [x] `db/schema.sql` con las 5 tablas (apartado 4.2 del ERS), con borrado en cascada desde empresa
- [x] Crear la BD en MySQL y cargar el esquema
- [x] `app/db.py`: función de conexión
- [x] `base.html` con barra de navegación y estilos básicos

## Iteración 1 · Acceso (RSW 1.1–1.3)
- [x] 1.1 Registrarse (UC1)
- [x] 1.2 Iniciar sesión (UC2)
- [x] 1.3 Cerrar sesión (UC3)
- [x] Proteger pantallas privadas (RN-1)

## Iteración 2 · Empresas (RSW 2.1–2.3 y 2.6)
- [x] 2.1 Crear empresa (UC4)
- [x] 2.2 Consultar y buscar empresas (UC5)
- [x] 2.3 Editar empresa (UC6)
- [x] 2.6 Eliminar empresa y sus datos en cascada (UC15)

## Iteración 3 · Contactos (RSW 2.4, 2.5 y 2.7)
- [x] 2.4 Crear contacto (UC7)
- [x] 2.5 Editar contacto (UC8)
- [x] 2.7 Eliminar contacto (UC16)

## Iteración 4 · Oportunidades (RSW 3.1–3.5)
- [ ] 3.1 Crear oportunidad (UC9)
- [ ] 3.2 Ver pipeline (UC10)
- [ ] 3.3 Cambiar de etapa (UC11)
- [ ] 3.4 Editar oportunidad (UC12)
- [ ] 3.5 Eliminar oportunidad (UC17)

## Iteración 5 · Interacciones (RSW 4.1–4.3)
- [ ] 4.1 Registrar interacción (UC13)
- [ ] 4.2 Consultar historial (UC14)
- [ ] 4.3 Eliminar interacción (UC18)

## Iteración 6 · Validación
- [ ] Ejecutar todas las pruebas de aceptación del ERS y anotar resultados
- [ ] Revisar requisitos no funcionales (seguridad, usabilidad)
- [ ] Probar el prototipo con 2–3 usuarios y anotar su opinión
- [ ] README final con instrucciones de instalación

## Memoria del TFG (en paralelo)
- [ ] Introducción y objetivos
- [ ] Análisis (resumen del ERS)
- [ ] Diseño (diagramas, base de datos)
- [ ] Implementación (una sección por iteración)
- [ ] Pruebas y resultados
- [ ] Conclusiones y trabajo futuro (ver 2.6 del ERS)
