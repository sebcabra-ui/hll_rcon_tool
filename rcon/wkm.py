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
        logger.info("WKM recorded kill: victim=%s killer=%s weapon=%s", victim_id, killer_name, weapon)

def handle_chat(rcon: Rcon, struct_log: StructuredLogLineWithMetaData):
    raw_msg = struct_log.get("sub_content") or struct_log.get("message") or ""
    words = {w.strip(":.,!?").lower() for w in raw_msg.split()}
    if not ({"!wkm", "!whokilledme"} & words):
        return

    player_id = struct_log.get("player_id_1")
    logger.info("WKM triggered by player_id=%s raw_msg=%r", player_id, raw_msg)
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
        logger.info("WKM sent reply to %s: %s", player_id, reply)
    except Exception:
        logger.exception("WKM failed to send message to %s", player_id)
