import ast
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from typing import Any, Dict, List, Optional, Tuple

BLOCKED_PYTHON_MODULES = {
    "socket",
    "http",
    "urllib",
    "requests",
    "httpx",
    "ftplib",
    "smtplib",
    "ssl",
    "ctypes",
    "subprocess",
    "multiprocessing",
    "shutil",
    "importlib",
    "pty",
    "webbrowser",
    "pathlib",
    "glob",
    "tempfile",
    "signal",
}

BLOCKED_PYTHON_CALLS = {"eval", "exec", "compile", "__import__", "open", "breakpoint"}
BLOCKED_OS_ATTRS = {"system", "popen", "fork", "kill", "remove", "unlink", "rmdir", "mkdir", "makedirs", "chmod", "chown"}
BLOCKED_C_PATTERNS = [
    r"\bsystem\s*\(",
    r"\bpopen\s*\(",
    r"\bfork\s*\(",
    r"\bexec[lv][pe]?\s*\(",
    r"\bsocket\s*\(",
    r"#\s*include\s*<\s*sys/socket\.h\s*>",
    r"#\s*include\s*<\s*netdb\.h\s*>",
    r"#\s*include\s*<\s*arpa/inet\.h\s*>",
    r"#\s*include\s*<\s*winsock",
]

MAX_CODE_BYTES = 50_000
MAX_OUTPUT_BYTES = 32_768
EXEC_TIMEOUT_SEC = 3.0
COMPILE_TIMEOUT_SEC = 8.0


def validate_code_safety(language: str, source_code: str) -> Optional[str]:
    """Static pre-execution security guardrail before launching the isolated sandbox."""
    if language not in ("python", "c"):
        return f"Unsupported language '{language}'. Allowed languages: python, c."
    if len(source_code.encode("utf-8")) > MAX_CODE_BYTES:
        return f"Source code exceeds {MAX_CODE_BYTES} bytes limit."

    if language == "python":
        try:
            tree = ast.parse(source_code)
        except SyntaxError as exc:
            return None  # Let the interpreter report syntax error cleanly as runtime/compile error

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    if root in BLOCKED_PYTHON_MODULES:
                        return f"Sandbox policy blocked restricted module import: '{root}'."
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    root = node.module.split(".")[0]
                    if root in BLOCKED_PYTHON_MODULES:
                        return f"Sandbox policy blocked restricted module import: '{root}'."
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name) and node.func.id in BLOCKED_PYTHON_CALLS:
                    return f"Sandbox policy blocked restricted built-in call: '{node.func.id}()'."
                if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name):
                    if node.func.value.id == "os" and node.func.attr in BLOCKED_OS_ATTRS:
                        return f"Sandbox policy blocked restricted OS operation: 'os.{node.func.attr}()'."
    else:
        for pat in BLOCKED_C_PATTERNS:
            if re.search(pat, source_code):
                return f"Sandbox policy blocked restricted C API pattern matching '{pat}'."

    return None


def _minimal_env(workdir: str) -> Dict[str, str]:
    """Constructs a stripped environment so no API keys, DB URLs, or secrets are visible to sandboxed code."""
    safe_env: Dict[str, str] = {
        "TMP": workdir,
        "TEMP": workdir,
        "TMPDIR": workdir,
        "HOME": workdir,
        "PYTHONNOUSERSITE": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONIOENCODING": "utf-8",
    }
    if os.name == "nt":
        # Preserve only SystemRoot and compiler bin dir if needed
        sys_root = os.environ.get("SystemRoot", r"C:\Windows")
        gcc_path = shutil.which("gcc")
        path_parts = [os.path.join(sys_root, "System32")]
        if gcc_path:
            path_parts.insert(0, os.path.dirname(gcc_path))
        safe_env["SystemRoot"] = sys_root
        safe_env["PATH"] = os.pathsep.join(path_parts)
    else:
        safe_env["PATH"] = "/usr/local/bin:/usr/bin:/bin"
    return safe_env


