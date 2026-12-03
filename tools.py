"""Math tools adapted from the notebook's final exercise and arithmetic examples."""

import math
import re

from langchain_core.tools import tool


@tool
def add_numbers(inputs: str) -> dict:
    """Adds all numeric values found in the input string."""
    numbers = [float(num) for num in re.findall(r"-?\d+(?:\.\d+)?", inputs)]
    return {"result": sum(numbers)}


@tool
def subtract_numbers(inputs: str) -> dict:
    """Extracts numbers from a string and successively subtracts each number after the first from the first number. Example: '100, 20, 10' gives 70."""
    numbers = [float(num) for num in re.findall(r"-?\d+(?:\.\d+)?", inputs)]
    if not numbers:
        return {"result": 0}
    result = numbers[0]
    for num in numbers[1:]:
        result -= num
    return {"result": result}


@tool
def multiply_numbers(inputs: str) -> dict:
    """Extracts numbers from a string and calculates their product."""
    numbers = [float(num) for num in re.findall(r"-?\d+(?:\.\d+)?", inputs)]
    if not numbers:
        return {"result": 1}
    result = 1
    for num in numbers:
        result *= num
    return {"result": result}


@tool
def divide_numbers(inputs: str) -> dict:
    """Extracts numbers from a string and divides the first by each subsequent number."""
    numbers = [float(num) for num in re.findall(r"-?\d+(?:\.\d+)?", inputs)]
    if not numbers:
        return {"result": 0}
    if any(num == 0 for num in numbers[1:]):
        return {"result": "Cannot divide by zero."}
    result = numbers[0]
    for num in numbers[1:]:
        result /= num
    return {"result": result}


def calculate_power(input_text: str) -> dict:
    """Calculate x^y from '5^2', '2 to the power of 3', or two numbers.

    This function intentionally preserves the completed exercise's parsing behavior.
    """
    match = re.search(r"(\d+(?:\.\d+)?)\s*\^+\s*(\d+(?:\.\d+)?)", input_text)
    if match:
        base = float(match.group(1))
        exponent = float(match.group(2))
        return {"result": base ** exponent}

    match = re.search(
        r"(\d+(?:\.\d+)?)\s*(?:to\s+the\s+power\s+of)\s*(\d+(?:\.\d+)?)",
        input_text,
        re.IGNORECASE,
    )
    if match:
        base = float(match.group(1))
        exponent = float(match.group(2))
        return {"result": base ** exponent}

    try:
        numbers = [float(num) for num in input_text.replace(",", " ").split()]
        if len(numbers) != 2:
            return {"result": "Invalid input. Please provide exactly two numbers."}
        base, exponent = numbers
        return {"result": base ** exponent}
    except ValueError:
        return {
            "result": "Invalid input format. Provide input like '2 3', '2^3', or '2 to the power of 3'."
        }


@tool
def power_tool(input_text: str) -> dict:
    """Calculates the power of a number (x^y). Accepts '2 3', '5^2', or '2 to the power of 3'."""
    return calculate_power(input_text)


@tool
def square_root(inputs: str) -> dict:
    """Calculates the real square root of one number. Pass a single numeric value, e.g. '256'."""
    try:
        number = float(inputs.strip())
    except ValueError:
        return {"result": "Please provide one number for the square root."}
    if number < 0:
        return {"result": "A negative number has no real square root."}
    return {"result": math.sqrt(number)}


MATH_TOOLS = [
    add_numbers,
    subtract_numbers,
    multiply_numbers,
    divide_numbers,
    power_tool,
    square_root,
]
