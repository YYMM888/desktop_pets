"""Application-wide constants."""

from pathlib import Path

APP_NAME = "DesktopPet"
APP_VERSION = "1.0.0"

# Server
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 18721

# Paths
DATA_DIR = Path("user_data")
DEFAULTS_DIR = Path(__file__).parent.parent / "data" / "defaults"
BACKUPS_DIR = DATA_DIR / "backups"
LOGS_DIR = DATA_DIR / "logs"

# File names
CONFIG_FILE = "config.json"
PET_STATE_FILE = "pet_state.json"
INTERACTIONS_FILE = "interactions.json"
REMINDERS_FILE = "reminders.json"
ACTIONS_FILE = "actions.json"

# Write queue
WRITE_DEBOUNCE_MS = 500
WRITE_QUEUE_MAX_SIZE = 100

# Event queue
EVENT_QUEUE_MAX_SIZE = 1000
EVENT_DEDUP_WINDOW_MS = 200

# Scheduler intervals
DECAY_INTERVAL_SECONDS = 60
WRITE_FLUSH_INTERVAL_MS = 500
BACKUP_INTERVAL_SECONDS = 300

# Behavior thresholds
HUNGER_THRESHOLD = 70.0
ENERGY_THRESHOLD = 20.0
HAPPINESS_THRESHOLD = 25.0

# Stat boundaries
STAT_MIN = 0.0
STAT_MAX = 100.0

# Decay rates (per decay interval)
DEFAULT_HUNGER_RATE = 0.5
DEFAULT_ENERGY_RATE = -0.3
DEFAULT_HAPPINESS_RATE = -0.2

# Storage limits
MAX_INTERACTION_RECORDS = 50000
LOG_RETENTION_DAYS = 7
MAX_BACKUP_COUNT = 10

# Cache
CACHE_MAX_ENTRIES = 512
CACHE_DEFAULT_TTL_SECONDS = 30

# Lock timeout
LOCK_TIMEOUT_SECONDS = 5.0

# Interaction query
MAX_QUERY_LIMIT = 1000
DEFAULT_QUERY_LIMIT = 50