def _apply_posix_limits():
    """Applies CPU, memory, file size, and process limits in POSIX child processes."""
    if os.name != "posix":
        return
    try:
        import resource

        resource.setrlimit(resource.RLIMIT_CPU, (3, 3))
        resource.setrlimit(resource.RLIMIT_AS, (256 * 1024 * 1024, 256 * 1024 * 1024))
        resource.setrlimit(resource.RLIMIT_FSIZE, (1024 * 1024, 1024 * 1024))
        resource.setrlimit(resource.RLIMIT_NPROC, (16, 16))
    except Exception:
        pass


def _run_subprocess_isolated(
    cmd: List[str],
    workdir: str,
    stdin_data: str,
    timeout_sec: float,
) -> Tuple[int, str, str, int, bool]:
    """Runs a command in an isolated subprocess with stripped env, cwd=workdir, and strict timeout."""
    env = _minimal_env(workdir)
    kwargs: Dict[str, Any] = {
        "cwd": workdir,
        "env": env,
        "input": stdin_data,
        "text": True,
        "capture_output": True,
        "timeout": timeout_sec,
    }
    if os.name == "posix":
        kwargs["preexec_fn"] = _apply_posix_limits
    elif os.name == "nt":
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)

    start = time.perf_counter()
    try:
        proc = subprocess.run(cmd, **kwargs)
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        out = (proc.stdout or "")[:MAX_OUTPUT_BYTES]
        err = (proc.stderr or "")[:MAX_OUTPUT_BYTES]
        return proc.returncode, out, err, elapsed_ms, False
    except subprocess.TimeoutExpired as exc:
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        out = (exc.stdout or "") if isinstance(exc.stdout, str) else ""
        err = (exc.stderr or "") if isinstance(exc.stderr, str) else ""
        return -1, out[:MAX_OUTPUT_BYTES], (err + "\nExecution timed out (CPU/Wall limit exceeded).").strip(), elapsed_ms, True


def _normalize_output(text: str) -> str:
    return "\n".join(line.rstrip() for line in text.strip().splitlines())


