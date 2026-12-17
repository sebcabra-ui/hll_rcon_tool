from rcon.rcon import Rcon
from rcon.types import StructuredLogLineWithMetaData

LAST_KILLER: dict[str, tuple[str, str]] = {}

def record_kill(struct_log: StructuredLogLineWithMetaData):
    victim_id = struct_log.get("player_id_2")
    killer_name = struct_log.get("player_name_1", "Unknown")
    weapon = struct_log.get("weapon", "Unknown")
    if victim_id:
        LAST_KILLER[victim_id] = (killer_name, weapon)

def handle_chat(rcon: Rcon, struct_log: StructuredLogLineWithMetaData):
    sub_content = struct_log.get("sub_content") or ""
    words = {w.lower() for w in sub_content.split()}
    if not ({"!wkm", "!whokilledme"} & words):
        return

    player_id = struct_log.get("player_id_1")
    if not player_id:
        return

    if player_id in LAST_KILLER:
        killer, weapon = LAST_KILLER[player_id]
        reply = f"You were killed by {killer} using {weapon}."
    else:
        reply = "No recent player kill recorded for you."

    rcon.message_player(
        player_id=player_id,
        message=reply,
        save_message=False,
    )
