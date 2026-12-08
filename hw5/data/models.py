from dataclasses import dataclass


@dataclass(frozen=True)
class Credentials:
    username: str
    password: str


@dataclass(frozen=True)
class DialogRecord:
    dialog_type: str
    message: str


@dataclass(frozen=True)
class ConfirmScenario:
    name: str
    accept: bool
    expected_followup_message: str


@dataclass(frozen=True)
class PromptScenario:
    name: str
    accept: bool
    input_value: str | None
    expected_followup_message: str
