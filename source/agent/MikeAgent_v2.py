# MikeAgent_v2 — multi-auction EV bidder with pacing, opponent modeling, and bank-aware spending

from typing import Dict, Any, Tuple, List
import math
import statistics as stats

def _dice_ev(die: int, num: int, bonus: int) -> float:
    # EV of sum of num iid dice + bonus
    return num * (die + 1) / 2.0 + bonus

def _rounds_left(current_round: int, bank_state: Dict[str, List[float]]) -> int:
    """
    Estimate rounds remaining from bank schedules if provided; fallback to 12 total rounds.
    """
    seqs: List[List[float]] = [
        bank_state.get("gold_income_per_round", []),
        bank_state.get("bank_interest_per_round", []),
        bank_state.get("bank_limit_per_round", []),
    ]
    horizon = max((len(s) for s in seqs), default=12) if any(seqs) else 12
    return max(0, horizon - current_round)

def _predict_clearing_price(auction_id: str, prev_auctions: Dict[str, Dict[str, Any]]) -> float:
    """
    Use last round's bids for the same auction if present, else median of previous winners.
    Robust to missing/odd shapes in prev_auctions.
    """
    try:
        if auction_id in prev_auctions:
            bids = prev_auctions.get(auction_id, {}).get("bids") or []
            bids = [b for b in bids if isinstance(b, (int, float))]
            if bids:
                top = bids[: min(3, len(bids))]
                return max(1.0, float(stats.median(top)))
        winners: List[float] = []
        for a in prev_auctions.values():
            bs = a.get("bids") or []
            if isinstance(bs, list) and bs and isinstance(bs[0], (int, float)):
                winners.append(float(bs[0]))
        if winners:
            return max(1.0, float(stats.median(winners)))
    except Exception:
        pass
    return 1.0

def _bank_opportunity_cost(gold_now: float, bank_state: Dict[str, List[float]]) -> float:
    """
    Proxy for the value of keeping 1 gold in bank next round = interest on portion under cap.
    """
    interest_seq = bank_state.get("bank_interest_per_round", [])
    limit_seq = bank_state.get("bank_limit_per_round", [])
    r = float(interest_seq[0]) if interest_seq else 0.0
    cap = float(limit_seq[0]) if limit_seq else 0.0
    if gold_now <= 0:
        return 0.0
    effective = r if gold_now < cap else r * max(0.0, (cap / max(1.0, gold_now)))
    return max(0.0, effective)

class MikeAgent_v2:
    """
    Exposes make_bid(agent_id, current_round, states, auctions, prev_auctions, bank_state) -> Dict[auction_id, bid]
    """

    def __init__(
        self,
        name: str = "MikeAgent_v2",
        base_aggr: float = 0.22,      # starting aggressiveness
        endgame_aggr: float = 0.42,   # ramps up as rounds left -> 0
        min_reserve_each_round: int = 150,
        reserve_floor: int = 200,
        max_auctions_to_bid: int = 3,  # focus top-N auctions per round
        risk_aversion: float = 0.10,   # slightly shade for variance
        price_safety: float = 0.15,    # bid above predicted clearing by this fraction late game
    ):
        self.name = name
        self.base_aggr = base_aggr
        self.endgame_aggr = endgame_aggr
        self.min_reserve_each_round = min_reserve_each_round
        self.reserve_floor = reserve_floor
        self.max_auctions_to_bid = max_auctions_to_bid
        self.risk_aversion = risk_aversion
        self.price_safety = price_safety

    def make_bid(
        self,
        agent_id: str,
        current_round: int,
        states: Dict[str, Dict[str, float]],
        auctions: Dict[str, Dict[str, int]],
        prev_auctions: Dict[str, Dict[str, Any]],
        bank_state: Dict[str, List[float]],
    ) -> Dict[str, int]:
        my_gold = float(states.get(agent_id, {}).get("gold", 0.0))
        if my_gold <= 1.0 or not auctions:
            return {}

        # Pacing: increase aggression as horizon shortens
        rl = _rounds_left(current_round, bank_state)
        pace = 1.0 - (rl / max(1.0, rl + float(current_round)))  # grows over time ~ [0,1)
        aggression = self.base_aggr + (self.endgame_aggr - self.base_aggr) * pace
        aggression = max(0.05, min(0.8, aggression))

        # Bank opportunity cost: keep some reserve if bank ROI is decent
        bank_roi = _bank_opportunity_cost(my_gold, bank_state)
        per_round_reserve = self.min_reserve_each_round * (1.0 + 0.5 * bank_roi)
        soft_reserve = max(float(self.reserve_floor), per_round_reserve * rl)
        spendable = max(0.0, my_gold - soft_reserve)

        # Score auctions by EV – penalty for high-variance dice (risk_aversion)
        scored: List[Tuple[str, float, float]] = []  # (auction_id, adjusted_ev, predicted_price)
        for aid, a in auctions.items():
            die = int(a.get("die", 0))
            num = int(a.get("num", 0))
            bonus = int(a.get("bonus", 0))
            if die <= 0 or num <= 0:
                # Skip malformed auction entries safely
                continue
            ev = _dice_ev(die, num, bonus)
            # Variance for one die: (d^2 - 1)/12 ; sum of iid num dice -> multiply by num
            var = num * (die ** 2 - 1) / 12.0
            adj_ev = max(0.0, ev - self.risk_aversion * math.sqrt(max(0.0, var)))
            p_clear = _predict_clearing_price(aid, prev_auctions)
            scored.append((aid, adj_ev, p_clear))

        if not scored:
            return {}

        # Pick top-N by value/price ratio
        scored.sort(key=lambda t: (t[1] / max(1.0, t[2])), reverse=True)
        chosen = scored[: self.max_auctions_to_bid]

        # Allocate spendable gold across chosen by ratio weights
        weights: List[float] = [(ev / max(1.0, p)) for _, ev, p in chosen]
        wsum = sum(weights) or 1.0
        portions = [w / wsum for w in weights]

        # Form bids: portion * aggression, ensure we beat predicted clearing later in the game
        bids: Dict[str, int] = {}
        for (aid, _ev, p), frac in zip(chosen, portions):
            target_budget = spendable * aggression * frac
            premium = 1.0 + (self.price_safety * pace)  # endgame safety bump
            bid_amt = max(1.0, min(my_gold, max(p * premium, target_budget)))
            bids[aid] = int(bid_amt)

        # Sanity: never exceed gold if rounding pushed us over
        total = sum(bids.values())
        if total > my_gold:
            scale = my_gold / max(1.0, float(total))
            for k in list(bids):
                bids[k] = max(0, int(bids[k] * scale))

        # Micro: avoid throwaway bids far below market
        cleaned: Dict[str, int] = {}
        for (aid, _ev, p) in chosen:
            b = bids.get(aid, 0)
            if b >= max(2, int(0.5 * max(1.0, p))):
                cleaned[aid] = b

        return cleaned
