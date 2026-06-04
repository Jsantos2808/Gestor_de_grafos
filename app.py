from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import networkx as nx
from datetime import datetime
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///grafos_ciudades.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Modelo de datos
class Ruta(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ciudad_origen = db.Column(db.String(100), nullable=False)
    ciudad_destino = db.Column(db.String(100), nullable=False)
    distancia = db.Column(db.Float, nullable=False)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'ciudad_origen': self.ciudad_origen,
            'ciudad_destino': self.ciudad_destino,
            'distancia': self.distancia
        }

# Crear tablas
with app.app_context():
    db.create_all()

def construir_grafo():
    """Construye el grafo a partir de las rutas en la base de datos"""
    G = nx.Graph()
    rutas = Ruta.query.all()
    for ruta in rutas:
        G.add_edge(ruta.ciudad_origen, ruta.ciudad_destino, weight=ruta.distancia)
    return G

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/rutas', methods=['GET'])
def get_rutas():
    """Obtiene todas las rutas registradas"""
    rutas = Ruta.query.all()
    return jsonify([ruta.to_dict() for ruta in rutas])

@app.route('/api/rutas', methods=['POST'])
def agregar_ruta():
    """Agrega una nueva ruta"""
    data = request.json
    
    if not all(k in data for k in ['ciudad_origen', 'ciudad_destino', 'distancia']):
        return jsonify({'error': 'Datos incompletos'}), 400
    
    try:
        distancia = float(data['distancia'])
        if distancia <= 0:
            return jsonify({'error': 'La distancia debe ser positiva'}), 400
    except ValueError:
        return jsonify({'error': 'Distancia inválida'}), 400
    
    ciudad_origen = data['ciudad_origen'].strip().title()
    ciudad_destino = data['ciudad_destino'].strip().title()
    
    if ciudad_origen == ciudad_destino:
        return jsonify({'error': 'Las ciudades no pueden ser iguales'}), 400
    
    # Evitar duplicados (rutas bidireccionales)
    ruta_existente = Ruta.query.filter(
        ((Ruta.ciudad_origen == ciudad_origen) & (Ruta.ciudad_destino == ciudad_destino)) |
        ((Ruta.ciudad_origen == ciudad_destino) & (Ruta.ciudad_destino == ciudad_origen))
    ).first()
    
    if ruta_existente:
        return jsonify({'error': 'Esta ruta ya existe'}), 400
    
    ruta = Ruta(
        ciudad_origen=ciudad_origen,
        ciudad_destino=ciudad_destino,
        distancia=distancia
    )
    db.session.add(ruta)
    db.session.commit()
    
    return jsonify(ruta.to_dict()), 201

@app.route('/api/rutas/<int:id>', methods=['DELETE'])
def eliminar_ruta(id):
    """Elimina una ruta"""
    ruta = Ruta.query.get(id)
    if not ruta:
        return jsonify({'error': 'Ruta no encontrada'}), 404
    
    db.session.delete(ruta)
    db.session.commit()
    return '', 204

@app.route('/api/ruta-corta', methods=['POST'])
def ruta_corta():
    """Encuentra la ruta más corta entre dos ciudades"""
    data = request.json
    
    if not all(k in data for k in ['ciudad_origen', 'ciudad_destino']):
        return jsonify({'error': 'Datos incompletos'}), 400
    
    ciudad_origen = data['ciudad_origen'].strip().title()
    ciudad_destino = data['ciudad_destino'].strip().title()
    
    G = construir_grafo()
    
    if ciudad_origen not in G or ciudad_destino not in G:
        return jsonify({'error': 'Una o ambas ciudades no existen'}), 404
    
    try:
        distancia = nx.shortest_path_length(G, ciudad_origen, ciudad_destino, weight='weight')
        ruta = nx.shortest_path(G, ciudad_origen, ciudad_destino, weight='weight')
        
        return jsonify({
            'ruta': ruta,
            'distancia_total': round(distancia, 2),
            'cantidad_tramos': len(ruta) - 1
        })
    except nx.NetworkXNoPath:
        return jsonify({'error': 'No hay ruta conectada entre estas ciudades'}), 404

@app.route('/api/ciudades', methods=['GET'])
def get_ciudades():
    """Obtiene la lista de ciudades únicas"""
    rutas = Ruta.query.all()
    ciudades = set()
    for ruta in rutas:
        ciudades.add(ruta.ciudad_origen)
        ciudades.add(ruta.ciudad_destino)
    return jsonify(sorted(list(ciudades)))

@app.route('/api/estadisticas', methods=['GET'])
def get_estadisticas():
    """Obtiene estadísticas del grafo"""
    rutas = Ruta.query.all()
    G = construir_grafo()
    
    return jsonify({
        'total_rutas': len(rutas),
        'total_ciudades': G.number_of_nodes(),
        'distancia_total': sum(ruta.distancia for ruta in rutas),
        'distancia_promedio': round(sum(ruta.distancia for ruta in rutas) / len(rutas), 2) if rutas else 0
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
