"""runtime@1 — one isolated virtual environment per provider, started as a separate process.

Isolation is what keeps providers independent: each has its own dependencies (no shared
dependency tree), its own process (a crash affects nobody else), and no network when its
manifest says `network: none` (enforced with macOS sandbox-exec when available).
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

NO_NETWORK = "(version 1)(allow default)(deny network*)"


class VenvRuntime:
    def __init__(self, state_dir):
        self.envs = os.path.join(state_dir, "envs")
        self.logs = os.path.join(state_dir, "logs")
        os.makedirs(self.envs, exist_ok=True)
        os.makedirs(self.logs, exist_ok=True)

    def ensure(self, provider):
        manifest, folder = provider["manifest"], provider["dir"]
        runtime = manifest.get("runtime", {})
        requirements = os.path.join(folder, runtime.get("requirements", "requirements.txt"))
        python = str(runtime.get("python", "3.12"))
        env = os.path.join(self.envs, manifest["machine"])
        with open(requirements, "rb") as f:
            stamp = hashlib.sha256(f.read() + python.encode()).hexdigest()
        stamp_file = os.path.join(env, ".cw-stamp")
        if os.path.exists(stamp_file) and open(stamp_file).read() == stamp:
            return env
        uv = shutil.which("uv")
        if uv:
            _run([uv, "venv", "--quiet", "--clear", "--python", python, env])
            _run([uv, "pip", "install", "--quiet", "--python", _python(env), "-r", requirements])
        else:
            _run([sys.executable, "-m", "venv", "--clear", env])
            _run([_python(env), "-m", "pip", "install", "--quiet", "-r", requirements])
        with open(stamp_file, "w") as f:
            f.write(stamp)
        return env

    def session(self, provider):
        env = self.ensure(provider)
        manifest = provider["manifest"]
        command = [_python(env), "-I", os.path.join(provider["dir"], manifest["entry"])]
        sandboxed = manifest.get("runtime", {}).get("network", "none") == "none" and shutil.which("sandbox-exec")
        if sandboxed:
            command = ["sandbox-exec", "-p", NO_NETWORK] + command
        log = open(os.path.join(self.logs, f"{manifest['machine']}.log"), "a")
        process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log,
                                   text=True, cwd=provider["dir"], env={"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"})
        return Session(manifest["machine"], process, log, bool(sandboxed))


class Session:
    def __init__(self, name, process, log, sandboxed):
        self.name, self.process, self.log, self.sandboxed = name, process, log, sandboxed
        self.next_id = 0

    def call(self, method, params=None):
        self.next_id += 1
        try:
            self.process.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.next_id,
                                                 "method": method, "params": params or {}}) + "\n")
            self.process.stdin.flush()
            line = self.process.stdout.readline()
        except BrokenPipeError:
            line = ""
        if not line:
            raise _error("runtime.crashed", f"provider {self.name} stopped unexpectedly",
                         f"see .cw/logs/{self.name}.log")
        response = json.loads(line)
        if "error" in response:
            data = response["error"].get("data") or {}
            raise _error(data.get("code", "provider.failed"), data.get("message", response["error"]["message"]),
                         data.get("fix", ""))
        return response["result"]

    def close(self):
        if self.process.poll() is None:
            self.process.stdin.close()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
        self.log.close()


def _python(env):
    return os.path.join(env, "bin", "python")


def _run(command):
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        raise _error("runtime.install-failed", f"could not prepare environment: {' '.join(command[:3])}",
                     result.stderr.strip()[-500:] or "check your network connection and try again")


def _error(code, message, fix):
    exc = RuntimeError(message)
    exc.error = {"code": code, "message": message, "fix": fix}
    return exc


def create(config, deps):
    return VenvRuntime(config["state_dir"])
