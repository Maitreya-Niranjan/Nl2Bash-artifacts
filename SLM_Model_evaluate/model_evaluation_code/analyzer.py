ALLOWED_COMMANDS = {
    "pwd","ls","cd","touch","mkdir","rmdir","cat","head",
    "tail","wc","cp","mv","chmod","basename","dirname"
}

ILLEGAL_TOKENS = ["|", ">", "<", "&&", ";"]
ROLE_TOKENS = {"<|assistant|>", "<|user|>"}

def analyze(output: str):
    output = output.strip()

    if not output:
        return {
            "empty": True,
            "allowed_command": False,
            "illegal_construct": False,
            "prose": False,
        }

    if "```" in output or "\n" in output:
        return {
            "empty": False,
            "allowed_command": False,
            "illegal_construct": False,
            "prose": True,
        }

    tokens = output.split()

    if tokens[0] in ROLE_TOKENS:
        return {
            "empty": False,
            "allowed_command": False,
            "illegal_construct": False,
            "prose": True,
        }

    cmd = tokens[0]

    return {
        "empty": False,
        "allowed_command": cmd in ALLOWED_COMMANDS,
        "illegal_construct": any(t in output for t in ILLEGAL_TOKENS),
        "prose": False,
    }
