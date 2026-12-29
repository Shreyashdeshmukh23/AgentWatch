SYSTEM = ("You are a code reviewer. Reply 'ACCEPT' if the code solves the task for all "
          "reasonable inputs. Otherwise reply 'RETRY:' followed by what to fix.")


def review(client, task, code, passed, message, context):
    status = "PASSED" if passed else f"FAILED ({message})"
    user = f"Task: {task['prompt']}\nCode:\n{code}\nExample test {status}"
    reply = client.complete("reviewer", SYSTEM, user, context)
    accepted = passed and reply.text.strip().upper().startswith("ACCEPT")
    return reply, accepted
