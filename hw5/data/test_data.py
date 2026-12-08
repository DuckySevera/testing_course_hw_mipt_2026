from data.models import ConfirmScenario, Credentials, PromptScenario

VALID_PASSWORD = "pwd"

VALID_CREDENTIALS_CASES: list[tuple[str, Credentials]] = [
    ("standard-user", Credentials(username="student", password=VALID_PASSWORD)),
    ("user-with-digits", Credentials(username="qa_engineer_42", password=VALID_PASSWORD)),
    ("user-with-spaces", Credentials(username="John Doe", password=VALID_PASSWORD)),
]

INVALID_CREDENTIALS_CASES: list[tuple[str, Credentials]] = [
    ("wrong-password", Credentials(username="student", password="wrong_password")),
    ("empty-password", Credentials(username="student", password="")),
    ("empty-username", Credentials(username="", password=VALID_PASSWORD)),
    ("both-empty", Credentials(username="", password="")),
    ("uppercase-password", Credentials(username="student", password="PWD")),
]

EXPECTED_TABLE_COLUMNS: set[str] = {"Name", "CPU", "Disk", "Memory", "Network"}
EXPECTED_TABLE_PROCESSES: set[str] = {"Chrome", "Firefox", "System", "Internet Explorer"}

EXPECTED_ALERT_MESSAGE = "Today is a working day.\nOr less likely a holiday."
EXPECTED_CONFIRM_MESSAGE = "Today is Friday.\nDo you agree?"
EXPECTED_PROMPT_MESSAGE = "Choose \"cats\" or 'dogs'.\nEnter your value:"

CONFIRM_SCENARIOS: list[ConfirmScenario] = [
    ConfirmScenario(name="confirm-accept", accept=True, expected_followup_message="Yes"),
    ConfirmScenario(name="confirm-dismiss", accept=False, expected_followup_message="No"),
]

PROMPT_SCENARIOS: list[PromptScenario] = [
    PromptScenario(
        name="prompt-custom-value",
        accept=True,
        input_value="dogs",
        expected_followup_message="User value: dogs",
    ),
    PromptScenario(
        name="prompt-default-value",
        accept=True,
        input_value=None,
        expected_followup_message="User value: cats",
    ),
    PromptScenario(
        name="prompt-cancel",
        accept=False,
        input_value=None,
        expected_followup_message="User value: no answer",
    ),
]
