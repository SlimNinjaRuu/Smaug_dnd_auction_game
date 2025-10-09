# Runs MikeAgent_v2 by driving dnd_auction_game.client.AuctionGameClient.run(bid_callback=...).

import threading
import time
import inspect
from typing import Callable, Any, Dict

from .agent.MikeAgent_v2 import MikeAgent_v2
from dnd_auction_game.client import AuctionGameClient

HOST = "127.0.0.1"
PORT = 8095  # must match your uvicorn server port

AGENT = MikeAgent_v2()

def my_make_bid(agent_id, current_round, states, auctions, prev_auctions, bank_state):
    return AGENT.make_bid(agent_id, current_round, states, auctions, prev_auctions, bank_state)

class TinyBaseline:
    def make_bid(self, agent_id, current_round, states, auctions, prev_auctions, bank_state):
        my_gold = states.get(agent_id, {}).get("gold", 0)
        if my_gold <= 1 or not auctions:
            return {}
        def dice_ev(a): return a.get("num", 0) * (a.get("die", 0) + 1) / 2.0 + a.get("bonus", 0)
        best = max(auctions.items(), key=lambda kv: dice_ev(kv[1]))[0]
        return {best: max(1, int(min(5, my_gold // 20)))}
BASELINE = TinyBaseline()

# ---- Client helpers ----------------------------------------------------------

def _build_client(name: str) -> AuctionGameClient:
    """Create client, tolerating constructor differences across versions."""
    init_sig = inspect.signature(AuctionGameClient.__init__)
    params = init_sig.parameters

    kwargs = {}
    if "name" in params: kwargs["name"] = name
    elif "agent_name" in params: kwargs["agent_name"] = name
    if "host" in params: kwargs["host"] = HOST
    if "port" in params: kwargs["port"] = PORT

    try:
        return AuctionGameClient(**kwargs)
    except TypeError:
        try:
            return AuctionGameClient(name, HOST, PORT)  # positional fallback
        except TypeError:
            return AuctionGameClient()

def _run_client_forever(client: AuctionGameClient, agent_name: str, bid_cb: Callable):
    """
    Call whatever loop method exists. If .run requires a callback (your case),
    pass the correct keyword/positional based on its signature.
    """
    if hasattr(client, "run_forever") and callable(client.run_forever):
        # Some versions use internal callback wiring; try simplest path first.
        client.run_forever()
        return

    if hasattr(client, "run") and callable(client.run):
        sig = inspect.signature(client.run)
        kw: Dict[str, Any] = {}
        # common parameter names across builds
        if "bid_callback" in sig.parameters: kw["bid_callback"] = bid_cb
        if "make_bid" in sig.parameters and "bid_callback" not in kw: kw["make_bid"] = bid_cb
        if "name" in sig.parameters: kw["name"] = agent_name
        if "agent_name" in sig.parameters and "name" not in kw: kw["agent_name"] = agent_name
        if "host" in sig.parameters: kw["host"] = HOST
        if "port" in sig.parameters: kw["port"] = PORT

        # If nothing matched (unlikely), try positional: (bid_callback)
        try:
            if kw:
                client.run(**kw)
            else:
                client.run(bid_cb)
        except TypeError as e:
            raise RuntimeError(f"Could not call AuctionGameClient.run with detected signature: {sig}") from e
        return

    if hasattr(client, "start") and callable(client.start):
        client.start()
        while True:
            time.sleep(1)

    raise RuntimeError(
        "AuctionGameClient has no run_forever/run/start method. "
        f"Found attrs: {dir(client)}"
    )

def _start_agent_thread(agent_name: str, bid_cb: Callable):
    c = _build_client(agent_name)
    return threading.Thread(target=_run_client_forever, args=(c, agent_name, bid_cb), daemon=True)

# ---- main --------------------------------------------------------------------

if __name__ == "__main__":
    t1 = _start_agent_thread("MikeAgent_v2", my_make_bid)
    t2 = _start_agent_thread("TinyBaseline", BASELINE.make_bid)
    t1.start(); t2.start()

    while True:
        time.sleep(1)