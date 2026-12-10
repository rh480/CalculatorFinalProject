# app/operations.py

"""
Module: operations.py

This module contains basic arithmetic functions that perform addition, subtraction,
multiplication, and division of two numbers. These functions are foundational for
building more complex applications, such as calculators or financial tools.

Functions:
- add(a: Union[int, float], b: Union[int, float]) -> Union[int, float]: Returns the sum of a and b.
- subtract(a: Union[int, float], b: Union[int, float]) -> Union[int, float]: Returns the difference when b is subtracted from a.
- multiply(a: Union[int, float], b: Union[int, float]) -> Union[int, float]: Returns the product of a and b.
- divide(a: Union[int, float], b: Union[int, float]) -> float: Returns the quotient when a is divided by b. Raises ValueError if b is zero.
- power(a, b): Returns a raised to the power b. Raises ValueError for a zero base with a
  negative exponent, an exponent beyond +/- 1000, a result too large for a float, or a
  result that is not a real number.
- modulus(a, b): Returns the remainder of a divided by b. Raises ValueError if b is zero.

Usage:
These functions can be imported and used in other modules or integrated into APIs
to perform arithmetic operations based on user input.
"""

from typing import Union  # Import Union for type hinting multiple possible types

# Define a type alias for numbers that can be either int or float
Number = Union[int, float]

def add(a: Number, b: Number) -> Number:
    """
    Add two numbers and return the result.

    Parameters:
    - a (int or float): The first number to add.
    - b (int or float): The second number to add.

    Returns:
    - int or float: The sum of a and b.

    Example:
    >>> add(2, 3)
    5
    >>> add(2.5, 3)
    5.5
    """
    # Perform addition of a and b
    result = a + b
    return result

def subtract(a: Number, b: Number) -> Number:
    """
    Subtract the second number from the first and return the result.

    Parameters:
    - a (int or float): The number from which to subtract.
    - b (int or float): The number to subtract.

    Returns:
    - int or float: The difference between a and b.

    Example:
    >>> subtract(5, 3)
    2
    >>> subtract(5.5, 2)
    3.5
    """
    # Perform subtraction of b from a
    result = a - b
    return result

def multiply(a: Number, b: Number) -> Number:
    """
    Multiply two numbers and return the product.

    Parameters:
    - a (int or float): The first number to multiply.
    - b (int or float): The second number to multiply.

    Returns:
    - int or float: The product of a and b.

    Example:
    >>> multiply(2, 3)
    6
    >>> multiply(2.5, 4)
    10.0
    """
    # Perform multiplication of a and b
    result = a * b
    return result

def divide(a: Number, b: Number) -> float:
    """
    Divide the first number by the second and return the quotient.

    Parameters:
    - a (int or float): The dividend.
    - b (int or float): The divisor.

    Returns:
    - float: The quotient of a divided by b.

    Raises:
    - ValueError: If b is zero, as division by zero is undefined.

    Example:
    >>> divide(6, 3)
    2.0
    >>> divide(5.5, 2)
    2.75
    >>> divide(5, 0)
    Traceback (most recent call last):
        ...
    ValueError: Cannot divide by zero!
    """
    # Check if the divisor is zero to prevent division by zero
    if b == 0:
        # Raise a ValueError with a descriptive message
        raise ValueError("Cannot divide by zero!")
    
    # Perform division of a by b and return the result as a float
    result = a / b
    return result


MAX_EXPONENT = 1000  # guards against requests like 2 ** 10_000_000 that would hog the CPU


def power(a: Number, b: Number) -> float:
    """
    Raise the first number to the power of the second.

    Parameters:
    - a (int or float): The base.
    - b (int or float): The exponent (limited to +/- 1000).

    Returns:
    - float: a raised to the power b.

    Raises:
    - ValueError: If the result is undefined, not a real number, or too large.

    Example:
    >>> power(2, 10)
    1024.0
    """
    a, b = float(a), float(b)
    if abs(b) > MAX_EXPONENT:
        raise ValueError(f"Exponent must be between -{MAX_EXPONENT} and {MAX_EXPONENT}")
    if a == 0 and b < 0:
        raise ValueError("Zero cannot be raised to a negative power")
    try:
        result = a ** b
    except OverflowError:
        raise ValueError("Result is too large")
    if isinstance(result, complex):  # e.g. (-8) ** (1/3) has no real answer
        raise ValueError("Result is not a real number")
    return result


def modulus(a: Number, b: Number) -> Number:
    """
    Return the remainder when the first number is divided by the second.

    Raises:
    - ValueError: If b is zero.

    Example:
    >>> modulus(10, 3)
    1
    """
    if b == 0:
        raise ValueError("Cannot take modulus by zero!")
    return a % b
