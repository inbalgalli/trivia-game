# Trivia Game

A two-player trivia game where players take turns answering questions from various categories. The game supports both local questions and questions from the Open Trivia Database.

## Features

- **Two-Player Mode**: Players take turns answering questions at the same computer
- **Multiple Categories**: Questions are organized by categories (e.g., Science, Nature, Geography, Art)
- **Dynamic Point System**: 
    - Local question bank : 1-5 points
    - Online questions from Open Trivia Database
        - Easy questions: 1 point
        - Medium questions: 2 points
        - Hard questions: 3 points
- **Skip Feature**: Each player gets 2 skips per game to pass on difficult questions
- **Category Selection**: Players can choose their preferred category on their turn
- **Dual Question Sources**:
  - Local question bank
  - Online questions from Open Trivia Database
- **Configurable Game Length**: Choose between 5-50 questions per game

## How to Play

1. **Starting the Game**:
   ```bash
   python TriviaGame.py
   ```

2. **Game Mode Selection**:
   - Choose mode 1 for local questions
   - Choose mode 2 for online questions from Open Trivia Database
   - Enter the number of questions you want to play with (5-50)

3. **Gameplay**:
   - Players take turns answering questions
   - On your turn:
     1. Choose a category from the available options
     2. Read the question and available answers
     3. Enter the number of your chosen answer (1-4)
     4. Optionally, enter 'S' to skip the question (if you have skips remaining)

4. **Scoring System**:
   - If first player answers correctly:
     - They get the points
     - Turn passes to other player
   - If first player answers incorrectly:
     - Second player gets a chance to answer the same question
     - If second player answers correctly, they get the points
     - Second player gets the next question regardless

5. **Question Points**:
   - Local questions: 1-2 points
   - API questions:
     - Easy: 1 point
     - Medium: 2 points
     - Hard: 3 points

6. **Game End**:
   - Game ends when all selected questions have been answered
   - Final scores are displayed
   - Winner is announced (or tie is declared)

## Requirements

- Python 3.9 or higher
- Required packages:
  - requests (for API integration)
  - python-dotenv 

## Configuration

The game uses a configuration file (`config.py`) that contains:
- Paths for local questions
- API endpoint configuration
- Logging settings
- Game constants

## Logging

The game maintains logs of:
- Question fetching and filtering
- Score updates
- API responses
- Error conditions

## Error Handling

The game includes robust error handling for:
- API connection issues
- File loading problems
- Invalid user inputs
- Configuration errors

Errors are logged to the configured log file for troubleshooting.
