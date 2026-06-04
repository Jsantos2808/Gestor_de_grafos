# Gestor de Grafos - Ciudades

Aplicación web en Python/Flask para gestionar grafos de ciudades y encontrar rutas más cortas usando el algoritmo de Dijkstra.

## Características

✅ **Agregar rutas** entre ciudades con distancia en km  
✅ **Tabla interactiva** de rutas registradas  
✅ **Buscar ruta más corta** entre dos ciudades  
✅ **Estadísticas** en tiempo real  
✅ **Base de datos persistente** con SQLite  
✅ **Interfaz web moderna** y responsiva  

## Requisitos

- Python 3.7+
- pip

## Instalación

1. **Clonar o descargar el proyecto**
```bash
cd GrafosCiudades
```

2. **Crear un entorno virtual** (opcional pero recomendado)
```bash
python -m venv venv
# En Windows
venv\Scripts\activate
# En macOS/Linux
source venv/bin/activate
```

3. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

## Uso

1. **Ejecutar la aplicación**
```bash
python app.py
```

2. **Abrir en el navegador**
Accede a `http://localhost:5000`

3. **Usar la aplicación**
   - **Agregar Ruta**: Ingresa ciudad origen, destino y distancia
   - **Ver Rutas**: Se mostrarán todas las rutas en la tabla
   - **Buscar Ruta**: Selecciona dos ciudades y encuentra la ruta más corta

## Estructura del Proyecto

```
GrafosCiudades/
├── app.py                 # Aplicación principal Flask
├── requirements.txt       # Dependencias Python
├── templates/
│   └── index.html        # Interfaz web (HTML/CSS/JS)
├── grafos_ciudades.db    # Base de datos SQLite (se crea automáticamente)
└── README.md
```

## API Endpoints

### GET `/api/rutas`
Obtiene todas las rutas registradas.

**Respuesta:**
```json
[
  {
    "id": 1,
    "ciudad_origen": "Madrid",
    "ciudad_destino": "Barcelona",
    "distancia": 630.0
  }
]
```

### POST `/api/rutas`
Agrega una nueva ruta.

**Body:**
```json
{
  "ciudad_origen": "Madrid",
  "ciudad_destino": "Barcelona",
  "distancia": 630
}
```

### DELETE `/api/rutas/<id>`
Elimina una ruta por ID.

### POST `/api/ruta-corta`
Encuentra la ruta más corta entre dos ciudades.

**Body:**
```json
{
  "ciudad_origen": "Madrid",
  "ciudad_destino": "Barcelona"
}
```

**Respuesta:**
```json
{
  "ruta": ["Madrid", "Valencia", "Barcelona"],
  "distancia_total": 750.5,
  "cantidad_tramos": 2
}
```

### GET `/api/ciudades`
Obtiene la lista de ciudades únicas.

### GET `/api/estadisticas`
Obtiene estadísticas del grafo.

## Tecnologías

- **Backend**: Flask
- **Base de Datos**: SQLAlchemy + SQLite
- **Grafos**: NetworkX (Dijkstra)
- **Frontend**: HTML5 + CSS3 + JavaScript vanilla

## Ejemplo de Uso

1. Agregar rutas:
   - Madrid → Barcelona: 630 km
   - Barcelona → Valencia: 360 km
   - Madrid → Valencia: 350 km

2. Buscar ruta más corta de Madrid a Barcelona
   - Resultado: Madrid → Valencia → Barcelona (710 km)
   - Frente a: Madrid → Barcelona (630 km)
   - La app seleccionará la ruta más corta disponible

## Notas

- Las ciudades se normalizan automáticamente (primera letra mayúscula)
- Se evitan rutas duplicadas (bidireccionales)
- La distancia debe ser un número positivo
- El grafo se reconstruye dinámicamente desde la BD

## Licencia

MIT
