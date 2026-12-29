import re

SYSTEM = "You are a Python programmer. Reply with one ```python code block and nothing else."


def extract_code(text):
    match = re.search(r"```(?:python|py)?[ \t]*\n(.*?)```", text, re.S)
    return (match.group(1) if match else text).strip()


def write_code(client, task, plan_text, feedback, context):
    user = (f"Task: {task['prompt']}\nFunction name: {task['entry_point']}\n"
            f"Example test: {task['visible_tests'][0]}\nPlan: {plan_text}")
    if feedback:
        user += f"\nYour previous attempt was rejected:\n{feedback}"
    reply = client.complete("coder", SYSTEM, user, context)
    return reply, extract_code(reply.text)
