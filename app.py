from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = "markitdown-secret-key"

PRODUCTS = [
    {"id": 1, "name": "Markdown Editor Pro", "price": 29.99, "description": "Professional markdown editing suite"},
    {"id": 2, "name": "Syntax Theme Pack", "price": 9.99, "description": "20 beautiful syntax highlighting themes"},
    {"id": 3, "name": "Export Bundle", "price": 14.99, "description": "Export to PDF, DOCX, and HTML"},
]


def get_cart():
    return session.get("cart", {})


def get_cart_total(cart):
    total = 0.0
    for product_id, qty in cart.items():
        product = next((p for p in PRODUCTS if str(p["id"]) == str(product_id)), None)
        if product:
            total += product["price"] * qty
    return round(total, 2)


@app.route("/")
def index():
    return render_template("index.html", products=PRODUCTS)


@app.route("/cart/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    cart = get_cart()
    key = str(product_id)
    cart[key] = cart.get(key, 0) + 1
    session["cart"] = cart
    flash("Item added to cart.")
    return redirect(url_for("index"))


@app.route("/cart")
def cart():
    cart = get_cart()
    items = []
    for product_id, qty in cart.items():
        product = next((p for p in PRODUCTS if str(p["id"]) == str(product_id)), None)
        if product:
            items.append({**product, "qty": qty, "subtotal": round(product["price"] * qty, 2)})
    total = get_cart_total(cart)
    return render_template("cart.html", items=items, total=total)


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    cart = get_cart()
    if not cart:
        flash("Your cart is empty.")
        return redirect(url_for("index"))

    items = []
    for product_id, qty in cart.items():
        product = next((p for p in PRODUCTS if str(p["id"]) == str(product_id)), None)
        if product:
            items.append({**product, "qty": qty, "subtotal": round(product["price"] * qty, 2)})
    total = get_cart_total(cart)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        address = request.form.get("address", "").strip()
        card_number = request.form.get("card_number", "").strip()

        errors = []
        if not name:
            errors.append("Full name is required.")
        if not email or "@" not in email:
            errors.append("A valid email address is required.")
        if not address:
            errors.append("Shipping address is required.")
        if not card_number or len(card_number.replace(" ", "")) < 13:
            errors.append("A valid card number is required.")

        if errors:
            for error in errors:
                flash(error)
            return render_template("checkout.html", items=items, total=total)

        order = {
            "name": name,
            "email": email,
            "address": address,
            "items": items,
            "total": total,
        }
        session["cart"] = {}
        session["last_order"] = order
        return redirect(url_for("order_confirmation"))

    return render_template("checkout.html", items=items, total=total)


@app.route("/order/confirmation")
def order_confirmation():
    order = session.get("last_order")
    if not order:
        return redirect(url_for("index"))
    return render_template("confirmation.html", order=order)


if __name__ == "__main__":
    app.run(debug=True)
