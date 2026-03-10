from fastapi import FastAPI
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

# FastAPI Internship Training - Day 2 Assignment
# Name: Rahul

# ─────────────────────────────────────────────
#  DATA
# ─────────────────────────────────────────────

products = [
    {"id": 1, "name": "Wireless Mouse",      "price": 599,  "category": "Electronics", "in_stock": True},
    {"id": 2, "name": "Notebook",            "price": 49,   "category": "Stationery",  "in_stock": True},
    {"id": 3, "name": "Pen Set",             "price": 99,   "category": "Stationery",  "in_stock": False},
    {"id": 4, "name": "Headphones",          "price": 1499, "category": "Electronics", "in_stock": True},
    {"id": 5, "name": "Laptop Stand",        "price": 1299, "category": "Electronics", "in_stock": True},
    {"id": 6, "name": "Mechanical Keyboard", "price": 2499, "category": "Electronics", "in_stock": True},
    {"id": 7, "name": "Webcam",              "price": 1899, "category": "Electronics", "in_stock": False},
]

orders   = []
feedback = []


# ══════════════════════════════════════════════
#  ⚠️ KEY RULE: Specific routes MUST come BEFORE
#  routes with {path_parameters}
#  e.g. /products/summary  BEFORE /products/{id}
# ══════════════════════════════════════════════


# ─────────────────────────────────────────────
#  GET /products  — All products
# ─────────────────────────────────────────────
@app.get("/products")
def get_products():
    return {"products": products, "total": len(products)}


# ─────────────────────────────────────────────
#  GET /products/instock  ← SPECIFIC, before /{id}
# ─────────────────────────────────────────────
@app.get("/products/instock")
def get_instock_products():
    instock = [p for p in products if p["in_stock"]]
    return {"in_stock_products": instock, "count": len(instock)}


# ─────────────────────────────────────────────
#  GET /products/deals  ← SPECIFIC, before /{id}
# ─────────────────────────────────────────────
@app.get("/products/deals")
def product_deals():
    cheapest  = min(products, key=lambda x: x["price"])
    expensive = max(products, key=lambda x: x["price"])
    return {"best_deal": cheapest, "premium_pick": expensive}


# ─────────────────────────────────────────────
#  GET /products/filter  ← SPECIFIC, before /{id}
#  Q1: min_price, max_price, category filters
# ─────────────────────────────────────────────
@app.get("/products/filter")
def filter_products(
    category:  Optional[str] = None,
    max_price: Optional[int] = None,
    min_price: Optional[int] = None,
):
    result = products

    if category:
        result = [p for p in result if p["category"].lower() == category.lower()]
    if max_price is not None:
        result = [p for p in result if p["price"] <= max_price]
    if min_price is not None:
        result = [p for p in result if p["price"] >= min_price]

    return result


# ─────────────────────────────────────────────
#  GET /products/summary  ← SPECIFIC, before /{id}
#  Q4: dashboard stats
# ─────────────────────────────────────────────
@app.get("/products/summary")
def product_summary():
    most_expensive = max(products, key=lambda p: p["price"])
    cheapest       = min(products, key=lambda p: p["price"])
    categories     = list({p["category"] for p in products})
    return {
        "total_products":     len(products),
        "in_stock_count":     len([p for p in products if p["in_stock"]]),
        "out_of_stock_count": len([p for p in products if not p["in_stock"]]),
        "most_expensive":     {"name": most_expensive["name"], "price": most_expensive["price"]},
        "cheapest":           {"name": cheapest["name"],       "price": cheapest["price"]},
        "categories":         categories,
    }


# ─────────────────────────────────────────────
#  GET /products/search/{keyword}
# ─────────────────────────────────────────────
@app.get("/products/search/{keyword}")
def search_products(keyword: str):
    matches = [p for p in products if keyword.lower() in p["name"].lower()]
    if not matches:
        return {"message": "No products matched your search"}
    return {"matched_products": matches, "total_matches": len(matches)}


# ─────────────────────────────────────────────
#  GET /products/category/{name}
# ─────────────────────────────────────────────
@app.get("/products/category/{category_name}")
def get_by_category(category_name: str):
    filtered = [p for p in products if p["category"].lower() == category_name.lower()]
    if not filtered:
        return {"error": "No products found in this category"}
    return {"products": filtered, "count": len(filtered)}


