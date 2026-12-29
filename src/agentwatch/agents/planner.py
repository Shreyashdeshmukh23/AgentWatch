SYSTEM = "You are a planner. Give a short plan (at most 4 steps) to solve the task. No code."


def plan(client, task, context):
    user = f"Task: {task['prompt']}\nExample test: {task['visible_tests'][0]}"
    return client.complete("planner", SYSTEM, user, context)
