# CRM web para pymes y autónomos

TFG – Grado en Ingeniería Informática, Universidad de Alicante.
**Diseño y desarrollo de un sistema CRM web para pymes y autónomos.**

- Autor: Dan
- Tutor: José Ignacio Abreu Salas

## Qué es
CRM web sencillo para gestionar empresas, contactos, oportunidades de venta (pipeline) e interacciones.

## Stack
- Python 3 + Flask
- HTML + CSS (plantillas Jinja2)
- MySQL 8

## Estructura
```
app/        código de la aplicación (blueprints, plantillas, estáticos)
db/         esquema SQL de la base de datos
docs/       ERS (IEEE 830 + UML) y diagramas
tests/      pruebas de aceptación
config.py   configuración
run.py      punto de entrada
```

## Puesta en marcha
```
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
copy .env.example .env       # y rellenar los datos de MySQL
python run.py
```

## Estado
En desarrollo. Ver `docs/` para la especificación de requisitos.
