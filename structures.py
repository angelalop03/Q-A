class ProductNode:
    def __init__(self, product_id, name, price):
        self.id = product_id
        self.name = name
        self.price = price
        self.left = None
        self.right = None


def insert(root, product_id, name, price):
    if root is None:
        return ProductNode(product_id, name, price)

    if product_id < root.id:
        root.left = insert(root.left, product_id, name, price)
    elif product_id > root.id:
        root.right = insert(root.right, product_id, name, price)
    else:
        # Si el ID ya existe, actualiza el producto
        root.name = name
        root.price = price

    return root


def find(root, product_id):
    if root is None:
        return None

    if product_id == root.id:
        return root
    elif product_id < root.id:
        return find(root.left, product_id)
    else:
        return find(root.right, product_id)


#######ORDENES#######
class OrderNode:
    def __init__(self, order_id, items):
        self.order_id = order_id
        self.items = items  
        self.next = None


class OrderList:
    def __init__(self):
        self.head = None
    
    def add_order(self, order_id, items):
        new = OrderNode(order_id, items)
        if self.head is None:
            self.head = new
        else:
            cur = self.head
            while cur.next:
                cur = cur.next
            cur.next = new

    def find_order(self, order_id):
        cur = self.head
        while cur:
            if cur.order_id == order_id:
                return cur
            cur = cur.next
        return None
    
    def delete_order(self, order_id):
        cur = self.head
        prev = None
        while cur:
            if cur.order_id == order_id:
                if prev:
                    prev.next = cur.next
                else:
                    self.head = cur.next
                return True
            prev = cur
            cur = cur.next
        return False
