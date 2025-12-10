from fastapi import FastAPI , Request
from fastapi.responses import JSONResponse
from structures import find, insert, OrderList, OrderNode
import json


#SERIALIZACION Y DESERIALIZACION DE PRODUCTOS Y ORDENES
PRODUCTS_PATH = "data/products.json"
ORDERS_PATH = "data/orders.json"

def load_products_from_json(path):
    with open(path, "r") as file:
        data = json.load(file)

    root = None
    for product in data:
        root = insert(root, product["id"], product["name"], product["price"])
    
    return root


def load_orders(path):
    with open(path, "r") as file:
        data = json.load(file)

    order_list = OrderList()
    for order in data:
        order_list.add_order(order["order_id"], order["items"])

    return order_list



def save_products_to_json(root):
    def tree_to_list(n):
        if n is None:
            return []
        return (
            [{"id": n.id, "name": n.name, "price": n.price}]
            + tree_to_list(n.left)
            + tree_to_list(n.right)
        )
    data = tree_to_list(root)
    with open(PRODUCTS_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def save_orders_to_json(orders_list):
    data = []
    cur = orders_list.head
    while cur:
        data.append({
            "order_id": cur.order_id,
            "items": cur.items
        })
        cur = cur.next
    with open(ORDERS_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)



products_tree = load_products_from_json(PRODUCTS_PATH)
orders_list = load_orders(ORDERS_PATH)



app = FastAPI()

@app.get("/")
def root():
    return {"message": "Bienvenido a mi gestión de pedidos"}

@app.get("/products/")
def list_products():
    global products_tree
    def tree_to_list(n):
        if n is None:
            return []
        return (
            tree_to_list(n.left)
            + [{"id": n.id, "name": n.name, "price": n.price}]
            + tree_to_list(n.right)
        )
    products = tree_to_list(products_tree)
    return {"products": products}

@app.get("/products/{product_id}")
def get_product(product_id: int):
    global products_tree
    product = find(products_tree, product_id)
    if product:
        return {
            "id": product.id,
            "name": product.name,
            "price": product.price
        }
    else:
        return JSONResponse(status_code=404, content={"message": "Producto no encontrado"})

@app.post("/products/")
async def add_product(request: Request):
    try: 
        global products_tree
        data = await request.json()

        if "id" not in data or "name" not in data or "price" not in data:
            return JSONResponse(status_code=400, content={"message": "Faltan campos obligatorios"})
        
        product_id = data["id"]
        name = data["name"]
        price = data["price"]

        products_tree = insert(products_tree, product_id, name, price)
        save_products_to_json(products_tree)
        return {"message": "Producto agregado exitosamente"}


    except Exception as e:
        return JSONResponse(status_code=400, content={"message": "Datos inválidos"})
    
    
@app.get("/orders/{order_id}")
def get_order(order_id: int):
    global orders_list
    order = orders_list.find_order(order_id)
    if order:
        return {
            "order_id": order.order_id,
            "items": order.items
        }
    else:
        return JSONResponse(status_code=404, content={"message": "Orden no encontrada"})
    

@app.post("/orders/")
async def add_order(request: Request):
    try:
        global orders_list
        data = await request.json()

        if "order_id" not in data or "items" not in data:
            return JSONResponse(status_code=400, content={"message": "Faltan campos obligatorios"})
        
        order_id = data["order_id"]
        items = data["items"]

        for it in items:
            pid = it.get("product_id")
            qty = it.get("qty")
            if pid is None or qty is None:
                return JSONResponse(status_code=400, content={"message": "Cada item necesita product_id y qty"})
            if find(products_tree, pid) is None:
                return JSONResponse(status_code=400, content={"message": f"Producto {pid} no existe"})

        orders_list.add_order(order_id, items)
        save_orders_to_json(orders_list)
        return {"message": "Orden agregada exitosamente"}

    except Exception as e:
        return JSONResponse(status_code=400, content={"message": "Datos inválidos"})
    

@app.put("/orders/{order_id}")
async def update_order(order_id: int, request: Request):
    try:
        global orders_list
        data = await request.json()

        if "items" not in data:
            return JSONResponse(status_code=400, content={"message": "Faltan campos obligatorios"})
        
        items = data["items"]
        for it in items:
            pid = it.get("product_id")
            qty = it.get("qty")
            if pid is None or qty is None:
                return JSONResponse(status_code=400, content={"message": "Cada item necesita product_id y qty"})
            if find(products_tree, pid) is None:
                return JSONResponse(status_code=400, content={"message": f"Producto {pid} no existe"})

        order = orders_list.find_order(order_id)
        if order:
            order.items = items
            save_orders_to_json(orders_list)
            return {"message": "Orden actualizada exitosamente"}
        else:
            return JSONResponse(status_code=404, content={"message": "Orden no encontrada"})

    except Exception as e:
        return JSONResponse(status_code=400, content={"message": "Datos inválidos"})
    

@app.delete("/orders/{order_id}")
def delete_order(order_id: int):
    try: 
        global orders_list
        deleted = orders_list.delete_order(order_id)
        if not deleted:
            return JSONResponse(status_code=404, content={"message": "Orden no encontrada"})
        save_orders_to_json(orders_list)
        return {"message": "Orden eliminada"}
    except Exception as e:
        return JSONResponse(status_code=400, content={"message": "Error al eliminar la orden"})

    

#Listar todos los pedidos
@app.get("/orders/")
def list_orders():
    global orders_list
    orders = []
    cur = orders_list.head
    while cur:
        orders.append({
            "order_id": cur.order_id,
            "items": cur.items
        })
        cur = cur.next
    return {"orders": orders}