"""Validate chat turns and adapt system messages to the tokenizer."""


def text_field(row, name):
    value = row.get(name)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name!r} must be a non-empty string")
    return value


def chat_messages(messages, tokenizer=None):
    if not isinstance(messages, list) or not messages:
        raise ValueError("messages must be a non-empty list")
    turns = []
    for message in messages:
        if not isinstance(message, dict):
            raise ValueError("each message must be an object")
        turns.append({"role": message.get("role"), "content": text_field(message, "content")})
    if turns[0]["role"] == "system" and tokenizer is not None and "<start_of_turn>" in str(tokenizer.chat_template):
        system = turns.pop(0)["content"]
        if not turns or turns[0]["role"] != "user":
            raise ValueError("the system message must be followed by a user turn")
        turns[0]["content"] = system + "\n\n" + turns[0]["content"]
    start = 1 if turns[0]['role'] == 'system' else 0
    if start and len(turns) == 1:
        raise ValueError("the system message must be followed by a user turn")
    for index, turn in enumerate(turns[start:]):
        expected = "user" if index % 2 == 0 else "assistant"
        if turn["role"] != expected:
            raise ValueError(f"expected {expected!r} at turn {index + 1}")
    return turns
