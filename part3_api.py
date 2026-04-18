from flask import Flask, jsonify
from datetime import datetime, timedelta
from sqlalchemy.orm import joinedload

app = Flask(__name__)


def calculate_days_until_stockout(quantity, recent_sales):
    if recent_sales <= 0:
        return None
    daily_sales = recent_sales / 30
    if daily_sales == 0:
        return None
    return int(quantity / daily_sales)


@app.route('/api/companies/<int:company_id>/alerts/low-stock', methods=['GET'])
def low_stock_alerts(company_id):
    alerts = []
    threshold = 20 

    results = db.session.query(Product)\
        .options(joinedload(Product.inventory), joinedload(Product.suppliers))\
        .filter(Product.company_id == company_id)\
        .all()

    for product in results:
        for inventory in product.inventory:

            if inventory.quantity >= threshold:
                continue

            recent_sales = Order.query.filter(
                Order.product_id == product.id,
                Order.created_at >= datetime.utcnow() - timedelta(days=30)
            ).count()

            if recent_sales == 0:
                continue

            days_until_stockout = calculate_days_until_stockout(
                inventory.quantity,
                recent_sales
            )

            supplier = product.suppliers[0] if product.suppliers else None

            alerts.append({
                "product_id": product.id,
                "product_name": product.name,
                "sku": product.sku,
                "warehouse_id": inventory.warehouse_id,
                "warehouse_name": inventory.warehouse.name if hasattr(inventory, "warehouse") else None,
                "current_stock": inventory.quantity,
                "threshold": threshold,
                "days_until_stockout": days_until_stockout,
                "supplier": {
                    "id": supplier.id if supplier else None,
                    "name": supplier.name if supplier else None,
                    "contact_email": supplier.contact_email if supplier else None
                }
            })

    return {
        "alerts": alerts,
        "total_alerts": len(alerts)
    }