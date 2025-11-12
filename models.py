from flask_sqlalchemy import SQLAlchemy

# create the SQLAlchemy object here to avoid circular imports
db = SQLAlchemy()


class Vehiculo(db.Model):
    __tablename__ = 'vehiculos'
    id = db.Column(db.Integer, primary_key=True)
    placas = db.Column(db.String(32), unique=True, nullable=False)
    modelo = db.Column(db.String(128))
    conductor_asignado = db.Column(db.String(128))

    viajes = db.relationship('Viaje', backref='vehiculo', lazy='dynamic')
    mantenimientos = db.relationship('Mantenimiento', backref='vehiculo', lazy='dynamic')

    def __repr__(self):
        return f'<Vehiculo {self.placas}>'


class Viaje(db.Model):
    __tablename__ = 'viajes'
    id = db.Column(db.Integer, primary_key=True)
    vehiculo_id = db.Column(db.Integer, db.ForeignKey('vehiculos.id'), nullable=False)
    fecha = db.Column(db.DateTime, nullable=False)
    destino = db.Column(db.String(256))
    km_inicial = db.Column(db.Float)
    km_final = db.Column(db.Float)
    combustible_usado = db.Column(db.Float)

    def __repr__(self):
        return f'<Viaje {self.id} veh={self.vehiculo_id}>'


class Mantenimiento(db.Model):
    __tablename__ = 'mantenimientos'
    id = db.Column(db.Integer, primary_key=True)
    vehiculo_id = db.Column(db.Integer, db.ForeignKey('vehiculos.id'), nullable=False)
    fecha = db.Column(db.DateTime, nullable=False)
    tipo = db.Column(db.String(128))
    costo = db.Column(db.Float, default=0)
    observaciones = db.Column(db.Text)

    def __repr__(self):
        return f'<Mantenimiento {self.id} veh={self.vehiculo_id}>'
