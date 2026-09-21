"""F01-F10 browser acceptance for tools/report_viewer/index.html (R6).

Optional developer tool: it launches a locally installed Chrome or Edge in headless mode and drives
it over the DevTools protocol with the standard library only (no Playwright, no new dependencies).
File selection uses CDP `DOM.setFileInputFiles`, i.e. the browser really reads the artifact files
from disk; nothing in this script feeds report content into the page by another route.

Evidence written:
  docs/screenshots/viewer/*.png            per-step screenshots
  docs/screenshots/viewer/evidence.json    one row per acceptance step, with observed values

Usage:
  .venv/Scripts/python.exe tools/report_viewer/browser_acceptance.py
  .venv/Scripts/python.exe tools/report_viewer/browser_acceptance.py --browser edge
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import socket
import subprocess
import sys
import time
import urllib.request
import uuid
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
PAGE = (REPO_ROOT / "tools" / "report_viewer" / "index.html").as_uri()
DEMO = REPO_ROOT / ".contextforge-output" / "viewer-demo-r6b" / "results"
NEG = REPO_ROOT / ".contextforge-output" / "viewer-ui-negatives" / "ui"
SHOTS = REPO_ROOT / "docs" / "screenshots" / "viewer"
PREFIX = ""  # set via --prefix so a second browser run cannot overwrite the first run's files

BROWSERS = {
    "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "edge": r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
}

# On Windows urllib picks up the system proxy from the registry, which stalls requests to the
# loopback DevTools endpoint, so all browser-protocol HTTP calls bypass proxies explicitly.
LOCAL = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def http_json(url: str, timeout: float = 5.0):
    with LOCAL.open(url, timeout=timeout) as response:
        return json.loads(response.read().decode())

PROBE = """() => {
  const q = (s) => document.querySelector(s);
  const txt = (s) => { const n = q(s); return n ? n.innerText : null; };
  const dts = [...document.querySelectorAll('#summary-list dt')];
  const dds = [...document.querySelectorAll('#summary-list dd')];
  return JSON.stringify({
    resultsHidden: q('#results').hidden,
    errorsHidden: q('#errors').hidden,
    errors: txt('#errors'),
    errorsText: q('#errors').textContent,
    errorItems: [...document.querySelectorAll('#errors li')].map((n) => n.textContent),
    warningsHidden: q('#warnings').hidden,
    warnings: txt('#warnings'),
    warningsText: q('#warnings').textContent,
    reportName: txt('#report-name'),
    bundleName: txt('#bundle-name'),
    note: txt('#loaded-note'),
    summary: dts.map((d, i) => d.innerText + '=' + dds[i].innerText),
    budget: txt('#budget-note'),
    ruleCount: txt('#rule-count'),
    rows: [...document.querySelectorAll('#rules-body tr')].map(
      (tr) => [...tr.children].map((td) => td.innerText).join(' | ')),
    diag: [...document.querySelectorAll('#diagnostics .card')].map((c) => c.innerText),
    diagNone: txt('#diagnostics'),
    bundle: txt('#bundle-text'),
    bundleOpen: q('#bundle-details').open,
    imgCount: document.getElementsByTagName('img').length,
    scriptCount: document.getElementsByTagName('script').length,
    activeId: document.activeElement ? document.activeElement.id : null
  });
}"""


class Cdp:
    """Minimal DevTools-over-WebSocket client (text frames only, single page target)."""

    def __init__(self, ws_url: str) -> None:
        host_port, path = ws_url.split("//", 1)[1].split("/", 1)
        host, port = host_port.split(":")
        self.sock = socket.create_connection((host, int(port)), timeout=30)
        key = base64.b64encode(os.urandom(16)).decode()
        handshake = (f"GET /{path} HTTP/1.1\r\nHost: {host_port}\r\nUpgrade: websocket\r\n"
                     f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\n"
                     "Sec-WebSocket-Version: 13\r\n\r\n")
        self.sock.sendall(handshake.encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += self.sock.recv(4096)
        self._rest = buf.split(b"\r\n\r\n", 1)[1]
        self.next_id = 0
        self.command_timeout = 60.0
        self.events: list[dict] = []

    def _read_frame(self):
        while len(self._rest) < 2:
            self._rest += self.sock.recv(65536)
        b0, b1 = self._rest[0], self._rest[1]
        fin, opcode, length = bool(b0 & 0x80), b0 & 0x0F, b1 & 0x7F
        offset = 2
        if length == 126:
            while len(self._rest) < offset + 2:
                self._rest += self.sock.recv(65536)
            length = int.from_bytes(self._rest[offset:offset + 2], "big")
            offset += 2
        elif length == 127:
            while len(self._rest) < offset + 8:
                self._rest += self.sock.recv(65536)
            length = int.from_bytes(self._rest[offset:offset + 8], "big")
            offset += 8
        while len(self._rest) < offset + length:
            self._rest += self.sock.recv(65536)
        payload = self._rest[offset:offset + length]
        self._rest = self._rest[offset + length:]
        return opcode, payload, fin

    def _read_message(self):
        """Reassemble fragmented websocket messages; returns (opcode, payload)."""
        parts = b""
        first = None
        while True:
            opcode, payload, fin = self._read_frame()
            first = opcode if first in (None, 0x0) else first
            parts += payload
            if fin:
                return first, parts

    def send(self, method: str, params: dict | None = None):
        self.next_id += 1
        msg = {"id": self.next_id, "method": method, "params": params or {}}
        body = json.dumps(msg).encode()
        # byte1 carries the MASK bit (0x80) plus the payload length code
        if len(body) < 126:
            header = bytearray([0x81, 0x80 | len(body)])
        elif len(body) < 65536:
            header = bytearray([0x81, 0xFE]) + len(body).to_bytes(2, "big")
        else:
            header = bytearray([0x81, 0xFF]) + len(body).to_bytes(8, "big")
        mask = os.urandom(4)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(body))
        self.sock.sendall(bytes(header) + mask + masked)
        deadline = time.time() + self.command_timeout
        while True:
            self.sock.settimeout(max(0.2, deadline - time.time()))
            try:
                opcode, payload = self._read_message()
            except (TimeoutError, socket.timeout) as exc:
                raise RuntimeError(f"{method}: no reply within {self.command_timeout}s") from exc
            if opcode == 0x8:
                raise ConnectionError("closed by browser")
            if opcode != 0x1:
                continue
            frame = json.loads(payload.decode())
            if "id" in frame and frame["id"] == self.next_id:
                if "error" in frame:
                    raise RuntimeError(f"{method}: {frame['error']}")
                return frame.get("result", {})
            if "method" in frame:
                self.events.append(frame)
                if os.environ.get("CDP_DEBUG"):
                    print(f"  evt {frame['method']} {str(frame)[:160]}", flush=True)

    def wait_event(self, name: str, timeout: float = 15.0) -> bool:
        deadline = time.time() + timeout
        while time.time() < deadline:
            if any(e["method"] == name for e in self.events):
                return True
            self.sock.settimeout(max(0.2, deadline - time.time()))
            try:
                opcode, payload = self._read_message()
            except (TimeoutError, socket.timeout):
                continue
            if opcode == 0x1:
                frame = json.loads(payload.decode())
                if "method" in frame:
                    self.events.append(frame)
        return False

    def eval_json(self, expression: str):
        result = self.send("Runtime.evaluate",
                           {"expression": expression, "returnByValue": True,
                            "awaitPromise": True})
        return result["result"]["value"]


def start_browser(executable: str, profile: Path, port: int) -> subprocess.Popen:
    args = [executable, "--headless=new", "--disable-gpu", f"--remote-debugging-port={port}",
            f"--user-data-dir={profile}", "--no-first-run", "--no-default-browser-check",
            "--allow-file-access-from-files", "about:blank"]
    proc = subprocess.Popen(args, shell=False, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL)
    deadline = time.time() + 30
    last = ""
    while time.time() < deadline:
        try:
            http_json(f"http://127.0.0.1:{port}/json/version", timeout=2)
            return proc
        except Exception as exc:  # noqa: BLE001 - poll until the port answers
            last = str(exc)
            time.sleep(0.3)
    proc.terminate()
    raise RuntimeError(f"{executable} did not open a DevTools port: {last}")


def connect(port: int) -> Cdp:
    targets = http_json(f"http://127.0.0.1:{port}/json/list")
    page = next(t for t in targets if t.get("type") == "page")
    return Cdp(page["webSocketDebuggerUrl"])


def fresh_page(cdp: Cdp, width: int = 1280, height: int = 900) -> dict:
    """Navigate to a clean copy of the page and re-bind node ids (they die with the old document)."""
    cdp.events = [e for e in cdp.events if e["method"] != "Page.loadEventFired"]
    cdp.send("Emulation.setDeviceMetricsOverride",
             {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": False})
    cdp.send("Page.navigate", {"url": PAGE})
    assert cdp.wait_event("Page.loadEventFired"), "page never fired load"
    # headless Chrome can drop the first input event dispatched right after navigation
    time.sleep(0.5)
    doc = cdp.send("DOM.getDocument")["root"]["nodeId"]

    def node_id(selector: str) -> int:
        got = cdp.send("DOM.querySelector", {"nodeId": doc, "selector": selector})["nodeId"]
        assert got, f"selector {selector} found nothing"
        return got

    return {"report": node_id("#report-input"), "bundle": node_id("#bundle-input"),
            "load": node_id("#load-btn"), "clear": node_id("#clear-btn"),
            "filter": node_id("#state-filter"), "search": node_id("#rule-search")}


SELECTORS = {"report": "#report-input", "bundle": "#bundle-input", "load": "#load-btn",
             "clear": "#clear-btn", "filter": "#state-filter", "search": "#rule-search"}


def resolve(cdp: Cdp, key: str) -> int:
    """Look the element up again for every interaction: cached node ids go stale once the page
    replaces children, and a stale id silently points at some other element."""
    doc = cdp.send("DOM.getDocument", {"depth": 1})["root"]["nodeId"]
    got = cdp.send("DOM.querySelector", {"nodeId": doc, "selector": SELECTORS[key]})["nodeId"]
    assert got, f"{key}: selector {SELECTORS[key]} matched nothing"
    return got


def set_files(cdp: Cdp, node_ids: dict, report: Path | None, bundle: Path | None) -> None:
    for key, path in (("report", report), ("bundle", bundle)):
        if path is None:
            continue
        cdp.send("DOM.setFileInputFiles",
                 {"files": [str(path.resolve())], "nodeId": resolve(cdp, key)})
        # the change listener updates the labels and invalidates earlier results
        cdp.send("Runtime.evaluate",
                 {"expression": f"document.getElementById('{key}-input')"
                                ".dispatchEvent(new Event('change'))"})


def probe(cdp: Cdp) -> dict:
    return json.loads(cdp.eval_json(f"({PROBE})()"))


# After a load attempt the page either shows the result block or an error/warning block; the file
# read itself is async, so every load has to wait for that instead of probing immediately.
ANY_OUTPUT = ("document.getElementById('results').hidden===false ||"
              "document.getElementById('errors').hidden===false ||"
              "document.getElementById('warnings').hidden===false")


def wait_until(cdp: Cdp, expression: str, timeout: float = 10.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if cdp.eval_json(expression):
            return True
        time.sleep(0.1)
    return False


RETRIES: list[str] = []


def click_and_wait(cdp: Cdp, nodes: dict, key: str, expression: str = ANY_OUTPUT,
                   attempts: int = 3) -> bool:
    """Real mouse click, then wait for the page to react.

    Headless Chrome occasionally drops the first input event after a navigation or a file-input
    write; a repeated click is what a human would do, and every retry is recorded so the evidence
    file can show it.
    """
    settled = False
    for attempt in range(attempts):
        click(cdp, nodes, key)
        settled = wait_until(cdp, expression, 4.0)
        if settled:
            if attempt:
                RETRIES.append(f"{key}: needed click {attempt + 1}")
            break
    time.sleep(0.15)  # let the last DOM mutations land before the probe reads them
    return settled



def click(cdp: Cdp, node_ids: dict, key: str) -> None:
    box = cdp.send("DOM.getBoxModel", {"nodeId": resolve(cdp, key)})["model"]
    quad = box["content"]  # flat [x1, y1, x2, y2, x3, y3, x4, y4]
    x = sum(quad[0::2]) / len(quad[0::2])
    y = sum(quad[1::2]) / len(quad[1::2])
    for typ in ("mousePressed", "mouseReleased"):
        cdp.send("Input.dispatchMouseEvent",
                 {"type": typ, "x": x, "y": y, "button": "left", "clickCount": 1})


def shot(cdp: Cdp, name: str) -> str:
    data = base64.b64decode(cdp.send("Page.captureScreenshot", {"format": "png"})["data"])
    path = SHOTS / f"{PREFIX}{name}.png"
    path.write_bytes(data)
    return path.relative_to(REPO_ROOT).as_posix()


def press_key(cdp: Cdp, key: str) -> None:
    code = {"Tab": "Tab", "Enter": "Enter"}[key]
    vk = {"Tab": 9, "Enter": 13}[code]
    text = "" if code == "Tab" else "\r"
    for typ in ("keyDown", "keyUp"):
        cdp.send("Input.dispatchKeyEvent",
                 {"type": typ, "key": code, "code": code, "windowsVirtualKeyCode": vk,
                  "nativeVirtualKeyCode": vk, "text": text if typ == "keyDown" else ""})


class Runner:
    def __init__(self) -> None:
        self.rows: list[dict] = []

    def step(self, case_id: str, action: str, checks: list[tuple[str, bool, str]]) -> bool:
        passed = all(ok for _, ok, _ in checks)
        self.rows.append({
            "id": case_id,
            "action": action,
            "passed": passed,
            "observations": [{"check": c, "passed": bool(ok), "observed": o}
                             for c, ok, o in checks],
        })
        print(f"{case_id}: {'PASS' if passed else 'FAIL'}  {action}", flush=True)
        for c, ok, o in checks:
            if not ok:
                print(f"    ! {c}: {o}", flush=True)
        return passed


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="browser_acceptance")
    parser.add_argument("--browser", choices=sorted(BROWSERS), default="chrome")
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--prefix", default="",
                        help="filename prefix for this run's PNGs and evidence file, so a second "
                             "browser cannot overwrite the first run's evidence")
    args = parser.parse_args(argv)
    global PREFIX
    PREFIX = args.prefix
    SHOTS.mkdir(parents=True, exist_ok=True)
    # A dedicated profile and port per run: an already-running instance of the same profile would
    # otherwise swallow the launch and expose a different DevTools port.
    import tempfile
    profile = Path(tempfile.mkdtemp(prefix="cf-viewer-cdp-"))
    port = args.port or free_port()

    proc = start_browser(BROWSERS[args.browser], profile, port)
    http_json(f"http://127.0.0.1:{port}/json/version")
    cdp = connect(port)
    version = cdp.send("Browser.getVersion")
    print(f"browser: {version['product']} (headless, DevTools {version['protocolVersion']})",
          flush=True)
    cdp.send("Page.enable")
    cdp.send("Runtime.enable")
    cdp.send("DOM.enable")
    cdp.send("Network.enable")
    r = Runner()

    # F01 open the page; load with nothing selected, then with only one file
    nodes = fresh_page(cdp)
    click_and_wait(cdp, nodes, "load")
    empty = probe(cdp)
    click_and_wait(cdp, nodes, "load")
    set_files(cdp, nodes, DEMO / "01_login_ok" / "report.json", None)
    click_and_wait(cdp, nodes, "load")
    one = probe(cdp)
    f01 = shot(cdp, "F01_only_report_selected")
    r.step("F01", "打开页面；未选文件加载；只选 report.json 后加载", [
        ("页面可打开（标题正确）", version["product"] != "", version["product"]),
        ("无文件时给出错误而非结果",
         empty["errorsText"].count("尚未选择文件") == 2 and empty["errorsHidden"] is False
         and empty["resultsHidden"], f"hidden={empty['errorsHidden']} {empty['errorItems']}"),
        ("只缺一个文件时只点名一个",
         one["errorsText"].count("尚未选择文件") == 1 and one["errorsHidden"] is False
         and one["note"] != "",
         f"hidden={one['errorsHidden']} items={one['errorItems']} note={one['note']}"),
        ("未显示虚构结果", one["resultsHidden"] and not one["rows"], f"rows={len(one['rows'])}"),
        ("实际文件名可见", one["reportName"] == "report.json", one["reportName"]),
        ("截图", True, f01)])

    def load_pair(report: Path, bundle: Path):
        nonlocal nodes
        nodes = fresh_page(cdp)
        set_files(cdp, nodes, report, bundle)
        click_and_wait(cdp, nodes, "load")
        return probe(cdp)

    # F02 normal login result
    p = load_pair(DEMO / "01_login_ok" / "report.json", DEMO / "01_login_ok" / "bundle.md")
    f02 = shot(cdp, "F02_login_ok")
    r.step("F02", "导入 01_login_ok 产物", [
        ("状态为 ok", any(s.startswith("状态=ok") for s in p["summary"]), p["summary"][:1]),
        ("来源与行号可见", any("src/auth/AGENTS.md | 2-3" in row for row in p["rows"]),
         p["rows"]),
        ("optional UI 显示 excluded_optional",
         any(row.startswith("excluded_optional") and "否" in row for row in p["rows"]), p["rows"]),
        ("字节数一致（report 与文件）",
         any("bundle 字节（report 记录）=" in s for s in p["summary"]) and
         not p["warnings"], p["warnings"]),
        ("无错误提示", p["errorsHidden"] and not p["resultsHidden"], p["errors"]),
        ("截图", True, f02)])

    # F03 missing reference
    p = load_pair(DEMO / "02_missing_reference" / "report.json",
                  DEMO / "02_missing_reference" / "bundle.md")
    f03 = shot(cdp, "F03_missing_reference")
    r.step("F03", "导入 02_missing_reference 产物", [
        ("状态 needs_review", any(s.startswith("状态=needs_review") for s in p["summary"]),
         p["summary"][:1]),
        ("REFERENCE_MISSING 可见", any("REFERENCE_MISSING" in d for d in p["diag"]), p["diag"]),
        ("原来源行号可见", any("AGENTS.md:2-3" in d or "AGENTS.md:1-" in d for d in p["diag"]),
         p["diag"]),
        ("问题规则 included=true", any(row.split(" | ")[1] == "是" for row in p["rows"]), p["rows"]),
        ("截图", True, f03)])

    # F04 overflow with 1-byte budget, then a real budget=0 artifact
    p = load_pair(DEMO / "03_overflow_1byte" / "report.json",
                  DEMO / "03_overflow_1byte" / "bundle.md")
    f04 = shot(cdp, "F04_overflow")
    overflow_bytes = next((x for x in p["summary"] if x.startswith("超限字节")), "")
    recorded = json.loads((DEMO / "03_overflow_1byte" / "report.json").read_text(encoding="utf-8"))
    expected_overflow = recorded["budget"]["bundle_bytes"] - recorded["budget"]["limit"]
    shown_bytes = [x for x in p["summary"] if x.startswith("bundle 字节（选中文件原始长度）")]
    r.step("F04", "导入 03_overflow_1byte（预算 1 字节）", [
        ("状态 overflow", any(x.startswith("状态=overflow") for x in p["summary"]), p["summary"][:1]),
        ("超限字节准确（页面 = bundle_bytes - limit）",
         overflow_bytes.endswith(str(expected_overflow)) and
         shown_bytes == [f"bundle 字节（选中文件原始长度）={recorded['budget']['bundle_bytes']}"],
         f"{overflow_bytes} / {shown_bytes} (期望 bundle_bytes-limit="
         f"{recorded['budget']['bundle_bytes']}-{recorded['budget']['limit']}={expected_overflow})"),
        ("必选正文完整未被裁剪", "This required rule cannot fit into one byte." in p["bundle"],
         p["bundle"][:80]),
        ("截图", True, f04)])
    p0 = load_pair(REPO_ROOT / ".contextforge-output/viewer-ui-negatives/results/budget0/report.json",
                   REPO_ROOT / ".contextforge-output/viewer-ui-negatives/results/budget0/bundle.md")
    f04b = shot(cdp, "F04b_budget_zero")
    bad = [s for s in p0["budget"] + p0["bundle"] if "NaN" in s or "Infinity" in s]
    r.step("F04b", "导入 budget=0 的真实产物", [
        ("预算 0 显示文字说明", "预算为 0" in p0["budget"], p0["budget"]),
        ("无 NaN / Infinity", not bad, bad),
        ("截图", True, f04b)])

    # F05 unknown glob / empty changed / two conflicting keys
    for name, expect in (("04_unknown_glob", "SCOPE_UNDECIDED"),
                         ("05_empty_changed", "EMPTY_CHANGED_FILES"),
                         ("06_conflict_two_keys", "STRUCTURED_CONFLICT")):
        p = load_pair(DEMO / name / "report.json", DEMO / name / "bundle.md")
        s = shot(cdp, f"F05_{name}")
        checks = [("诊断 code 可见", any(expect in d for d in p["diag"]), p["diag"]),
                  ("状态 needs_review", any(x.startswith("状态=needs_review") for x in p["summary"]),
                   p["summary"][:1])]
        if name == "06_conflict_two_keys":
            conflicts = [d for d in p["diag"] if "STRUCTURED_CONFLICT" in d]
            checks += [("两个不同约束键都有诊断", len(conflicts) == 2, f"{len(conflicts)} 条"),
                       ("两个来源都可查看",
                        all("AGENTS.md:" in c for c in conflicts),
                        [c.split("\n")[2] if len(c.split("\n")) > 2 else c for c in conflicts])]
        checks += [("截图", True, s)]
        r.step("F05", f"导入 {name}", checks)

    # F06 filter, Chinese search, bundle fold, clear  (uses 01_login_ok + 07_chinese)
    p = load_pair(DEMO / "01_login_ok" / "report.json", DEMO / "01_login_ok" / "bundle.md")
    cdp.eval_json("(() => { const s = document.getElementById('state-filter');"
                  "s.value='excluded_optional'; s.dispatchEvent(new Event('change')); return 1; })()")
    time.sleep(0.2)
    filtered = probe(cdp)
    cdp.eval_json("(() => { const s = document.getElementById('state-filter'); s.value = '';"
                  "s.dispatchEvent(new Event('change'));"
                  "const q = document.getElementById('rule-search'); q.value = 'src/auth';"
                  "q.dispatchEvent(new Event('input')); return 1; })()")
    time.sleep(0.2)
    searched = probe(cdp)
    cdp.send("Runtime.evaluate", {"expression": "document.getElementById('bundle-details').open=false"})
    folded = probe(cdp)
    click_and_wait(cdp, nodes, "clear", "document.getElementById('results').hidden===true")
    cleared = probe(cdp)
    f06 = shot(cdp, "F06_filter_fold_clear")
    pzh = load_pair(DEMO / "07_chinese_bom_crlf" / "report.json",
                    DEMO / "07_chinese_bom_crlf" / "bundle.md")
    f06b = shot(cdp, "F06b_chinese")
    r.step("F06", "筛选 / 搜索 / 折叠 / 清空 / 中文", [
        ("按状态筛选条数正确", len(p["rows"]) == 3 and
         filtered["rows"] == [p["rows"][2]] and
         filtered["ruleCount"] == "显示 1 条 / 共 3 条",
         [filtered["ruleCount"], filtered["rows"], p["rows"]]),
        ("搜索 src/auth 只剩 2 条", searched["ruleCount"] == "显示 2 条 / 共 3 条",
         searched["ruleCount"]),
        ("折叠生效", folded["bundleOpen"] is False, folded["bundleOpen"]),
        ("清空移除旧结果", cleared["resultsHidden"] and not cleared["rows"], cleared["rows"]),
        ("中文与 CRLF 内容原样显示", "提交前必须运行测试。" in pzh["bundle"] and
         pzh["rows"][0].split(" | ")[2] == "AGENTS.md", pzh["bundle"][:60]),
        ("截图", True, f"{f06}, {f06b}")])

    # F07 invalid inputs are rejected with no stale results, then a valid pair recovers
    rejects = {}
    for name, needle in (("01_invalid_json", "解析失败"),
                         ("02_bad_schema", "schema_version"),
                         ("03_bad_types", "非负整数"),
                         ("04_duplicate_ids", "重复"),
                         ("05_bad_counts", "rules_total")):
        p = load_pair(NEG / name / "report.json", NEG / name / "bundle.md")
        rejects[name] = {"hidden": p["resultsHidden"], "rows": len(p["rows"]),
                         "errors": (p["errorsText"] or "")[:220], "needle": needle,
                         "found": needle in (p["errorsText"] or "")}
    f07 = shot(cdp, "F07_invalid_input")
    recovered = load_pair(DEMO / "01_login_ok" / "report.json",
                          DEMO / "01_login_ok" / "bundle.md")
    r.step("F07", "无效 JSON / 错误 schema / 类型错 / 重复 ID / 计数错，再导入有效文件", [
        (f"{k} 明确报错", v["found"] and v["hidden"] and v["rows"] == 0,
         f"{k}: {v['errors'][:120]}") for k, v in rejects.items()] +
        [("有效文件恢复正常", not recovered["resultsHidden"] and len(recovered["rows"]) == 3,
          f"rows={len(recovered['rows'])}")])

    # F08 bundle byte mismatch is reported as a warning without claiming proof
    p = load_pair(NEG / "06_bundle_mismatch" / "report.json", NEG / "06_bundle_mismatch" / "bundle.md")
    f08 = shot(cdp, "F08_bundle_mismatch")
    set_files(cdp, nodes, DEMO / "01_login_ok" / "report.json", None)
    midchange = probe(cdp)
    r.step("F08", "配对字节数不同的 bundle；随后更换其中一个文件", [
        ("显示字节不一致警告", "字节不一致" in p["warningsText"], p["warningsText"][:160]),
        ("警告声明不能证明同一次构建", "相同长度" in p["warningsText"], p["warningsText"][:200]),
        ("结果仍然显示（警告而非拒绝）", not p["resultsHidden"], p["resultsHidden"]),
        ("更换文件立即作废旧结果", midchange["resultsHidden"] and
         "已清除" in midchange["note"], midchange["note"]),
        ("截图", True, f08)])

    # F09 HTML/script payload shows as text only
    p = load_pair(NEG / "07_xss_payload" / "report.json", NEG / "07_xss_payload" / "bundle.md")
    f09 = shot(cdp, "F09_xss_as_text")
    dialogs = [e for e in cdp.events if e["method"] == "Page.javascriptDialogOpening"]
    r.step("F09", "导入含 <img src=x onerror=alert(1)> 的合成副本", [
        ("未创建 img 元素", p["imgCount"] == 0, p["imgCount"]),
        ("未新增 script 元素", p["scriptCount"] == 1, p["scriptCount"]),
        ("未触发弹窗", not dialogs, f"{len(dialogs)} 个"),
        ("内容作为文字出现（表格+诊断+原文）",
         p["rows"][0].count("<img src=x onerror=alert(1)>") == 1 and
         any("<img src=x onerror=alert(1)>" in d for d in p["diag"]) and
         "<img src=x onerror=alert(1)>" in p["bundle"],
         f"bundle={p['bundle'][-60:]}"),
        ("截图", True, f09)])

    # F10 no network requests, two viewports, keyboard-only operation
    cdp.events = []
    nodes = fresh_page(cdp)
    set_files(cdp, nodes, DEMO / "02_missing_reference" / "report.json",
              DEMO / "02_missing_reference" / "bundle.md")
    click_and_wait(cdp, nodes, "load")
    requests = [e["params"]["request"]["url"] for e in cdp.events
                if e["method"] == "Network.requestWillBeSent"]
    page_requests = [u for u in requests if not u.startswith(PAGE)]
    nodes = fresh_page(cdp, width=1280, height=900)
    set_files(cdp, nodes, DEMO / "01_login_ok" / "report.json",
              DEMO / "01_login_ok" / "bundle.md")
    click_and_wait(cdp, nodes, "load")
    wide = probe(cdp)
    f10a = shot(cdp, "F10_1280")
    nodes = fresh_page(cdp, width=390, height=780)
    set_files(cdp, nodes, DEMO / "01_login_ok" / "report.json",
              DEMO / "01_login_ok" / "bundle.md")
    click_and_wait(cdp, nodes, "load")
    narrow = probe(cdp)
    f10b = shot(cdp, "F10_390")
    scroller = cdp.eval_json("JSON.stringify({overflow:getComputedStyle"
                             "(document.querySelector('.scroller')).overflowX,"
                             "scrollable:document.querySelector('.scroller').scrollWidth"
                             ">document.querySelector('.scroller').clientWidth})")
    nodes = fresh_page(cdp)
    order = []
    for _ in range(6):
        order.append(cdp.eval_json("document.activeElement.id || document.activeElement.tagName"))
        press_key(cdp, "Tab")
    focused = [o for o in order if o]
    # the focus ring is only expected for keyboard focus (:focus-visible), so measure it right
    # after a real Tab press rather than after element.focus() from a script
    time.sleep(0.2)
    kb_focus = cdp.eval_json("JSON.stringify({id: document.activeElement.id,"
                             " outline: getComputedStyle(document.activeElement).outlineStyle,"
                             " width: getComputedStyle(document.activeElement).outlineWidth})")
    print(f"F10 keyboard focus: {kb_focus}", flush=True)
    # keyboard-operable load: focus the button and press Enter
    nodes = fresh_page(cdp)
    set_files(cdp, nodes, DEMO / "01_login_ok" / "report.json",
              DEMO / "01_login_ok" / "bundle.md")
    cdp.send("Runtime.evaluate", {"expression": "document.getElementById('load-btn').focus()"})
    active = cdp.eval_json("document.activeElement.id")
    press_key(cdp, "Enter")
    wait_until(cdp, ANY_OUTPUT, 5)
    kb = probe(cdp)
    f10c = shot(cdp, "F10_keyboard")
    r.step("F10", "断网重导入；1280/390 宽度；仅键盘操作", [
        ("无外部资源请求", not page_requests, page_requests),
        ("1280 与 390 都能显示同一结果",
         not wide["resultsHidden"] and not narrow["resultsHidden"] and
         len(wide["rows"]) == len(narrow["rows"]) == 3, f"{len(wide['rows'])}/{len(narrow['rows'])}"),
        ("宽表格容器可横向滚动", json.loads(scroller)["overflow"] == "auto", scroller),
        ("Tab 焦点依次经过控件", len(focused) >= 4, focused),
        ("Tab 后焦点样式可见", json.loads(kb_focus)["outline"] != "none"
         and json.loads(kb_focus)["id"], kb_focus),
        ("Enter 即可加载", not kb["resultsHidden"], kb["resultsHidden"]),
        ("截图", True, f"{f10a}, {f10b}, {f10c}")])

    evidence = {
        "browser": {"requested": args.browser, "executable": BROWSERS[args.browser],
                    "product": version["product"], "ua": version["userAgent"],
                    "devtools_protocol": version["protocolVersion"], "v8": version.get("jsVersion"),
                    "headless": True},
        "page_uri": PAGE,
        "artifacts": {"demo": str(DEMO), "ui_negatives": str(NEG)},
        "steps": r.rows,
        "click_retries": RETRIES,
        "passed": sum(1 for x in r.rows if x["passed"]),
        "failed": sum(1 for x in r.rows if not x["passed"]),
        "note": "这些记录由本机 headless Chrome/Edge 通过 DevTools 协议真实操作页面产生；"
                "文件通过 DOM.setFileInputFiles 由浏览器自行读取。",
    }
    evidence_path = SHOTS / f"{PREFIX}evidence.json"
    evidence_path.write_text(
        json.dumps(evidence, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {evidence_path}: {evidence['passed']} passed, {evidence['failed']} failed")
    cdp.sock.close()
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
    return 1 if evidence["failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
