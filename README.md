Digital Twin AI Control Loop

Lightweight polling and command loop for the LEGO car Digital Twin project.
Polls ultrasound/gyro sensor readings from the REST API, applies rule-based decisions
(placeholder for a future RL model), and posts movement commands.

## Setup

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows (PowerShell):
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

## Run Locally 
Start the AI loop in a terminal:
   ```bash
   python main.py
   ```
## Configuration

Update `SENSOR_API_URL`, `COMMAND_API_URL`, and command strings in `config.py`
to match the backend team's live endpoints.