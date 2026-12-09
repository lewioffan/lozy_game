"""Drink tickets are handed to Atsuko explicitly, then collected at her bar."""
from models import OrderStatus


class Bar:
    def __init__(self):
        self.orders=[]

    def submit(self,order):
        if order.status!=OrderStatus.ACCEPTED or order in self.orders:return False
        if not all(d.type=='drink' for d in order.dishes):return False
        order.status=OrderStatus.COOKING
        self.orders.append(order)
        return True

    def update(self,dt):
        self.orders=[o for o in self.orders if o.status not in (
            OrderStatus.CANCELLED,OrderStatus.COMPLETED,OrderStatus.DELIVERED)]
        for order in self.orders:
            if order.status==OrderStatus.COOKING:order.update_cooking(dt)
            else:order.age(dt)

    def pickup(self):
        for order in self.orders:
            if order.status==OrderStatus.READY:
                self.orders.remove(order);return order
        return None
