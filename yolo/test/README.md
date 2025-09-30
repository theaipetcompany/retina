# YOLO Demo Test Suite

This directory contains test cases for the YOLO demo application, focusing on unit tests for individual components.

## Test Coverage

Currently, the test suite includes:

- **Emotion System Tests**: Comprehensive tests for the emotion detection system, including mode switching, emotion analysis, and LLaMA integration.

## Requirements

To run the tests, you need:

1. Python 3.8 or higher
2. pytest
3. pytest-cov (optional, for coverage reports)

## Installation

Install the required testing packages:

```bash
# Activate your virtual environment first
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

# Install testing dependencies
pip install pytest pytest-cov
```

## Running Tests

### Basic Test Execution

To run all tests:

```bash
# From the project root directory
pytest test/

# Or with more detailed output
pytest -v test/
```

To run a specific test file:

```bash
pytest test/test_emotion_system.py
```

To run a specific test class or method:

```bash
# Run a specific test class
pytest test/test_emotion_system.py::TestEmotionSystem

# Run a specific test method
pytest test/test_emotion_system.py::TestEmotionSystem::test_analyze_focus_mode_with_distractions
```

### Test Coverage Reports

To generate a test coverage report:

```bash
# Generate coverage report for the emotion_system module
pytest --cov=src.emotion_system test/test_emotion_system.py

# Generate HTML coverage report
pytest --cov=src.emotion_system --cov-report=html test/test_emotion_system.py
```

The HTML report will be generated in the `htmlcov` directory. Open `htmlcov/index.html` in a web browser to view it.

## Test Structure

The test suite follows these principles:

1. **Isolation**: Each test runs in isolation and doesn't depend on other tests.
2. **Mocking**: External dependencies (like the LLaMA server) are mocked to avoid actual HTTP requests.
3. **Coverage**: Tests aim to cover all code paths, including edge cases and error handling.
4. **Readability**: Test methods have descriptive names and clear assertions.

## Adding New Tests

When adding new tests:

1. Follow the naming convention: `test_*.py` for test files, `test_*` for test methods.
2. Group related tests in test classes.
3. Use descriptive method names that explain what is being tested.
4. Add appropriate docstrings to explain the purpose of each test.
5. Use `setup_method` for common test fixtures.

## Troubleshooting

If you encounter issues:

- Ensure your virtual environment is activated
- Verify that pytest is installed: `pip list | grep pytest`
- Check that the Python path is correctly set up in the test files
- Make sure you're running the tests from the project root directory
