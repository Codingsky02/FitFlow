from pathlib import Path
import py_compile
import sys

ROOT = Path(__file__).resolve().parent

FILES_TO_COMPILE = [
    "ui/pages/ai_copilot_page.py",
    "backend/main.py",
    "backend/api/routes/ai.py",
]

CHECKS = []

def check(label, condition, detail=""):
    CHECKS.append((label, bool(condition), detail))

print("\n=== FitFlow AI Copilot Verification ===\n")

# 1. Compile check
compile_errors = []
for relative_path in FILES_TO_COMPILE:
    path = ROOT / relative_path
    if not path.is_file():
        compile_errors.append(f"Missing file: {relative_path}")
        continue
    try:
        py_compile.compile(str(path), doraise=True)
    except py_compile.PyCompileError as exc:
        compile_errors.append(f"{relative_path}: {exc.msg}")

check(
    "Python files compile",
    not compile_errors,
    "; ".join(compile_errors),
)

# 2. Static integration checks
def read(relative_path):
    path = ROOT / relative_path
    return path.read_text(encoding="utf-8") if path.is_file() else ""

ui = read("ui/pages/ai_copilot_page.py")
main = read("backend/main.py")
route = read("backend/api/routes/ai.py")
main_window = read("ui/main_window.py")

check(
    "AI route file exists",
    bool(route),
    "Expected backend/api/routes/ai.py",
)

check(
    "AI route registered in backend",
    "ai_router" in main and "include_router" in main and "routes.ai" in main,
    "Register ai_router in backend/main.py with prefix /api/v1.",
)

check(
    "AI endpoint path exists",
    'prefix="/ai"' in route and '"/copilot"' in route,
    'Expected router prefix "/ai" and POST path "/copilot".',
)

check(
    "AI page uses backend API",
    'self.api_client.post(' in ui and '"/ai/copilot"' in ui,
    'Expected API call to "/ai/copilot" in AIWorker.',
)

check(
    "AI page no longer imports local AI service",
    "from ai.copilot_service import ask_fitflow" not in ui,
    "Remove the direct ask_fitflow import from the desktop page.",
)

check(
    "AI page accepts API client",
    "def __init__(self, api_client):" in ui,
    "AICopilotPage constructor must accept api_client.",
)

check(
    "MainWindow passes API client",
    "AICopilotPage(self.api_client)" in main_window,
    "Expected MainWindow to construct AICopilotPage(self.api_client).",
)

# Report all checks; don't stop after a successful compile.
failed = 0
for label, passed, detail in CHECKS:
    print(f"[{'PASS' if passed else 'FAIL'}] {label}")
    if not passed:
        failed += 1
        if detail:
            print(f"       {detail}")

print("\n----------------------------------------")
if failed:
    print(f"RESULT: {failed} check(s) need attention.")
    sys.exit(1)

print(f"RESULT: All {len(CHECKS)} checks passed.")
print("These are compile/static checks; no database writes or Gemini calls were made.")