# ─────────────────────────────────────────────
#  Q2 — GET /products/{product_id}/price
#  ⚠️ Must come BEFORE /products/{product_id}
# ─────────────────────────────────────────────
@app.get("/products/{product_id}/price")
def get_product_price(product_id: int):
    for p in products:
        if p["id"] == product_id:
            return {"name": p["name"], "price": p["price"]}
    return {"error": "Product not found"}


# ─────────────────────────────────────────────
#  GET /products/{product_id}  ← GENERIC, always LAST
# ─────────────────────────────────────────────
@app.get("/products/{product_id}")
def get_product(product_id: int):
    for p in products:
        if p["id"] == product_id:
            return p
    return {"error": "Product not found"}


# ─────────────────────────────────────────────
#  GET /store/summary
# ─────────────────────────────────────────────
@app.get("/store/summary")
def store_summary():
    total         = len(products)
    instock_count = len([p for p in products if p["in_stock"]])
    categories    = list(set(p["category"] for p in products))
    return {
        "store_name":     "My E-commerce Store",
        "total_products": total,
        "in_stock":       instock_count,
        "out_of_stock":   total - instock_count,
        "categories":     categories,
    }


# ─────────────────────────────────────────────
#  Q3 — POST /feedback
# ─────────────────────────────────────────────
class CustomerFeedback(BaseModel):
    customer_name: str           = Field(..., min_length=2)
    product_id:    int           = Field(..., gt=0)
    rating:        int           = Field(..., ge=1, le=5)
    comment:       Optional[str] = Field(None, max_length=300)


@app.post("/feedback")
def submit_feedback(data: CustomerFeedback):
    entry = data.model_dump()
    feedback.append(entry)
    return {
        "message":        "Feedback submitted successfully",
        "feedback":       entry,
        "total_feedback": len(feedback),
    }


# ─────────────────────────────────────────────
#  Q5 — POST /orders/bulk
# ─────────────────────────────────────────────
class OrderItem(BaseModel):
    product_id: int = Field(..., gt=0)
    quantity:   int = Field(..., ge=1, le=50)


class BulkOrder(BaseModel):
    company_name:  str             = Field(..., min_length=2)
    contact_email: str             = Field(..., min_length=5)
    items:         list[OrderItem] = Field(..., min_length=1)


@app.post("/orders/bulk")
def place_bulk_order(order: BulkOrder):
    confirmed   = []
    failed      = []
    grand_total = 0

    for item in order.items:
        product = next((p for p in products if p["id"] == item.product_id), None)

        if product is None:
            failed.append({"product_id": item.product_id, "reason": "Product not found"})
        elif not product["in_stock"]:
            failed.append({"product_id": item.product_id, "reason": f"{product['name']} is out of stock"})
        else:
            subtotal    = product["price"] * item.quantity
            grand_total += subtotal
            confirmed.append({"product": product["name"], "qty": item.quantity, "subtotal": subtotal})

    return {
        "company":     order.company_name,
        "confirmed":   confirmed,
        "failed":      failed,
        "grand_total": grand_total,
    }


# ─────────────────────────────────────────────
#  ⭐ BONUS — Order Tracker
# ─────────────────────────────────────────────
class OrderRequest(BaseModel):
    product_id: int
    quantity:   int = Field(..., ge=1)


@app.post("/orders")
def place_order(order: OrderRequest):
    product = next((p for p in products if p["id"] == order.product_id), None)
    if not product:
        return {"error": "Product not found"}
    new_order = {
        "order_id": len(orders) + 1,
        "product":  product["name"],
        "quantity": order.quantity,
        "total":    product["price"] * order.quantity,
        "status":   "pending",
    }
    orders.append(new_order)
    return new_order


@app.get("/orders/{order_id}")
def get_order(order_id: int):
    for o in orders:
        if o["order_id"] == order_id:
            return o
    return {"error": "Order not found"}


@app.patch("/orders/{order_id}/confirm")
def confirm_order(order_id: int):
    for o in orders:
        if o["order_id"] == order_id:
            o["status"] = "confirmed"
            return o
    return {"error": "Order not found"}
