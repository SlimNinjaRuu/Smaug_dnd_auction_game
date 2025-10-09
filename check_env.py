import sys, platform
print("Python:", sys.version)
print("Platform:", platform.platform())

# confirm package presence
import importlib
print("dnd_auction_game:", importlib.util.find_spec("dnd_auction_game") is not None)


# sanity checks ( true for dnd auction game )