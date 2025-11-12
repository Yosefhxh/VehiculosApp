# Vehículos - Control de Flotilla (Flask)

Aplicación sencilla para registrar vehículos, viajes y mantenimientos.

Estructura mínima:

- `app.py` - aplicación Flask y rutas
- `models.py` - modelos SQLAlchemy
- `templates/index.html` - interfaz básica con Bootstrap
- `requirements.txt` - dependencias
- `Procfile` - gunicorn entry (para Elastic Beanstalk / Heroku)

Cómo ejecutar localmente:

1. Crear un entorno virtual e instalar dependencias:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Ejecutar la app:

```bash
python app.py
```

La aplicación usa SQLite por defecto (`vehiculos.db`). Para producción, configure `DATABASE_URL`.

Próximos pasos sugeridos:
- Añadir autenticación y roles (Admin / Usuario)
- Añadir validaciones más completas en formularios
- Preparar despliegue en Elastic Beanstalk (archivo `.ebextensions` y `Dockerrun` o usar gunicorn)
