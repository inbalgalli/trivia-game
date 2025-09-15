import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


TOTAL_LOCAL_QUESTIONS = 50
QUESTIONS_PER_CATEGORY = 5

# CR: this is a const. use UPPER_CASE
default_log_path = Path("logs") / "trivia_game.log"
LOGS_PATH = os.getenv("LOGS_PATH", default_log_path)
if not Path(LOGS_PATH).exists():
    Path(LOGS_PATH).parent.mkdir(parents=True, exist_ok=True)

# this definitely needs a default values (like the logs)
LOCAL_QUESTIONS_PATH = os.getenv("QUESTIONS_PATH")
API_QUESTIONS_BASE_URL = os.getenv("API_QUESTIONS_BASE_URL")

RESPONSE_CODE_DICTIONARY = {
    0: "Success: The API request was successful.",
    1: "No Results or Could not return results.\
        The API doesn't have enough questions for your query.\
        (Ex. Asking for 50 Questions in a Category that only has 20.)",
    2: "Invalid Parameter: Contains an invalid parameter.",
    3: "Token Not Found: Session Token does not exist.",
    4: "Token Empty: Session Token has returned all possible questions for the specified query.\
        Resetting the Token is necessary.",
    5: "Rate Limit Exceeded: The user has sent too many requests within the given time.\
        Please wait a few seconds before sending a new request.",
}
