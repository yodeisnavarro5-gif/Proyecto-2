from flask import Flask, render_template, request, redirect, url_for, flash
from models import db, Tarea, Categoria
from datetime import datetime

app = Flask(__name__)

app.config["SECRET_KEY"] = "planify123"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///planify.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


@app.route("/")
def listar():
    tareas = Tarea.query.join(Categoria).all()
    return render_template("listar.html", tareas=tareas)


@app.route("/crear", methods=["GET", "POST"])
def crear():
    categorias = Categoria.query.all()

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        descripcion = request.form.get("descripcion", "").strip()
        fecha_texto = request.form.get("fecha", "")
        categoria_id = request.form.get("categoria_id", "")

        if not nombre or not descripcion or not fecha_texto or not categoria_id:
            flash("Todos los campos son obligatorios.", "error")
            return render_template("formulario.html", tarea=None, categorias=categorias)

        if len(nombre) > 100 or len(descripcion) > 300:
            flash("El nombre o la descripción son demasiado largos.", "error")
            return render_template("formulario.html", tarea=None, categorias=categorias)

        try:
            fecha = datetime.strptime(fecha_texto, "%Y-%m-%d").date()
        except ValueError:
            flash("La fecha ingresada no es válida.", "error")
            return render_template("formulario.html", tarea=None, categorias=categorias)

        categoria = db.session.get(Categoria, int(categoria_id)) if categoria_id.isdigit() else None

        if categoria is None:
            flash("Selecciona una categoría válida.", "error")
            return render_template("formulario.html", tarea=None, categorias=categorias)

        tarea = Tarea(
            nombre=nombre,
            descripcion=descripcion,
            fecha=fecha,
            estado="Pendiente",
            categoria_id=categoria.id
        )

        db.session.add(tarea)
        db.session.commit()

        flash("Tarea agregada correctamente.", "success")
        return redirect(url_for("listar"))

    return render_template("formulario.html", tarea=None, categorias=categorias)


@app.route("/detalle/<int:id>")
def detalle(id):
    tarea = Tarea.query.get_or_404(id)
    return render_template("detalle.html", tarea=tarea)


@app.route("/actualizar/<int:id>", methods=["GET", "POST"])
def actualizar(id):
    tarea = Tarea.query.get_or_404(id)
    categorias = Categoria.query.all()

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        descripcion = request.form.get("descripcion", "").strip()
        fecha_texto = request.form.get("fecha", "")
        categoria_id = request.form.get("categoria_id", "")

        if not nombre or not descripcion or not fecha_texto or not categoria_id:
            flash("Todos los campos son obligatorios.", "error")
            return render_template("formulario.html", tarea=tarea, categorias=categorias)

        if len(nombre) > 100 or len(descripcion) > 300:
            flash("El nombre o la descripción son demasiado largos.", "error")
            return render_template("formulario.html", tarea=tarea, categorias=categorias)

        try:
            fecha = datetime.strptime(fecha_texto, "%Y-%m-%d").date()
        except ValueError:
            flash("La fecha ingresada no es válida.", "error")
            return render_template("formulario.html", tarea=tarea, categorias=categorias)

        categoria = db.session.get(Categoria, int(categoria_id)) if categoria_id.isdigit() else None

        if categoria is None:
            flash("Selecciona una categoría válida.", "error")
            return render_template("formulario.html", tarea=tarea, categorias=categorias)

        tarea.nombre = nombre
        tarea.descripcion = descripcion
        tarea.fecha = fecha
        tarea.categoria_id = categoria.id

        db.session.commit()

        flash("Tarea actualizada correctamente.", "success")
        return redirect(url_for("detalle", id=tarea.id))

    return render_template("formulario.html", tarea=tarea, categorias=categorias)


@app.route("/completar/<int:id>", methods=["POST"])
def completar(id):
    tarea = Tarea.query.get_or_404(id)

    if tarea.estado == "Pendiente":
        tarea.estado = "Completada"
    else:
        tarea.estado = "Pendiente"

    db.session.commit()

    flash("Estado de la tarea actualizado.", "success")
    return redirect(url_for("detalle", id=id))


@app.route("/eliminar/<int:id>", methods=["POST"])
def eliminar(id):
    tarea = Tarea.query.get_or_404(id)

    db.session.delete(tarea)
    db.session.commit()

    flash("Tarea eliminada correctamente.", "success")
    return redirect(url_for("listar"))


with app.app_context():
    db.create_all()

    if Categoria.query.count() == 0:
        categorias = ["Estudio", "Trabajo", "Personal", "Compras", "Otros"]

        for nombre in categorias:
            db.session.add(Categoria(nombre=nombre))

        db.session.commit()


if __name__ == "__main__":
    app.run(debug=True)