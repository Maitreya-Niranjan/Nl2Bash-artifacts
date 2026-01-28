import re

def normalize(cmd: str) -> str:
    if not cmd:
        return ""

    cmd = cmd.strip()

    # remove role tokens
    cmd = cmd.replace("<|assistant|>", "").strip()

    # remove trailing semicolons
    if cmd.endswith(";"):
        cmd = cmd[:-1]

    # collapse whitespace
    cmd = re.sub(r"\s+", " ", cmd)

    return cmd
