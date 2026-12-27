import json, os, re, subprocess, sys, time
VERSIONS = {"old": "10.2.0.post0.dev20261226123929", "new": "10.2.0.post0.dev20261226225452"}
RUNNER = os.environ["RUNNER_VERSION"]
work = os.environ["RUNNER_TEMP"]
print(subprocess.run("nproc; lscpu | grep -E 'Model name|MHz|L3'; free -g | head -2", shell=True, capture_output=True, text=True).stdout, flush=True)
subprocess.run(["npm", "install", "--silent", "--prefix", f"{work}/runner", f"mega-linter-runner@{RUNNER}"], check=True)
sources = f"{work}/superset"
subprocess.run(["git", "clone", "-q", "--depth", "1", "--branch", "6.1.0", "https://github.com/apache/superset.git", sources], check=True)
with open(f"{sources}/.mega-linter.yml", "w") as f:
    f.write("---\nENABLE_LINTERS: &l\n  - BASH_SHELLCHECK\n  - MARKDOWN_MARKDOWNLINT\n  - PYTHON_BLACK\n  - PYTHON_RUFF\n  - YAML_YAMLLINT\nNATIVE_LINTERS: *l\nSHOW_ELAPSED_TIME: true\nJSON_REPORTER: true\nFLAVOR_SUGGESTIONS: false\n")
def run(name, version, *args):
    started = time.time()
    r = subprocess.run(["node", f"{work}/runner/node_modules/mega-linter-runner/lib/index.js", *args, "--release", VERSIONS[version]], cwd=sources, capture_output=True, text=True, env={**os.environ, "MEGALINTER_HOME": f"{work}/home-{version}"})
    seconds = time.time() - started
    log = r.stdout + r.stderr
    times = dict(re.findall(r"\|\s+(\w+)\s+\|\s+list_of_files.*\|\s+([\d.]+)s\s+\|", log))
    found = re.findall(r"dev\d{14}", log)
    print(f"{name:10} {version} {seconds:6.1f} s code {r.returncode} {times} {set(found)}", flush=True)
    if not times and args[0] == "--native": print(log[-3000:], flush=True)
order = ["old", "new"] if os.environ["ORDER"] == "old" else ["new", "old"]
for v in order: run("install", v, "--install-linters")
for v in order: run("first", v, "--native")
for i in range(3):
    for v in order: run(f"again-{i}", v, "--native")
for v in order:
    print(v, subprocess.run(f"find {work}/home-{v} -name 'pyvenv.cfg' | head -3 | xargs cat; find {work}/home-{v}/linters -maxdepth 2 | sort | tail -12", shell=True, capture_output=True, text=True).stdout, flush=True)
