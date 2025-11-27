from langchain.tools import tool

@tool
def calculator(expression: str) -> str:
    """Solve math expressions like 2+2 or 10*5."""
    try:
        return str(eval(expression))
    except:
        return "Invalid math expression."
