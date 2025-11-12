from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret')
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL') or \
    'sqlite:///' + os.path.join(basedir, 'vehiculos.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# import db and models from models.py (db is instantiated there to avoid circular imports)
from models import db, Vehiculo, Viaje, Mantenimiento

# initialize db with app
db.init_app(app)


# create tables at startup (Flask 3 removed before_first_request)
with app.app_context():
    db.create_all()


@app.route('/')
def index():
    vehiculos = Vehiculo.query.order_by(Vehiculo.id).all()
    viajes = Viaje.query.order_by(Viaje.fecha.desc()).limit(20).all()
    mantenimientos = Mantenimiento.query.order_by(Mantenimiento.fecha.desc()).limit(20).all()

    # basic stats
    total_trips = Viaje.query.count()
    total_maint_cost = db.session.query(db.func.coalesce(db.func.sum(Mantenimiento.costo), 0)).scalar()

    return render_template('index.html', vehiculos=vehiculos, viajes=viajes,
                           mantenimientos=mantenimientos, total_trips=total_trips,
                           total_maint_cost=total_maint_cost)


@app.route('/add_vehicle', methods=['POST'])
def add_vehicle():
    placas = request.form.get('placas')
    modelo = request.form.get('modelo')
    conductor = request.form.get('conductor')
    if not placas:
        flash('Placas es obligatorio', 'danger')
        return redirect(url_for('index'))

    v = Vehiculo(placas=placas.strip().upper(), modelo=modelo, conductor_asignado=conductor)
    db.session.add(v)
    db.session.commit()
    flash('Vehículo agregado', 'success')
    return redirect(url_for('index'))


@app.route('/add_trip', methods=['POST'])
def add_trip():
    try:
        vehiculo_id = int(request.form.get('vehiculo_id'))
    except (TypeError, ValueError):
        flash('Seleccione un vehículo válido', 'danger')
        return redirect(url_for('index'))

    fecha_str = request.form.get('fecha')
    fecha = datetime.strptime(fecha_str, '%Y-%m-%d') if fecha_str else datetime.utcnow()
    destino = request.form.get('destino')
    km_inicial = float(request.form.get('km_inicial') or 0)
    km_final = float(request.form.get('km_final') or 0)
    combustible = float(request.form.get('combustible_usado') or 0)

    viaje = Viaje(vehiculo_id=vehiculo_id, fecha=fecha, destino=destino,
                  km_inicial=km_inicial, km_final=km_final, combustible_usado=combustible)
    db.session.add(viaje)
    db.session.commit()
    flash('Viaje registrado', 'success')
    return redirect(url_for('index'))


@app.route('/add_maintenance', methods=['POST'])
def add_maintenance():
    try:
        vehiculo_id = int(request.form.get('vehiculo_id'))
    except (TypeError, ValueError):
        flash('Seleccione un vehículo válido', 'danger')
        return redirect(url_for('index'))

    fecha_str = request.form.get('fecha')
    fecha = datetime.strptime(fecha_str, '%Y-%m-%d') if fecha_str else datetime.utcnow()
    tipo = request.form.get('tipo')
    try:
        costo = float(request.form.get('costo') or 0)
    except ValueError:
        costo = 0
    observaciones = request.form.get('observaciones')

    m = Mantenimiento(vehiculo_id=vehiculo_id, fecha=fecha, tipo=tipo, costo=costo, observaciones=observaciones)
    db.session.add(m)
    db.session.commit()
    flash('Mantenimiento registrado', 'success')
    return redirect(url_for('index'))


@app.route('/vehicle/<int:vehiculo_id>')
def vehicle_detail(vehiculo_id):
    v = Vehiculo.query.get_or_404(vehiculo_id)
    viajes = Viaje.query.filter_by(vehiculo_id=vehiculo_id).order_by(Viaje.fecha.desc()).all()
    mantenimientos = Mantenimiento.query.filter_by(vehiculo_id=vehiculo_id).order_by(Mantenimiento.fecha.desc()).all()
    total_km = sum([(t.km_final - t.km_inicial) for t in viajes if t.km_final and t.km_inicial])
    total_maint_cost = sum([m.costo for m in mantenimientos])
    return render_template('index.html', vehiculos=Vehiculo.query.all(), viajes=viajes,
                           mantenimientos=mantenimientos, selected_vehicle=v,
                           total_trips=Viaje.query.count(), total_maint_cost=total_maint_cost,
                           total_km=total_km)


@app.route('/report')
def report():
    # simple report: per vehicle totals
    vehiculos = Vehiculo.query.all()
    report_data = []
    for v in vehiculos:
        trips = Viaje.query.filter_by(vehiculo_id=v.id).all()
        maints = Mantenimiento.query.filter_by(vehiculo_id=v.id).all()
        total_km = sum([(t.km_final - t.km_inicial) for t in trips if t.km_final and t.km_inicial])
        total_maint = sum([m.costo for m in maints])
        report_data.append({'vehiculo': v, 'trips': len(trips), 'total_km': total_km, 'total_maint': total_maint})

    return render_template('index.html', report_data=report_data, vehiculos=vehiculos,
                           viajes=Viaje.query.limit(20).all(), mantenimientos=Mantenimiento.query.limit(20).all())


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
