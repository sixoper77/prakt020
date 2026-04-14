from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func
from datetime import datetime

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///pizzeria.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

class Category(db.Model):
    __tablename__ = "categories"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    menu_items = db.relationship("MenuItem", backref="category", lazy=True)

class MenuItem(db.Model):
    __tablename__ = "menu_items"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    weight = db.Column(db.Integer, nullable=False)  
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)
    orders = db.relationship("Order", backref="menu_item", lazy=True)

class Order(db.Model):
    __tablename__ = "orders"
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    client = db.Column(db.String(100), nullable=False)
    menu_item_id = db.Column(db.Integer, db.ForeignKey("menu_items.id"), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)

with app.app_context():
    db.create_all()
    if not Category.query.first():
        c1 = Category(name="Піца", description="Традиційна італійська піца")
        c2 = Category(name="Напої", description="Холодні та гарячі напої")
        c3 = Category(name="Салати", description="Свіжі салати")
        c4 = Category(name="Десерти", description="Солодощі")
        c5 = Category(name="Закуски", description="Гарячі закуски")
        db.session.add_all([c1, c2, c3, c4, c5])
        db.session.commit()

        m1 = MenuItem(name="Маргарита", price=150.0, weight=400, category_id=c1.id)
        m2 = MenuItem(name="Пепероні", price=180.0, weight=450, category_id=c1.id)
        m3 = MenuItem(name="Кока-Кола", price=40.0, weight=500, category_id=c2.id)
        m4 = MenuItem(name="Цезар", price=120.0, weight=250, category_id=c3.id)
        m5 = MenuItem(name="Тірамісу", price=90.0, weight=150, category_id=c4.id)
        db.session.add_all([m1, m2, m3, m4, m5])
        db.session.commit()

        o1 = Order(
            client="Олександр",
            menu_item_id=m1.id,
            quantity=2,
            total_amount=m1.price * 2,
        )
        o2 = Order(
            client="Марія", menu_item_id=m2.id, quantity=1, total_amount=m2.price * 1
        )
        o3 = Order(
            client="Іван", menu_item_id=m3.id, quantity=3, total_amount=m3.price * 3
        )
        o4 = Order(
            client="Олена", menu_item_id=m4.id, quantity=1, total_amount=m4.price * 1
        )
        o5 = Order(
            client="Петро", menu_item_id=m5.id, quantity=2, total_amount=m5.price * 2
        )
        db.session.add_all([o1, o2, o3, o4, o5])
        db.session.commit()

@app.route("/")
def index():
    total_categories = db.session.query(func.count(Category.id)).scalar()
    total_items = db.session.query(func.count(MenuItem.id)).scalar()
    total_orders = db.session.query(func.count(Order.id)).scalar()
    total_revenue = db.session.query(func.sum(Order.total_amount)).scalar() or 0

    return render_template(
        "index.html",
        tc=total_categories,
        ti=total_items,
        to=total_orders,
        tr=total_revenue,
    )

@app.route("/menu")
def menu_list():
    search = request.args.get("search", "")
    page = request.args.get("page", 1, type=int)

    query = MenuItem.query
    if search:
        query = query.filter(MenuItem.name.ilike(f"%{search}%"))

    pagination = query.paginate(page=page, per_page=3, error_out=False)
    return render_template("menu.html", pagination=pagination, search=search)

@app.route("/menu/<int:id>")
def menu_detail(id):
    item = MenuItem.query.get_or_404(id)
    return render_template("menu_detail.html", item=item)

@app.route("/menu/create", methods=["GET", "POST"])
def menu_create():
    if request.method == "POST":
        name = request.form["name"]
        price = float(request.form["price"])
        weight = int(request.form["weight"])
        category_id = int(request.form["category_id"])

        new_item = MenuItem(
            name=name, price=price, weight=weight, category_id=category_id
        )
        db.session.add(new_item)
        db.session.commit()
        return redirect(url_for("menu_list"))

    categories = Category.query.all()
    return render_template("menu_form.html", categories=categories, item=None)

@app.route("/menu/<int:id>/edit", methods=["GET", "POST"])
def menu_edit(id):
    item = MenuItem.query.get_or_404(id)
    if request.method == "POST":
        item.name = request.form["name"]
        item.price = float(request.form["price"])
        item.weight = int(request.form["weight"])
        item.category_id = int(request.form["category_id"])
        db.session.commit()
        return redirect(url_for("menu_list"))

    categories = Category.query.all()
    return render_template("menu_form.html", categories=categories, item=item)

@app.route("/menu/<int:id>/delete", methods=["POST"])
def menu_delete(id):
    item = MenuItem.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    return redirect(url_for("menu_list"))

if __name__ == "__main__":
    app.run(debug=True)