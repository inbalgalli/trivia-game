# GENERAL CR 1: note if you would use type checks (mypy): you would see some problems with the code
# GENERAL CR 2: Why not use some kind of CLI library like click or argparse ot typer? everything is much simpler
# GENERAL CR 3: You are not checking that the questions input has the right structure, this is very problematic, especially if the user provides the questions paths

import random
import requests
import html
import json
from pathlib import Path  # thank you for using pathlib and NOT os.path
import logging
from collections import defaultdict  # CR: this is a nice touch


from config import (
    LOCAL_QUESTIONS_PATH,
    API_QUESTIONS_BASE_URL,
    RESPONSE_CODE_DICTIONARY,
    TOTAL_LOCAL_QUESTIONS,
    QUESTIONS_PER_CATEGORY,
    LOGS_PATH,
)

logger = logging.getLogger(__name__)
logging.basicConfig(
    filename=LOGS_PATH,
    filemode="a",
    level=logging.INFO,  # CR: if you using a logger and dotenv, let me control the logging level from the .env file (with some default)
    format="%(asctime)s - %(levelname)s - %(message)s",
)


# CR: this class is way too long
class TriviaGame:
    def __init__(self, use_api: bool, num_questions: int) -> None:
        # CR: This class does 2 very different things, it gets questions, and then it uses them. This should be separated, The input should be just a bunch of questions (so not need for "use_api" or "question_number")
        self.use_api: bool = use_api
        self.num_questions: int = num_questions
        self.skips_remaining: list = [2, 2]  # Each player gets 2 skips

        if use_api:
            self.questions: dict = self.fetch_api_questions()
        else:
            self.questions: dict = self.load_local_questions(Path(LOCAL_QUESTIONS_PATH))

        self.scores: list = [0, 0]  # Player 1 and Player 2 scores
        self.current_player: bool = 0  # 0 for Player 1, 1 for Player 2

    # CR: good separation of "private" functions (starting with '_') and public
    def _load_questions_from_file(self, file_path: Path) -> dict:
        if not file_path.exists():
            logger.error(f"Questions file not found at {file_path}")
            self.exit_with_error()
        # because you are using Path, this context manager is redundant. you can just do `json.loads(file_path.read_text())` - it will take care of everything
        with file_path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def _filter_local_question(self, questions_data: dict) -> dict:
        # CR: this is a confusing function. I'm not sure I understand what's going on here. This is more "randomly picking" questions, not filtering them by some condition
        questions_numbers = random.sample(
            range(0, TOTAL_LOCAL_QUESTIONS), self.num_questions
        )
        categories = list(questions_data.keys())
        filtered = defaultdict(list)

        for question_index in questions_numbers:
            bucket = question_index // QUESTIONS_PER_CATEGORY
            category = categories[bucket]
            filtered[category].append(
                questions_data[category][question_index % QUESTIONS_PER_CATEGORY]
            )

        logger.info(
            f"Filtered {self.num_questions} questions with categories: {list(filtered.keys())}"
        )
        return filtered

    # CR: as mentioned before - all the questions fetching/loading/parsing and such should be done in a different place.
    def load_local_questions(self, file_path: Path) -> dict:
        questions_data = self._load_questions_from_file(file_path)
        return self._filter_local_question(questions_data)

    def fetch_api_questions(self) -> dict:
        api_data = self._fetch_api_data()
        return self._process_api_data(api_data)

    def _fetch_api_data(self) -> list:
        params = {
            "amount": self.num_questions,
            "type": "multiple",
        }

        if not API_QUESTIONS_BASE_URL:
            # CR: feels that most of the places where you have this pattern of "log error and exit" could have been united into 1 function that does both, or just throwing an exception and catching and logging in in the outer most stack-frame (the main function)
            logger.error("API_QUESTIONS_BASE_URL is not set in environment variables")
            self.exit_with_error()

        response = requests.get(API_QUESTIONS_BASE_URL, params=params)
        if response.status_code != 200:
            # CR: copy-paste
            logger.error(f"API request failed with status code {response.status_code}")
            self.exit_with_error()

        response_result = response.json()
        if response_result["response_code"] != 0:
            logger.error(
                RESPONSE_CODE_DICTIONARY.get(
                    response_result["response_code"], "Unknown error"
                )
            )
            self.exit_with_error()

        logger.info(RESPONSE_CODE_DICTIONARY.get(response_result["response_code"]))
        return response_result["results"]

    # CR: a bad name because its a confusing name. this is not the processing API data, it's the API's response. I was confused until I looked at the implementation
    def _process_api_data(self, api_data: list) -> dict:
        questions_dict = defaultdict(list)
        for question in api_data:
            category = html.unescape(question["category"])

            correct_answer = html.unescape(question["correct_answer"])
            answers = [
                html.unescape(question["incorrect_answers"][0]),
                html.unescape(question["incorrect_answers"][1]),
                html.unescape(question["incorrect_answers"][2]),
                correct_answer,
            ]
            random.shuffle(answers)

            correct_index = answers.index(correct_answer)

            # Assign points based on difficulty
            points = (
                1
                if question["difficulty"] == "easy"
                else (2 if question["difficulty"] == "medium" else 3)
            )

            question_formatted_dict = {
                "question": html.unescape(question["question"]),
                "answers": answers,
                "correct": correct_index,
                "points": points,
            }

            questions_dict[category].append(question_formatted_dict)

        logger.info(
            f"Fetched {self.num_questions} questions from api with categories: {list(questions_dict.keys())}"
        )
        return questions_dict

    def get_available_categories(self) -> list:
        # CR: what is 'if question' - if it's not an empty string or what?
        return [cat for cat, questions in self.questions.items() if questions]

    def choose_category(self) -> str | None:
        available_categories = self.get_available_categories()

        # CR: this is "if it's an empty list, right?"
        if not available_categories:
            return None

        print(f"\nAvailable categories for Player {self.current_player + 1}:")
        for i, category in enumerate(available_categories, 1):
            num_questions = len(self.questions[category])
            print(f"{i}. {category} ({num_questions} questions remaining)")

        while True:
            try:
                choice = int(input("Choose a category (number): "))
                if 1 <= choice <= len(available_categories):
                    return available_categories[choice - 1]
                print("Invalid choice. Please try again.")
            except ValueError:
                print("Please enter a number.")

    # CR: working with a dict when you have a known structure that you use a lot (like for a question) is a bad idea (and, also tiring). Use pydantic, or dataclass
    def display_question(self, question_dict: dict) -> None:
        print(f"\nPlayer {self.current_player + 1}'s turn:")
        print("\n" + question_dict["question"])
        for i, answer in enumerate(question_dict["answers"]):
            print(f"{i + 1}. {answer}")

    def get_player_answer(self, num_answers: int) -> int:
        while True:
            # CR: all of the printing (first 3 statements) chould have been extrate to a smaller method, to let me focus on "getting the answear"
            print(
                f"\nPlayer {self.current_player + 1}, you have {self.skips_remaining[self.current_player]} skips remaining."
            )

            added_message = (
                ", or 'S' to skip this question"
                if self.skips_remaining[self.current_player] > 0
                else ""
            )
            print(f"Enter your answer number{added_message}")
            choice = input(f"Choose your answer (1-{num_answers}): ").strip().upper()

            if choice == "S":
                if self.skips_remaining[self.current_player] > 0:
                    self.skips_remaining[self.current_player] -= 1
                    return -1
                else:
                    print("\nNo skips remaining! Please answer the question.")
                    continue

            try:
                answer = int(choice)
                if 1 <= answer <= num_answers:
                    return answer - 1  # Convert to 0-based index
                print("Invalid choice. Please try again.")
            except ValueError:
                print("Please enter a number or 'S' to skip.")

    def current_players_turn(
        self,
        answer: int,
        current_question: dict,
        after_previous_player_wrong: bool = False,
    ):
        is_correct = 0
        if answer == -1:
            print("Question skipped!")
            next_player_turn = self.current_player
        elif answer == current_question["correct"]:
            is_correct = 1
            points = current_question.get("points")
            print(f"Correct! You get {points} point{'s' if points > 1 else ''}!")
            self.scores[self.current_player] += points
            next_player_turn = 1 - self.current_player
        else:
            print("\nSorry, that's incorrect!")
            # if player got their turn from a wrong question of previous player, they get to do next round as well
            next_player_turn = (
                self.current_player
                if after_previous_player_wrong
                else 1 - self.current_player
            )

        return next_player_turn, is_correct

    def print_game_over_results(self) -> None:
        print("\n" + "=" * 40)
        print("Game Over!")
        print("Final scores:")
        print(f"Player 1: {self.scores[0]}")
        print(f"Player 2: {self.scores[1]}")

        if self.scores[0] > self.scores[1]:
            print("Player 1 wins!")
        elif self.scores[1] > self.scores[0]:
            print("Player 2 wins!")
        else:
            print("It's a tie!")

    def play(self) -> None:
        print("Welcome to the Trivia Game!")
        print("Player 1 vs Player 2")
        print("-" * 30)

        game_continues = True
        while game_continues:
            category = self.choose_category()
            if not category:  # No categories left
                break

            current_question = self.questions[category].pop(0)
            self.display_question(current_question)

            # First player's attempt
            answer = self.get_player_answer(len(current_question["answers"]))
            next_player, is_correct = self.current_players_turn(
                answer, current_question, after_previous_player_wrong=False
            )
            # if player skipped or got it right
            if next_player == self.current_player or is_correct == 1:
                self.current_player = next_player
            else:
                # Second player's attempt if first was wrong
                self.current_player = next_player
                answer = self.get_player_answer(len(current_question["answers"]))
                next_player, _ = self.current_players_turn(
                    answer, current_question, after_previous_player_wrong=is_correct
                )
                self.current_player = next_player

            current_scores = f"\nCurrent scores - Player 1: {self.scores[0]}, Player 2: {self.scores[1]}"
            print(current_scores)
            logger.info(current_scores)

        # Game over - announce results
        self.print_game_over_results()

    def exit_with_error(self) -> None:
        print("Exiting the game due to an error. Please check the logs for details.")
        exit(1)


# Start the game
if __name__ == "__main__":
    # Ask user for game mode
    print("Welcome to Trivia Game!")
    print("1. Play with local questions")
    print("2. Play with questions from Open Trivia Database")

    while True:
        try:
            mode = int(input("Choose game mode (1 or 2): "))
            if mode in [1, 2]:
                break
            print("Invalid choice. Please enter 1 or 2.")
        except ValueError:
            print("Please enter a number.")

    use_api = mode - 1  # 0 for local, 1 for API
    while True:
        try:
            num_questions = int(
                input("How many questions would you like to play with? (5-50): ")
            )
            if 5 <= num_questions <= 50:
                break
            print("Please enter a number between 5 and 50.")
        except ValueError:
            print("Please enter a valid number.")

    game = TriviaGame(use_api=use_api, num_questions=num_questions)
    game.play()
