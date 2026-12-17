import logging
from rcon.rcon import Rcon
from rcon.types import StructuredLogLineWithMetaData

logger = logging.getLogger(__name__)
LAST_KILLER: dict[str, tuple[str, str]] = {}

def record_kill(struct_log: StructuredLogLineWithMetaData):
    victim_id = struct_log.get("player_id_2")
    killer_name = struct_log.get("player_name_1", "Unknown")
    weapon = struct_log.get("weapon", "Unknown")
    if victim_id:
        LAST_KILLER[victim_id] = (killer_name, weapon)
        print(f"[WKM] Recorded kill: victim={victim_id} killer={killer_name} weapon={weapon}", flush=True)

def handle_chat(rcon: Rcon, struct_log: StructuredLogLineWithMetaData):
    raw_msg = struct_log.get("sub_content") or struct_log.get("message") or ""
    words = {w.strip(":.,!?").lower() for w in raw_msg.split()}
    if not ({"!wkm", "!whokilledme"} & words):
        return

    player_id = struct_log.get("player_id_1")
    print(f"[WKM] Chat command triggered by player_id={player_id} raw_msg={raw_msg!r}", flush=True)
    if not player_id:
        return

    if player_id in LAST_KILLER:
        killer, weapon = LAST_KILLER[player_id]
        reply = f"You were killed by {killer} using {weapon}."
    else:
        reply = "No recent player kill recorded for you."

    try:
        rcon.message_player(
            player_id=player_id,
            message=reply,
            save_message=False,
        )
        print(f"[WKM] Sent reply to {player_id}: {reply}", flush=True)
    except Exception as e:
        print(f"[WKM] Error sending message to {player_id}: {e!r}", flush=True)
