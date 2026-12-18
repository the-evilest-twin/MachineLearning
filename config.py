SENSOR_API_URL = "https://backend-rrs9.onrender.com/mock/state"
COMMAND_API_URL = "https://backend-rrs9.onrender.com/ai/test"

POLL_INTERVAL_SECONDS = 0.5
REQUEST_TIMEOUT_SECONDS = 2.0

HISTORY_WINDOW = 20

# Replace with exact values expected by the backend command endpoint
CMD_GO_STRAIGHT = "1"#"GO_STRAIGHT"
CMD_TURN_LEFT = "2"#"TURN_LEFT"
CMD_TURN_RIGHT = "3"#"TURN_RIGHT"
CMD_STOP = "4"#"STOP"

# Simple placeholder safety thresholds (cm)
STOP_DISTANCE_CM = 20.0
TURN_DISTANCE_CM = 40.0