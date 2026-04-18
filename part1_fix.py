from flask import Flask, request, jsonify
from decimal import Decimal, InvalidOperation
from sqlalchemy.exc import IntegrityError

app = Flask(__name__)


def validate_product_input(data):
    errors = []

    if not data.get("name"):
        errors.append("name is required")

    if not data.get("sku"):
        errors.append("sku is required")

    if "price" not in data:
        errors.append("price is required")
    else:
        try:
            Decimal(str(data["price"]))
        except (InvalidOperation, TypeError):
            errors.append("price must be a valid decimal")

    if "initial_quantity" in data:
        try:
            if int(data["initial_quantity"]) < 0:
                errors.append("initial_quantity cannot be negative")
        except:
            errors.append("initial_quantity must be an integer")

    return errors


@app.route('/api/products', methods=['POST'])
def create_product():
    data = request.json or {}

    errors = validate_product_input(data)
    if errors:
        return {"errors": errors}, 400

    try:
        price = Decimal(str(data["price"]))

        product = Product(
            name=data["name"],
            sku=data["sku"],
            price=price
        )

        db.session.add(product)
        db.session.flush()

        if data.get("warehouse_id") and data.get("initial_quantity") is not None:
            inventory = Inventory(
                product_id=product.id,
                warehouse_id=data["warehouse_id"],
                quantity=int(data["initial_quantity"])
            )
            db.session.add(inventory)

        db.session.commit()

        return {
            "message": "Product created",
            "product_id": product.id
        }, 201

    except IntegrityError:
        db.session.rollback()
        return {"error": "SKU must be unique"}, 400

    except Exception:
        db.session.rollback()
        return {"error": "Internal server error"}, 500