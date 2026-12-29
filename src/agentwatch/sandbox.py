"""Run generated code against assert statements, isolated from your machine."""
import secrets
import subprocess
import sys
import tempfile
import uuid


class SandboxError(RuntimeError):
    """The sandbox itself is broken. This must never be counted as a task failure."""


def check_sandbox(cfg):
    if cfg["sandbox"] == "subprocess":
        if cfg["provider"] != "mock":
            raise SandboxError("subprocess sandbox is only allowed with the mock provider")
        return
    if cfg["sandbox"] != "docker":
        raise SandboxError(f"Unknown sandbox: {cfg['sandbox']}")
    for command in (["docker", "info"], ["docker", "image", "inspect", cfg["docker_image"]]):
        try:
            ok = subprocess.run(command, capture_output=True, timeout=60).returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            ok = False
        if not ok:
            raise SandboxError(
                f"Docker is not ready. Start Docker, then: docker pull {cfg['docker_image']}")


def run_tests(code, tests, imports, cfg):
    """Return (passed, error_type, message)."""
    if cfg["sandbox"] != "docker":
        check_sandbox(cfg)
    marker = secrets.token_hex(8)
    program = "\n".join([*imports, code, *tests, f"print('{marker}')"])
    name = f"agentwatch-{uuid.uuid4().hex[:12]}"
    if cfg["sandbox"] == "docker":
        command = ["docker", "run", "--rm", "-i", "--name", name, "--network", "none",
                   "--memory", "256m", "--cpus", "1", "--pids-limit", "64", "--read-only",
                   "--user", "65534:65534", cfg["docker_image"], "python", "-I", "-"]
    else:
        command = [sys.executable, "-I", "-"]
    with tempfile.TemporaryDirectory() as workdir:
        try:
            result = subprocess.run(command, input=program, capture_output=True, text=True,
                                    errors="replace", timeout=cfg["sandbox_timeout"], cwd=workdir)
        except subprocess.TimeoutExpired:
            if cfg["sandbox"] == "docker":
                subprocess.run(["docker", "kill", name], capture_output=True)
            return False, "Timeout", "code took too long"
    if result.returncode == 125 and cfg["sandbox"] == "docker":
        raise SandboxError(result.stderr[-300:])
    if result.returncode == 0 and marker in result.stdout:
        return True, None, ""
    lines = result.stderr.strip().splitlines()
    last = lines[-1] if lines else "exited before tests finished"
    error = last.split(":")[0].strip()
    return False, error if error.isidentifier() else "OtherError", last[:300]
