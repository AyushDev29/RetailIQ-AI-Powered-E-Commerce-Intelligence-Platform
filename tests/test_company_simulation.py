import copy
from dataclasses import replace
from datetime import datetime, timedelta
import json
from io import BytesIO
import unittest
from unittest.mock import patch
from unittest.mock import MagicMock

from simulator.company import CompanySimulator
from simulator.company_ai import manager_policy, validate_policy
from simulator.store_simulator import IST, Store, load_catalog
from simulator.store_profiles import COMPANY_STORES


class CompanySimulationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.products = [replace(p, target_stock=12) for p in load_catalog()[:8]]
        cls.store = Store("TST101", "Test", weekday_visitors=130, conversion=.8)
        cls.start = datetime(2026, 12, 21, 9, tzinfo=IST)

    def test_branches_have_distinct_profiles(self):
        self.assertEqual(len({s.city for s in COMPANY_STORES.values()}), len(COMPANY_STORES))

    def test_orders_are_delivered_and_finance_is_consistent(self):
        sim = CompanySimulator(self.products, self.store)
        state = sim.initial_state(self.start)
        events, orders = [], []
        for _ in range(39):
            rows = sim.simulate_hour(state)
            self.assertTrue(all(m["stock_after"] >= 0 for m in rows["inventory_movements"]))
            events.extend(sim.last_report["events"])
            orders.extend(sim.last_report["orders"])
        self.assertTrue(any(o["status"] == "APPROVED" for o in orders))
        self.assertTrue(any(o["status"] == "RECEIVED" for o in orders))
        self.assertTrue(any(e["department"] == "HR" for e in events))
        self.assertTrue(any(e["department"] == "Finance" for e in events))
        c = state["company"]
        self.assertEqual(sim.last_report["summary"]["operating_result_paise"],
                         c["revenue_paise"] - c["cogs_paise"] - c["wages_paise"] - c["waste_paise"])
        self.assertEqual(c["cash_paise"], c["opening_cash_paise"] + c["revenue_paise"]
                         - c["wages_paise"] - c["purchases_paise"])

    def test_resume_is_deterministic_without_model(self):
        sim = CompanySimulator(self.products, self.store)
        state = sim.initial_state(self.start)
        sim.simulate_hour(state)
        resumed = copy.deepcopy(state)
        expected = sim.simulate_hour(state)
        report = copy.deepcopy(sim.last_report)
        other = CompanySimulator(self.products, self.store)
        self.assertEqual(expected, other.simulate_hour(resumed))
        self.assertEqual(report, other.last_report)
        self.assertEqual(state, resumed)

    def test_slow_stock_creates_discount_and_applies_next_hour(self):
        products = [replace(p, target_stock=1000) for p in self.products]
        sim = CompanySimulator(products, replace(self.store, weekday_visitors=1))
        state = sim.initial_state(self.start)
        for _ in range(6):
            sim.simulate_hour(state)
        offers = state["company"]["offers"]
        self.assertTrue(offers)
        stamp = datetime.fromisoformat(state["next_hour"])
        promo = sim.promotions_for_hour(state, stamp, False)
        self.assertTrue(all(promo[sku] >= offer["percent"] for sku, offer in offers.items()))

    def test_invalid_or_unavailable_model_falls_back(self):
        summary = {"cash_paise": 100, "opening_cash_paise": 1000, "low_stock_products": 0}
        self.assertIsNone(validate_policy({"purchasing": "unlimited"}))
        with patch("simulator.company_ai.urlopen", side_effect=OSError("unavailable")):
            policy, source = manager_policy(summary, "local-model")
        self.assertEqual(policy["purchasing"], "cash")
        self.assertIn("rules", source)

    def test_local_model_policy_is_bounded(self):
        policy = {"purchasing": "cash", "pricing": "hold", "staffing": "lean", "reason": "Limit spending"}
        response = BytesIO(json.dumps({"message": {"content": json.dumps(policy)}}).encode())
        with patch("simulator.company_ai.urlopen", return_value=response):
            result, source = manager_policy({"cash_paise": 100, "opening_cash_paise": 1000,
                                             "low_stock_products": 0}, "local-model")
        self.assertEqual(result, policy)
        self.assertEqual(source, "ollama")

    def test_inventory_movements_reconcile_to_state(self):
        sim = CompanySimulator(self.products, self.store)
        state = sim.initial_state(self.start)
        balances = {p.sku: 0 for p in self.products}
        for _ in range(39):
            rows = sim.simulate_hour(state)
            for movement in rows["inventory_movements"]:
                balances[movement["sku"]] += movement["quantity_change"]
            for p in self.products:
                self.assertEqual(balances[p.sku], sim._stock(state, p.sku))

    def test_company_records_are_batched_with_supplier(self):
        from database.store_uploader import persist_company_hour
        sim = CompanySimulator(self.products, self.store)
        state = sim.initial_state(self.start)
        sim.simulate_hour(state)
        # Force a shortage in the next hour to exercise the order insert.
        for p in self.products:
            state["lots"][p.sku] = []
        sim.simulate_hour(state)
        cursor = MagicMock()
        with patch("database.store_uploader.execute_values") as batch:
            persist_company_hour(cursor, self.store.store_id, self.start, sim.last_report)
        cursor.execute.assert_called_once()
        order_calls = [c for c in batch.call_args_list if "company_orders" in c.args[1]]
        self.assertTrue(order_calls)
        self.assertTrue(order_calls[0].args[2][0][-1])

    def test_replenishment_keeps_most_products_available_over_a_week(self):
        store = COMPANY_STORES["MUM101"]
        products = load_catalog()
        sim = CompanySimulator(products, store)
        state = sim.initial_state(self.start)
        for _ in range(7 * (store.closes - store.opens)):
            sim.simulate_hour(state)
        unavailable = sum(sim._stock(state, p.sku) == 0 for p in products)
        self.assertLess(unavailable, len(products) * .20)


if __name__ == "__main__":
    unittest.main()
