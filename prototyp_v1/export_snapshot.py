from config import HA_SNAPSHOT_PATH, HA_TOKEN, HA_WS_URL
from home_assistant_client import HomeAssistantClient, save_snapshot

data = HomeAssistantClient(ws_url=HA_WS_URL, token=HA_TOKEN).fetch_environment_data()
save_snapshot(data, HA_SNAPSHOT_PATH)
print(f"Ulozene do {HA_SNAPSHOT_PATH}")