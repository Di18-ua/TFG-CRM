# CRM web para pymes y autónomos

TFG del Grado en Ingeniería Informática (Universidad de Alicante).
**Diseño y desarrollo de un sistema CRM web para pymes y autónomos.**

- Autor: Dan Iatchenko
- Tutor: José Ignacio Abreu Salas

## Qué es

Aplicación web sencilla para que un autónomo o una pyme gestione su cartera de clientes y su actividad comercial:

- **Empresas**: alta, edición, búsqueda y ficha completa (contactos, oportunidades e historial).
- **Contactos**: personas asociadas a cada empresa.
- **Oportunidades**: seguimiento comercial en pipelines tipo Kanban (pendiente, contactado, interesado, propuesta, ganado, perdido), con arrastrar y soltar, notas con fecha y próxima acción.
- **Interacciones**: registro de llamadas, correos, reuniones y notas.
- **Inicio**: panel con indicadores, acciones próximas, resumen por pipeline y embudo.
- **Usuarios**: registro e inicio de sesión; cada usuario solo ve sus propios datos.

## Stack

Python 3 · Flask · Jinja2 · HTML/CSS (con algo de JavaScript) · MySQL 8

## Estructura

```
app/        Aplicación Flask (blueprints, plantillas, estáticos)
db/         Esquema SQL, script de creación y migraciones
docs/       ERS, plan de trabajo y diagramas
tests/      Prueba automática del flujo completo
config.py   Configuración
run.py      Punto de entrada
```

## Puesta en marcha

```bash
python -m venv venv
venv\Scripts\activate            # Windows  (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env           # y rellenar SECRET_KEY y datos de MySQL
python db/init_db.py             # crea la base de datos y las tablas
python run.py                    # http://127.0.0.1:5000
```

## Pruebas

```bash
python tests/test_flujo.py
```

Recorre el flujo completo (registro, empresas, contactos, pipelines, oportunidades, notas, interacciones y aislamiento entre usuarios) usando una base SQLite temporal, sin tocar MySQL.

## Estado

Funcionalidad completa según el ERS (18 requisitos funcionales, 4 módulos). Pendiente: validación con usuarios y memoria.
