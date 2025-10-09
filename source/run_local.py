# Local runner / quick tests

from agents.my_agent import MikeAgent

def fake_round(agent):
    # very light local smoke test
    item = {"name": "Shiny Gem", "value": 50}
    gold = 100
    class H:  # fake history helper
        def get_average_bid(self, _): return 20
    h = H()
    b = agent.bid(item, gold, h)
    print(f"{agent.name} bids {b} for {item['name']} with value {item['value']} and gold {gold}")

if __name__ == "__main__":
    a = MikeAgent()
    fake_round(a)
