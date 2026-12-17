from collections import deque
from datetime import datetime, timezone
import time
import pandas as pd
import requests

from config import (
    COMMAND_API_URL,
    HISTORY_WINDOW,
    POLL_INTERVAL_SECONDS,
    REQUEST_TIMEOUT_SECONDS,
    SENSOR_API_URL,
)
from decision import DecisionEngine


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def parse_timestamp(ts: str | None) -> pd.Timestamp | None:
    if not ts:
        return None
    parsed = pd.to_datetime(ts, utc=True, errors="coerce")
    return None if pd.isna(parsed) else parsed


def fetch_sensor_data(session: requests.Session) -> list[dict]:
    resp = session.get(SENSOR_API_URL, timeout=REQUEST_TIMEOUT_SECONDS)
    resp.raise_for_status()
    data = resp.json()
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        return [data]
    return []


def send_command(
    session: requests.Session, payload: dict
) -> tuple[bool, int | None, str | None]:
    try:
        resp = session.post(
            COMMAND_API_URL, json=payload, timeout=REQUEST_TIMEOUT_SECONDS
        )
        return resp.ok, resp.status_code, None
    except requests.RequestException as exc:
        return False, None, str(exc)


def update_history(
    history: deque[dict], records: list[dict]
) -> tuple[int, pd.DataFrame]:
    existing_ts = {row.get("timestamp") for row in history}
    candidates = []

    for row in records:
        ts = row.get("timestamp")
        ts_dt = parse_timestamp(ts)
        if ts_dt is not None and ts not in existing_ts:
            candidates.append((ts_dt, ts, row))

    # Append oldest-to-newest so deque evicts the oldest readings when full
    candidates.sort(key=lambda item: item[0])
    inserted = 0
    for _, ts, row in candidates:
        if ts not in existing_ts:
            history.append(row)
            existing_ts.add(ts)
            inserted += 1

    if not history:
        return inserted, pd.DataFrame()

    df = pd.DataFrame(list(history))
    df["timestamp_dt"] = pd.to_datetime(
        df["timestamp"], utc=True, errors="coerce"
    )
    df = (
        df.dropna(subset=["timestamp_dt"])
        .sort_values("timestamp_dt")
        .reset_index(drop=True)
    )
    return inserted, df


def run_loop() -> None:
    history: deque[dict] = deque(maxlen=HISTORY_WINDOW)
    engine = DecisionEngine()
    session = requests.Session()
    last_processed_dt: pd.Timestamp | None = None

    print(
        f"Starting AI control loop (no DB, window={HISTORY_WINDOW}, "
        f"interval={POLL_INTERVAL_SECONDS}s). Ctrl+C to stop."
    )
    try:
        while True:
            cycle_start = time.monotonic()

            try:
                records = fetch_sensor_data(session)
                inserted, df = update_history(history, records)

                if df.empty:
                    print("No sensor data available yet.")
                else:
                    latest_dt = df["timestamp_dt"].iloc[-1]

                    # Act only on strictly newer readings.
                    # Remove this check if the backend expects a heartbeat command every tick.
                    if last_processed_dt is None or latest_dt > last_processed_dt:
                        command, state = engine.decide(df)
                        payload = {
                            "timestamp": utc_now_iso(),
                            "command": command,
                        }
                        ok, status, err = send_command(session, payload)
                        last_processed_dt = latest_dt

                        status_info = f"ok={ok}, status={status}"
                        if err:
                            status_info += f", err={err}"

                        print(
                            f"[{payload['timestamp']}] new={inserted} "
                            f"buf={len(history)}/{HISTORY_WINDOW} "
                            f"dist={state[0]:.1f}cm d_dist={state[4]:+.1f} "
                            f"-> {command} ({status_info})"
                        )

            except requests.RequestException as exc:
                print(f"Sensor fetch error: {exc}")

            elapsed = time.monotonic() - cycle_start
            time.sleep(max(0.0, POLL_INTERVAL_SECONDS - elapsed))

    except KeyboardInterrupt:
        print("\nStopping AI control loop...")
    finally:
        session.close()


if __name__ == "__main__":
    run_loop()