def execute_in_sandbox(
    language: str,
    source_code: str,
    test_cases: List[Dict[str, str]],
) -> Dict[str, Any]:
    """
    Executes Python or C code against predefined test cases inside an isolated sandbox.
    Never uses eval/exec inside the FastAPI process.
    """
    violation = validate_code_safety(language, source_code)
    if violation:
        case_results = [
            {
                "case_index": idx,
                "case_name": tc.get("name", f"Case {idx + 1}"),
                "input_data": tc.get("input_data", ""),
                "expected_output": tc.get("expected_output", ""),
                "actual_output": "",
                "passed": False,
                "execution_time_ms": 0,
                "error_message": violation,
            }
            for idx, tc in enumerate(test_cases)
        ]
        return {
            "status": "blocked",
            "passed_cases": 0,
            "total_cases": len(test_cases),
            "execution_time_ms": 0,
            "stdout": "",
            "stderr": violation,
            "sandbox_mode": "isolated_subprocess_guarded",
            "test_results": case_results,
        }

    cases = test_cases or [{"name": "Smoke Run", "input_data": "", "expected_output": ""}]
    with tempfile.TemporaryDirectory(prefix="preppilot_sbx_") as tmpdir:
        run_cmd: List[str] = []
        if language == "python":
            src_path = os.path.join(tmpdir, "solution.py")
            with open(src_path, "w", encoding="utf-8") as f:
                f.write(source_code)
            run_cmd = [sys.executable, "-I", "-B", src_path]
        else:
            gcc_bin = shutil.which("gcc")
            if not gcc_bin:
                return {
                    "status": "compile_error",
                    "passed_cases": 0,
                    "total_cases": len(cases),
                    "execution_time_ms": 0,
                    "stdout": "",
                    "stderr": "C compiler (gcc) is not available in sandbox environment.",
                    "sandbox_mode": "isolated_subprocess_guarded",
                    "test_results": [],
                }
            src_path = os.path.join(tmpdir, "solution.c")
            exe_name = "solution.exe" if os.name == "nt" else "solution"
            exe_path = os.path.join(tmpdir, exe_name)
            with open(src_path, "w", encoding="utf-8") as f:
                f.write(source_code)
            rc, c_out, c_err, c_ms, c_to = _run_subprocess_isolated(
                [gcc_bin, "-std=c11", "-O2", "-Wall", "-Wextra", src_path, "-o", exe_path, "-lm"],
                workdir=tmpdir,
                stdin_data="",
                timeout_sec=COMPILE_TIMEOUT_SEC,
            )
            if rc != 0 or c_to or not os.path.exists(exe_path):
                err_msg = c_err or c_out or "C compilation failed."
                case_results = [
                    {
                        "case_index": idx,
                        "case_name": tc.get("name", f"Case {idx + 1}"),
                        "input_data": tc.get("input_data", ""),
                        "expected_output": tc.get("expected_output", ""),
                        "actual_output": "",
                        "passed": False,
                        "execution_time_ms": c_ms if idx == 0 else 0,
                        "error_message": err_msg,
                    }
                    for idx, tc in enumerate(cases)
                ]
                return {
                    "status": "compile_error",
                    "passed_cases": 0,
                    "total_cases": len(cases),
                    "execution_time_ms": c_ms,
                    "stdout": c_out,
                    "stderr": err_msg,
                    "sandbox_mode": "isolated_subprocess_guarded",
                    "test_results": case_results,
                }
            run_cmd = [exe_path]

        results: List[Dict[str, Any]] = []
        passed_count = 0
        total_ms = 0
        combined_stdout: List[str] = []
        combined_stderr: List[str] = []
        saw_timeout = False
        saw_runtime_err = False

        for idx, tc in enumerate(cases):
            inp = tc.get("input_data", "")
            expected = tc.get("expected_output", "")
            rc, out, err, ms, timed_out = _run_subprocess_isolated(
                run_cmd,
                workdir=tmpdir,
                stdin_data=inp,
                timeout_sec=EXEC_TIMEOUT_SEC,
            )
            total_ms += ms
            if out:
                combined_stdout.append(out.strip())
            if err:
                combined_stderr.append(err.strip())

            if timed_out:
                saw_timeout = True
                passed = False
                err_msg = err or "Timed out"
            elif rc != 0:
                saw_runtime_err = True
                passed = False
                err_msg = err or f"Process exited with code {rc}"
            else:
                if test_cases:
                    passed = _normalize_output(out) == _normalize_output(expected)
                    err_msg = "" if passed else f"Expected '{_normalize_output(expected)}', got '{_normalize_output(out)}'"
                else:
                    passed = True
                    err_msg = ""

            if passed:
                passed_count += 1

            results.append(
                {
                    "case_index": idx,
                    "case_name": tc.get("name", f"Case {idx + 1}"),
                    "input_data": inp,
                    "expected_output": expected,
                    "actual_output": out.strip(),
                    "passed": passed,
                    "execution_time_ms": ms,
                    "error_message": err_msg,
                }
            )

        if saw_timeout:
            status = "timeout"
        elif saw_runtime_err and passed_count == 0:
            status = "runtime_error"
        elif passed_count == len(cases):
            status = "passed"
        else:
            status = "failed"

        return {
            "status": status,
            "passed_cases": passed_count,
            "total_cases": len(cases),
            "execution_time_ms": total_ms,
            "stdout": "\n---\n".join(combined_stdout)[:MAX_OUTPUT_BYTES],
            "stderr": "\n---\n".join(combined_stderr)[:MAX_OUTPUT_BYTES],
            "sandbox_mode": "isolated_subprocess_guarded",
            "test_results": results,
        }
