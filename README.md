# Entorno Python para LangChain / LangGraph

Instrucciones rápidas:

1. Crear y activar el virtualenv e instalar dependencias:

```bash
./venv_setup.sh
```

2. Copiar variables de entorno:

```bash
cp .env.example .env
# editar .env y poner OPENAI_API_KEY
```

3. Activar el entorno e ejecutar el ejemplo:

```bash
source .venv/bin/activate
python src/main.py
```

Notas:
- Si `langgraph` no está en PyPI, añade la línea de instalación en `requirements.txt` con `git+https://...` apuntando al repo correcto.
- Puedes añadir más dependencias a `requirements.txt` según lo necesites.
