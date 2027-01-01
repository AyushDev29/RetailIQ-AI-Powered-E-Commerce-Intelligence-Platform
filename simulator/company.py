"""Stateful virtual supermarket departments layered on the original POS simulator."""
from collections import defaultdict
from datetime import datetime, timedelta
import math

from .company_ai import manager_policy
from .store_profiles import BRANCH_DEPARTMENT_FACTORS, BRANCH_WEEKEND_VISITOR_MULTIPLIERS
from .store_simulator import IST, StoreSimulator, seed_for


class CompanySimulator(StoreSimulator):
    company_enabled = True
    DEMAND_WEIGHT_POWER = 2.5

    def __init__(self, products, store, seed=42, model=None):
        # A long-tail demand curve gives the small starter catalog both fast and
        # slow movers. A modest stable branch preference separates local mixes.
        super().__init__(products, store, seed,
                         demand_weight_power=self.DEMAND_WEIGHT_POWER,
                         branch_preference=True)
        for product in products:
            factor = BRANCH_DEPARTMENT_FACTORS.get(store.store_id, {}).get(product.department, 1.0)
            self.demand_weights[product.sku] *= factor
        self.model = model
        self.last_report = None
        # Illustrative wholesale costs, stable for each SKU.
        self.costs = {p.sku: max(1, round(p.price * (0.70 + (seed_for(p.sku, "cost") % 1100) / 10000)))
                      for p in products}
        weight_total = sum(self.demand_weights.values())
        hourly_units = store.weekday_visitors * store.conversion * 4.5 / (store.closes - store.opens)
        self.demand_prior = {
            p.sku: hourly_units * self.demand_weights[p.sku] / weight_total
            for p in products
        }
        self.suppliers = {
            "food": ("SUP-FOOD", "Metro Food Distribution", 12),
            "fresh": ("SUP-FRESH", "Chilled Supply Cooperative", 8),
            "home": ("SUP-HOME", "Home Essentials Wholesale", 20),
            "general": ("SUP-GENERAL", "Regional Merchandise Supply", 16),
        }

    def weekend_traffic_multiplier(self, stamp):
        if stamp.weekday() < 5:
            return 1.0
        return BRANCH_WEEKEND_VISITOR_MULTIPLIERS.get(self.store.store_id, 1.32)

    def supplier_for(self, product):
        if product.zone != "ambient" or product.department in ("Dairy & Chilled", "Fresh Produce"):
            return self.suppliers["fresh"]
        if product.department in ("Food & Staples", "Packaged Food", "Beverages", "Edible Oils"):
            return self.suppliers["food"]
        if product.department in ("Home Care", "Personal Care", "Baby Care"):
            return self.suppliers["home"]
        return self.suppliers["general"]

    def _open_day(self, state, stamp, movements):
        if state["opened_on"] is None:
            return super()._open_day(state, stamp, movements)
        # Subsequent replenishment comes only from approved purchase orders.
        for p in self.products:
            lots = state["lots"][p.sku]
            for lot in list(lots):
                if datetime.fromisoformat(lot["expiry"]).date() <= stamp.date():
                    lots.remove(lot)
                    self._movement(state, movements, stamp, p.sku, lot["batch"], "EXPIRED", -lot["qty"],
                                   f"expiry-{stamp.date()}-{p.sku}-{lot['batch']}")
        state["opened_on"] = stamp.date().isoformat()

    def promotions_for_hour(self, state, stamp, sale_event):
        base = super().promotions_for_hour(state, stamp, sale_event)
        for sku, offer in state["company"]["offers"].items():
            if datetime.fromisoformat(offer["until"]) > stamp:
                base[sku] = max(base.get(sku, 0), offer["percent"])
        return base

    def adjust_buyers(self, state, stamp, buyers):
        # Each cashier can serve 35 bills per simulated hour.
        shift = next((s for s in state["company"]["shifts"]
                      if s["start"] <= stamp.hour < s["end"]), None)
        served = min(buyers, shift["cashiers"] * 35) if shift else 0
        self._unserved = buyers - served
        return served

    def _bootstrap(self, state):
        if "company" in state:
            if state["company"].get("version") != 1:
                raise ValueError("Unsupported company state version")
            return
        # An opening balance is a simulation assumption, not historical accounting.
        stock_value = sum((p.target_stock if state["opened_on"] is None else self._stock(state, p.sku))
                          * self.costs[p.sku] for p in self.products)
        cash = max(5_000_000, stock_value // 2)
        state["company"] = {
            "version": 1, "cash_paise": cash, "opening_cash_paise": cash,
            "revenue_paise": 0, "cogs_paise": 0, "wages_paise": 0, "waste_paise": 0,
            "purchases_paise": 0, "orders": [], "offers": {}, "history": [],
            "day": None, "day_spend_paise": 0, "day_revenue_paise": 0,
            "policy": {}, "shifts": [], "retry_after": {},
        }

    def _plan_day(self, company, state, stamp, emit):
        day = stamp.date().isoformat()
        if company["day"] == day:
            return
        low = 0 if state["opened_on"] is None else sum(
            self._stock(state, p.sku) <= max(3, p.target_stock * .12) for p in self.products)
        recent = company["history"][-24:]
        observed = round(sum(h["sales"] for h in recent) / len(recent)) if recent else 0
        policy, source = manager_policy({
            "cash_paise": company["cash_paise"], "opening_cash_paise": company["opening_cash_paise"],
            "low_stock_products": low, "recent_bills_per_hour": observed,
            "open_orders": len(company["orders"]), "store_city": self.store.city,
        }, self.model)
        company.update(day=day, day_spend_paise=0, day_revenue_paise=0, policy=policy, policy_source=source)
        emit("Management", "policy", "Daily operating plan", {
            "source": source, "policy": policy,
        })
        # Two non-overlapping shifts, each at most eight hours.
        expected = max(observed, self.store.weekday_visitors * self.store.conversion /
                       (self.store.closes - self.store.opens))
        factor = {"lean": .85, "balanced": 1, "buffer": 1.15}[policy["staffing"]]
        split = min(self.store.opens + 8, self.store.closes)
        shifts = [{"start": self.store.opens, "end": split}]
        if split < self.store.closes:
            shifts.append({"start": split, "end": self.store.closes})
        day_number = stamp.date().toordinal()
        for i, shift in enumerate(shifts):
            demand = expected * factor * (1.15 if i else .9)
            cashiers = max(1, min(12, math.ceil(demand / 30)))
            floor = max(1, min(8, math.ceil(demand / 55)))
            # A separate shift pool rotates weekly days off and never overlaps another shift.
            available = [n for n in range(28) if n % 7 != day_number % 7]
            rotation = day_number % len(available)
            available = available[rotation:] + available[:rotation]
            ids = [f"{self.store.store_id}-E{i * 28 + n + 1:03}" for n in available[:cashiers + floor]]
            shift.update(cashiers=cashiers, floor=floor, employee_ids=ids,
                         cashier_ids=ids[:cashiers], floor_ids=ids[cashiers:])
        company["shifts"] = shifts
        emit("HR", "shift_plan", "Daily staffing plan", {"shifts": shifts})

    def simulate_hour(self, state):
        self.validate_state(state)
        self._bootstrap(state)
        c = state["company"]
        stamp = datetime.fromisoformat(state["next_hour"]).astimezone(IST)
        events, changed_orders, deliveries = [], [], []

        def emit(department, kind, title, details):
            events.append({"event_id": f"{self.store.store_id}-{stamp:%Y%m%d%H}-{len(events):03}",
                           "department": department, "kind": kind, "title": title, "details": details})

        self._plan_day(c, state, stamp, emit)
        # Receive prepaid orders only when their simulated delivery time arrives.
        pending = []
        for order in c["orders"]:
            if datetime.fromisoformat(order["due"]) > stamp:
                pending.append(order)
                continue
            p = self.by_sku[order["sku"]]
            expiry = "9999-12-31" if p.shelf_life_days >= 3650 else (
                stamp.date() + timedelta(days=p.shelf_life_days)).isoformat()
            batch = order["order_id"]
            state["lots"][p.sku].append({"batch": batch, "qty": order["quantity"], "expiry": expiry})
            self._movement(state, deliveries, stamp, p.sku, batch, "REPLENISHMENT", order["quantity"], batch)
            received = {**order, "status": "RECEIVED"}
            changed_orders.append(received)
            emit("Logistics", "received", "Delivery received", received)
        c["orders"] = pending
        # Refresh basket weights after changes to promotions.
        self._pool_day = None
        rows = super().simulate_hour(state)
        rows["inventory_movements"] = deliveries + rows["inventory_movements"]
        sales_units = defaultdict(int)
        revenue = sum(t["net_paise"] for t in rows["transactions"])
        cost = waste = 0
        for item in rows["transaction_items"]:
            if item["quantity"] > 0:
                sales_units[item["sku"]] += item["quantity"]
                cost += item["quantity"] * self.costs[item["sku"]]
        for move in rows["inventory_movements"]:
            if move["movement_type"] == "RETURN":
                cost -= move["quantity_change"] * self.costs[move["sku"]]
            elif move["movement_type"] == "EXPIRED":
                waste += -move["quantity_change"] * self.costs[move["sku"]]
        shift = next(s for s in c["shifts"] if s["start"] <= stamp.hour < s["end"])
        wages = (shift["cashiers"] * 8500) + (shift["floor"] * 9500)
        bills = rows["hourly_traffic"][0]["completed_sales"]
        c["cash_paise"] += revenue - wages
        c["day_revenue_paise"] = c.get("day_revenue_paise", 0) + revenue
        c["revenue_paise"] += revenue
        c["cogs_paise"] += cost
        c["waste_paise"] += waste
        c["wages_paise"] += wages
        c["history"].append({"hour": stamp.isoformat(), "units": dict(sales_units), "sales": bills})
        c["history"] = c["history"][-48:]
        history = c["history"][-24:]
        units = defaultdict(int)
        for h in history:
            for sku, qty in h["units"].items():
                units[sku] += qty

        # Forecast demand using observed sales and a small prior. Stockouts censor
        # observed sales, so a product must not lose its entire forecast at zero stock.
        incoming = defaultdict(int)
        for order in c["orders"]:
            incoming[order["sku"]] += order["quantity"]
        candidates = []
        for p in self.products:
            if p.sku in c.get("retry_after", {}) and datetime.fromisoformat(c["retry_after"][p.sku]) > stamp:
                continue
            stock = self._stock(state, p.sku)
            rate = (units[p.sku] + self.demand_prior[p.sku] * 6) / (len(history) + 6)
            if len(history) >= 12 and units[p.sku] == 0 and stock + incoming[p.sku] > 0:
                continue
            _, _, lead = self.supplier_for(p)
            lead_open_hours = (lead + 6) * (self.store.closes - self.store.opens) / 24
            threshold = max(3, math.ceil(rate * (lead_open_hours + 4)))
            available = stock + incoming[p.sku]
            if available < threshold:
                target = max(threshold * 2, math.ceil(rate * (lead_open_hours + 24)))
                quantity = max(0, target - available)
                if quantity:
                    candidates.append((available / max(rate, .01), p, quantity))
        candidates.sort(key=lambda x: (x[0], x[1].sku))
        budget_rate = {"cash": .35, "balanced": .55, "availability": .75}[c["policy"]["purchasing"]]
        budget = max(0, int(c["opening_cash_paise"] * budget_rate
                            + max(0, c.get("day_revenue_paise", 0)) * .70) - c["day_spend_paise"])
        reserve = c["opening_cash_paise"] // 5
        for _, p, requested in candidates[:24]:
            affordable = min(budget, max(0, c["cash_paise"] - reserve)) // self.costs[p.sku]
            quantity = min(requested, affordable) if affordable else requested
            order_id = f"PO-{self.store.store_id}-{stamp:%Y%m%d%H}-{p.sku}"
            total = quantity * self.costs[p.sku]
            supplier_id, supplier_name, lead = self.supplier_for(p)
            due = self.next_open_hour(stamp + timedelta(hours=lead + seed_for(order_id) % 7))
            order = {"order_id": order_id, "sku": p.sku, "product": p.name, "quantity": quantity,
                     "supplier_id": supplier_id, "supplier_name": supplier_name,
                     "unit_cost_paise": self.costs[p.sku], "total_paise": total,
                     "placed": stamp.isoformat(), "due": due.isoformat()}
            emit("Inventory", "shortage", "Stock below reorder point", {
                "sku": p.sku, "product": p.name, "stock": self._stock(state, p.sku),
                "incoming": incoming[p.sku],
            })
            if total <= budget and total <= max(0, c["cash_paise"] - reserve):
                order["status"] = "APPROVED"
                c["cash_paise"] -= total
                c["day_spend_paise"] += total
                c["purchases_paise"] += total
                budget -= total
                c["orders"].append(order)
                emit("Purchasing", "ordered", "Purchase order placed", order)
                emit("Finance", "approved", "Purchase approved", {"order_id": order_id, "amount_paise": total})
            else:
                order["status"] = "REJECTED"
                c.setdefault("retry_after", {})[p.sku] = (stamp + timedelta(hours=6)).isoformat()
                emit("Finance", "rejected", "Purchase deferred by budget", order)
            changed_orders.append(order)

        # Price changes affect subsequent hours; review only after enough observations.
        active_count = sum(datetime.fromisoformat(o["until"]) > stamp for o in c["offers"].values())
        new_offers = 0
        for p in self.products:
            old = c["offers"].get(p.sku)
            active = old and datetime.fromisoformat(old["until"]) > stamp
            desired = 0
            if (len(history) >= 6 and c["policy"]["pricing"] == "moderate"
                    and units[p.sku] <= max(1, len(history) // 6) and self._stock(state, p.sku) > 3):
                desired = 10 if units[p.sku] == 0 else 5
            # Keep the promotional price above estimated wholesale cost.
            if p.price * (100 - desired) // 100 <= self.costs[p.sku]:
                desired = 0
            if desired and (not active or old["percent"] != desired):
                if not active and (active_count >= 24 or new_offers >= 8):
                    c["offers"].pop(p.sku, None)
                    continue
                until = stamp + timedelta(hours=12)
                c["offers"][p.sku] = {"percent": desired, "until": until.isoformat()}
                if not active:
                    active_count += 1
                    new_offers += 1
                emit("Pricing", "discount", "Slow-stock offer started", {
                    "sku": p.sku, "product": p.name, "percent": desired, "until": until.isoformat(),
                })
            elif old and not desired:
                del c["offers"][p.sku]
                if active:
                    active_count -= 1
                emit("Pricing", "offer_ended", "Offer ended", {"sku": p.sku, "product": p.name})

        summary = {
            "cash_paise": c["cash_paise"], "revenue_paise": c["revenue_paise"],
            "cogs_paise": c["cogs_paise"], "wages_paise": c["wages_paise"],
            "waste_paise": c["waste_paise"], "purchases_paise": c["purchases_paise"],
            "operating_result_paise": c["revenue_paise"] - c["cogs_paise"] - c["wages_paise"] - c["waste_paise"],
            "open_orders": len(c["orders"]), "active_offers": sum(
                datetime.fromisoformat(o["until"]) > stamp for o in c["offers"].values()),
            "cashiers": shift["cashiers"], "floor_staff": shift["floor"],
            "hour_revenue_paise": revenue, "hour_bills": bills,
            "unserved_buyers": self._unserved,
            "policy_source": c["policy_source"], "policy": c["policy"], "staff_shifts": c["shifts"],
        }
        self.last_report = {"hour": stamp.isoformat(), "summary": summary,
                            "events": events, "orders": changed_orders}
        return rows
