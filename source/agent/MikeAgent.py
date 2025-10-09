# My agent bot

try:
    from dnd_auction_game.agents import BaseAgent
except Exception:
    class BaseAgent:
        def __init__(self, name="BaseAgent"): self.name = name

        #framework will call bids
        def bid(self, item, gold, history):
            return 0

class MikeAgent(BaseAgent):
    def __init__(self, name="MikeAgent", aggression=0.25, min_gold=10):
        super().__init__(name)
        self.aggression = aggression
        self.min_gold = min_gold

    def bid(self, item, gold, history):
        # item: expects value at minimum
        # gold: remaining gold
        # history: guard againts missing helpers
        value = float(item.get("value", 0))
        if gold <= self.min_gold:
            return 0 # conserve end game gold

        # try to read some history signal if available
        avg_bid = 0.0
        if hasattr(history, "get_average_bid") and callable(history.get_average_bid):
            try:
                avg_bid = float(history.get_average_bid(item))
            except Exception:
                avg_bid = 0.0

        # baseline proportional bid
        targer = max(value, avg_bid)
        bid = min(gold * self.aggression, targer)

        #never bid negative
        return max(0, int(bid))