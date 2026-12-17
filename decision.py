import numpy as np
import pandas as pd
from config import (
    CMD_GO_STRAIGHT,
    CMD_STOP,
    CMD_TURN_LEFT,
    CMD_TURN_RIGHT,
    STOP_DISTANCE_CM,
    TURN_DISTANCE_CM,
)


class DecisionEngine:
    def __init__(self) -> None:
        # Later, load your RL model/policy here (e.g., PyTorch / Stable-Baselines3)
        self.model = None

    def build_state_vector(self, df: pd.DataFrame) -> np.ndarray:
        latest = df.iloc[-1]
        prev = df.iloc[-2] if len(df) >= 2 else latest

        distance = float(latest.get("distance", np.nan))
        prev_distance = float(prev.get("distance", distance))
        delta_distance = distance - prev_distance

        rotation_1 = float(latest.get("rotation_1", 0.0))
        rotation_2 = float(latest.get("rotation_2", 0.0))
        steer_rotation = float(latest.get("steer_rotation", 0.0))

        return np.array(
            [distance, rotation_1, rotation_2, steer_rotation, delta_distance],
            dtype=np.float32,
        )

    def decide(self, df: pd.DataFrame) -> tuple[str, np.ndarray]:
        if df.empty:
            return CMD_STOP, np.zeros(5, dtype=np.float32)

        state = self.build_state_vector(df)
        distance = float(state[0])
        steer_rotation = float(state[3])

        # RL model hook:
        # if self.model is not None:
        #     action_idx = int(self.model.predict(state))
        #     return [CMD_GO_STRAIGHT, CMD_TURN_LEFT, CMD_TURN_RIGHT, CMD_STOP][action_idx], state

        # Rule-based baseline
        if np.isnan(distance) or distance < STOP_DISTANCE_CM:
            return CMD_STOP, state
        if distance < TURN_DISTANCE_CM:
            return (CMD_TURN_LEFT if steer_rotation >= 0 else CMD_TURN_RIGHT), state
        return CMD_GO_STRAIGHT, state