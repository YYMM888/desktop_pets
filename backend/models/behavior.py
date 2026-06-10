"""Pydantic models for behavior system."""

from enum import Enum

from pydantic import BaseModel, Field


class BehaviorState(str, Enum):
    IDLE = "idle"
    HAPPY = "happy"
    HUNGRY = "hungry"
    SLEEPY = "sleepy"
    PLAYING = "playing"
    EATING = "eating"
    SLEEPING = "sleeping"
    SAD = "sad"


class ActionEffect(BaseModel):
    hunger: float = 0.0
    energy: float = 0.0
    happiness: float = 0.0
    health: float = 0.0


class Action(BaseModel):
    id: str
    label: str
    icon: str = ""
    cooldown_seconds: float = 0.0
    effects: ActionEffect = Field(default_factory=ActionEffect)
    triggers_behavior: BehaviorState = BehaviorState.IDLE
    animation_duration_ms: int = 2000


class BehaviorTrigger(BaseModel):
    action_id: str


class BehaviorTransition(BaseModel):
    from_state: BehaviorState
    to_state: BehaviorState
    triggered_by: str
    animation_duration_ms: int = 2000


class BehaviorInfo(BaseModel):
    current_state: BehaviorState = BehaviorState.IDLE
    available_actions: list[Action] = Field(default_factory=list)
    animation_variant: int = 0
