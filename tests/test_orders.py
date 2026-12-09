import os
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
import unittest
from unittest.mock import patch
from models import Dish, Visitor, Kitchen, OrderStatus
from story import StoryState
import savegame


class OrderTests(unittest.TestCase):
    def setUp(self):
        self.dishes = [Dish(dict(id=i, name=f'Dish {i}', price=100, cook_time=1000,
                                type='food')) for i in range(3)]

    def order(self, i=0):
        return Visitor('Guest', i, None).take_order(self.dishes[:1])

    def test_capacity_priority_and_replacement(self):
        kitchen = Kitchen(0, 0)
        orders = [self.order(i) for i in range(5)]
        for order in orders:
            kitchen.add(order)
        self.assertEqual(sum(o.status == OrderStatus.COOKING for o in orders), 2)
        self.assertFalse(kitchen.prioritize(orders[2]))
        self.assertFalse(kitchen.priority_used)
        self.assertTrue(kitchen.prioritize(orders[4]))
        self.assertFalse(kitchen.prioritize(orders[3]))
        kitchen.update(1000)
        self.assertEqual(orders[4].status, OrderStatus.COOKING)
        self.assertEqual(orders[3].status, OrderStatus.ACCEPTED)
        self.assertEqual(orders[0].status, OrderStatus.READY)

    def test_cancelled_slot_reused(self):
        kitchen = Kitchen(0, 0)
        orders = [self.order(i) for i in range(3)]
        for order in orders:
            kitchen.add(order)
        orders[0].cancel()
        kitchen.update(0)
        self.assertNotIn(orders[0], kitchen.queue)
        self.assertEqual(orders[2].status, OrderStatus.COOKING)
        kitchen.add(orders[0])
        self.assertNotIn(orders[0], kitchen.queue)

    def test_combo_has_distinct_dishes_and_total(self):
        visitor = Visitor('Guest', 0, None)
        with patch('models.random.random', return_value=0):
            dishes = visitor.choose_order(self.dishes, allow_combo=True)
        self.assertEqual(len({d.id for d in dishes}), 2)
        order = visitor.take_order(dishes)
        self.assertEqual(order.cost, 200)
        self.assertEqual(order.total_cook_time, 2000)
        self.assertEqual(len(Visitor('Other', 1, None).choose_order(self.dishes)), 1)

    def test_cooling_only_changes_tips(self):
        hot, cold = self.order(), self.order()
        hot.status = cold.status = OrderStatus.READY
        cold.age(100000)
        self.assertEqual(cold.freshness, .4)
        self.assertEqual(cold.quality_label, 'Остыло')
        self.assertGreater(hot.visitor.deliver(), cold.visitor.deliver())
        self.assertEqual(cold.cost, 100)

    def test_cannot_deliver_uncooked(self):
        order = self.order()
        self.assertEqual(order.visitor.deliver(), 0)
        self.assertIs(order.visitor.order, order)

    def test_browser_checkpoint_roundtrip(self):
        storage = {}
        with patch.object(savegame, 'IS_BROWSER', True), \
             patch.object(savegame, 'browser_write_save', side_effect=lambda text: storage.update(text=text)), \
             patch.object(savegame, 'browser_read_save', side_effect=lambda: storage.get('text')):
            self.assertIsNone(savegame.read_checkpoint())
            savegame.write_checkpoint(StoryState(), 2)
            self.assertEqual(savegame.read_checkpoint()[1]['next_day'], 2)
            storage['text'] = 'broken'
            self.assertIsNone(savegame.read_checkpoint())


if __name__ == '__main__':
    unittest.main()
