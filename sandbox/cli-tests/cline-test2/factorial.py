def factorial(n: int) -> int:
    """
    Calculate the factorial of a non-negative integer.

    The factorial of a non-negative integer n is the product of all positive integers less than or equal to n.
    It's denoted as n! and is defined as:
    n! = n * (n-1) * (n-2) * ... * 1
    0! is defined as 1

    Args:
        n (int): A non-negative integer whose factorial is to be calculated

    Returns:
        int: The factorial of the given number

    Raises:
        ValueError: If n is a negative integer

    Examples:
        >>> factorial(5)
        120
        >>> factorial(0)
        1
        >>> factorial(1)
        1
    """
    if n < 0:
        raise ValueError("Factorial is not defined for negative numbers")
    if n == 0 or n == 1:
        return 1
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result