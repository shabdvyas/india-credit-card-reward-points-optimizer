"""India Credit Card Reward Points Optimizer (sample rates, estimate)."""
from dataclasses import dataclass

CATEGORIES = ["dining", "travel", "online", "fuel", "groceries", "other"]

@dataclass
class Card:
    name: str
    annual_fee: float
    fee_waiver_spend: float
    point_value: float          # rupees per point
    rates: dict                 # points per Rs 100 by category
    welcome_bonus_points: int = 0

    def yearly_points(self, monthly_spend):
        total = 0.0
        for category, amount in monthly_spend.items():
            rate = self.rates.get(category, self.rates.get("other", 1))
            total += amount * 12 / 100 * rate
        return total

    def net_value(self, monthly_spend, first_year=False):
        points = self.yearly_points(monthly_spend)
        if first_year:
            points += self.welcome_bonus_points
        yearly_spend = sum(monthly_spend.values()) * 12
        fee = 0 if yearly_spend >= self.fee_waiver_spend else self.annual_fee
        return points * self.point_value - fee, points, fee

def sample_cards():
    return [
        Card("Cashback Plus", 999, 200000, 0.25,
             {"dining": 4, "travel": 2, "online": 8, "fuel": 0,
              "groceries": 4, "other": 2}, 2000),
        Card("Travel Miles Pro", 4999, 600000, 0.50,
             {"dining": 6, "travel": 12, "online": 3, "fuel": 1,
              "groceries": 3, "other": 3}, 10000),
        Card("Fuel & Grocery Saver", 499, 100000, 0.20,
             {"dining": 2, "travel": 1, "online": 2, "fuel": 10,
              "groceries": 8, "other": 1}, 1000),
        Card("No-Fee Everyday", 0, 0, 0.20,
             {"dining": 2, "travel": 2, "online": 4, "fuel": 1,
              "groceries": 2, "other": 2}, 500),
    ]

def effective_return(card, monthly_spend):
    net, _, _ = card.net_value(monthly_spend)
    yearly = sum(monthly_spend.values()) * 12
    return net / yearly * 100 if yearly else 0.0

def break_even_monthly(card, base_spend):
    """Scale spend until net value turns positive (search)."""
    for scale in [x / 10 for x in range(1, 101)]:
        scaled = {k: v * scale for k, v in base_spend.items()}
        if card.net_value(scaled)[0] > 0:
            return sum(scaled.values())
    return None

def category_leaders(cards):
    leaders = {}
    for category in CATEGORIES:
        best = max(cards, key=lambda c: c.rates.get(category, 0) * c.point_value)
        leaders[category] = (best.name, best.rates.get(category, 0) * best.point_value)
    return leaders

def main():
    print("=== India Credit Card Reward Points Optimizer (estimate) ===")
    spend = {"dining": 6000, "travel": 5000, "online": 12000,
             "fuel": 4000, "groceries": 10000, "other": 8000}
    print("Monthly spend:", {k: f"Rs {v:,}" for k, v in spend.items()})
    print(f"Total Rs {sum(spend.values()):,}/month\n")
    cards = sample_cards()
    ranked = sorted(cards, key=lambda c: c.net_value(spend)[0], reverse=True)
    for card in ranked:
        net, points, fee = card.net_value(spend)
        net_first, _, _ = card.net_value(spend, first_year=True)
        print(f"{card.name:22s} points/yr {points:>8,.0f}  fee Rs {fee:>6,.0f}  "
              f"net Rs {net:>8,.0f}  return {effective_return(card, spend):.2f}%  "
              f"first-year net Rs {net_first:,.0f}")
    print(f"\nBest card for this spend: {ranked[0].name}")
    print("\nBest value per Rs 100 by category:")
    for category, (name, value) in category_leaders(cards).items():
        print(f"  {category:10s} {name:22s} Rs {value:.2f} per Rs 100")
    print("\nBreak-even monthly spend (net value turns positive):")
    for card in cards:
        be = break_even_monthly(card, spend)
        print(f"  {card.name:22s} {'Rs ' + format(be, ',.0f') if be else 'already positive / n.a.'}")
    print("Note: sample card rates for illustration; check issuer terms.")

if __name__ == "__main__":
    main()

def points_expiry_warning(points, expiry_months=24):
    return f"{points:,.0f} points - redeem before the typical {expiry_months}-month expiry."

def fuel_surcharge_note(monthly_fuel):
    surcharge = monthly_fuel * 0.01
    return f"1% fuel surcharge on Rs {monthly_fuel:,} fuel = Rs {surcharge:,.0f}/month if not waived."

def extra_demo():
    spend = {"dining": 6000, "travel": 5000, "online": 12000,
             "fuel": 4000, "groceries": 10000, "other": 8000}
    best = max(sample_cards(), key=lambda c: c.net_value(spend)[0])
    print("\nExtra checks:")
    print(" ", points_expiry_warning(best.yearly_points(spend)))
    print(" ", fuel_surcharge_note(spend["fuel"]))

if __name__ == "__main__":
    extra_demo()
