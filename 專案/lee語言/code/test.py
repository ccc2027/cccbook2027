#!/usr/bin/env python3
"""執行 code/ 裡的全部範例，逐行比對註解裡寫的預期輸出。

本書固定使用 lee 2.4.0：
    cargo install lee@2.4.0 lee-check@2.4.0

用法（在 code/ 資料夾裡）：
    python3 test.py                      全部
    python3 test.py 03.2 09              只跑這幾篇或這幾章
    python3 test.py --projects ~/lee-projects   姊妹專案 leeos、leeda、leeai 等放在哪裡

規則：
    -- expect: 文字    執行後應該印出的一行；全部的行都要相同，順序也要相同
    -- error: 文字     這個檔案應該被拒絕，而且錯誤訊息裡有這段文字
    -- needs: 名稱     需要額外的工具或姊妹專案；沒有就列為「未測試」，不算通過
    -- ffi: 檔名       執行時一起載入的 C 檔
    -- checked-by: 檔名  輸出由這個 .sh 檔比對
    -- run-by: 檔名   不能直接執行，這裡只檢查型別，由這個 .sh 檔編譯後執行
    -- check-only: 原因  只檢查型別，沒有執行
有 main 的程式另外會編譯成執行檔，結果必須和虛擬機相同（--no-native 可以跳過）。
.sh 檔用 bash 執行，規則相同，只是註解記號換成 #。
任何一項失敗，結束代碼就是 1。
"""
import argparse, concurrent.futures as cf, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

VERSION = "2.4.0"                       # 本書使用的 lee 版本
PROJECTS = {                            # 姊妹專案與本書使用的提交
    "leeos": "1b5e66b", "leeda": "b4d2eb1", "leeai": "3221c42", "leemath": "aa7e55c",
    "leegui": "88d6d74"}
HERE = Path(__file__).resolve().parent


def tags(text, name):
    return re.findall(rf"^(?:--|#) {name}: ?(.*)$", text, re.M)


def call(args, env, timeout):
    r = subprocess.run([str(a) for a in args], cwd=HERE, env=env, text=True,
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, timeout=timeout)
    return r.returncode, r.stdout, r.stderr


def has(tool, env):
    if tool in PROJECTS:
        return (Path(env["LEE_PROJECTS"]) / tool / "src").is_dir()
    if tool == "lee-source":       # lee 自己的儲存庫
        return (Path(env["LEE_PROJECTS"]) / "lee" / "tests").is_dir()
    if tool == "riscv-newlib":     # 有些發行版的交叉編譯器不附 C 函式庫
        cc = env.get("LEE_TARGET_CC", "riscv64-unknown-elf-gcc")
        return shutil.which(cc, path=env["PATH"]) is not None and subprocess.run(
            [cc, "-E", "-xc", "-"], input="#include <stdlib.h>\n", text=True, env=env,
            capture_output=True).returncode == 0
    return shutil.which(tool, path=env["PATH"]) is not None


def differ(got, expect):
    if got == expect:
        return None
    return "輸出不同\n  預期：" + "\n        ".join(expect) + "\n  實際：" + "\n        ".join(got)


def test(path, env, timeout, native):
    """回傳 (結果, 說明)；結果是 ok、fail 或 skip。"""
    text = path.read_text(encoding="utf-8")
    needs = [t for n in tags(text, "needs") for t in n.split()]
    missing = [t for t in needs if not has(t, env)]
    if missing:
        return "skip", "缺少 " + "、".join(missing)
    libs = [str(Path(env["LEE_PROJECTS"]) / t / "src") for t in needs if t in PROJECTS]
    if libs and path.suffix == ".lee":
        env = {**env, "LEE_PATH": os.pathsep.join(libs)}
    expect, errors = tags(text, "expect"), tags(text, "error")

    if path.suffix == ".sh":
        code, out, err = call(["bash", path], env, timeout)
        if code:
            return "fail", f"結束代碼 {code}\n{out}{err}"
        # 有些訊息寫到 stderr，所以合在一起、依序找預期的每一行
        bad = differ(out.splitlines(), expect)
        if bad and err:
            r = subprocess.run(["bash", str(path)], cwd=HERE, env=env, text=True, timeout=timeout,
                               stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            bad = differ(r.stdout.splitlines(), expect)
        return ("fail", bad) if bad else ("ok", "")

    if errors:
        code, out, err = call(["lee", "check", path], env, timeout)
        if code != 1:
            return "fail", f"應該被拒絕（結束代碼 1），實際是 {code}\n{out}{err}"
        lost = [e for e in errors if e not in out + err]
        return ("fail", f"錯誤訊息裡沒有：{lost}\n{out}{err}") if lost else ("ok", "")

    if tags(text, "run-by"):
        code, out, err = call(["lee", "check", path], env, timeout)
        return ("fail", f"結束代碼 {code}\n{out}{err}") if code else ("ok", "只檢查型別，由腳本執行")

    if tags(text, "check-only"):
        code, out, err = call(["lee", "check", path], env, timeout)
        return ("fail", f"結束代碼 {code}\n{out}{err}") if code else ("ok", "只檢查型別")

    ffi = [x for f in tags(text, "ffi") for x in ("--ffi", path.parent / f)]
    code, out, err = call(["lee", "run", *ffi, path], env, timeout)
    if code:
        return "fail", f"結束代碼 {code}\n{out}{err}"
    if not tags(text, "checked-by"):
        bad = differ(out.splitlines(), expect)
        if bad:
            return "fail", bad

    if native and re.search(r"^def main\b", text, re.M):
        code, vm, err = call(["lee", "run", "--no-eval", *ffi, path], env, timeout)
        if code:
            return "fail", f"只執行 main 時，結束代碼 {code}\n{err}"
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "program"
            code, out, err = call(["lee", "build", *ffi, "-o", exe, path], env, timeout)
            if code:
                return "fail", f"編譯失敗\n{out}{err}"
            code, out, err = call([exe], env, timeout)
        if code or out != vm:
            return "fail", f"執行檔和虛擬機的結果不同（結束代碼 {code}）\n{out}{err}"
        return "ok", "含執行檔"
    return "ok", ""


def compare_articles(prefix):
    """文章裡的每段 Lee 程式，都要原封不動出現在同號資料夾的某個檔案裡。"""
    bad, total = [], 0
    for md in sorted(HERE.parent.glob("[0-9][0-9].[0-9]-*.md")):
        num = md.name[:4]
        if prefix and not any(num.startswith(x) for x in prefix):
            continue
        files = [p.read_text(encoding="utf-8") for p in sorted((HERE / num).glob("**/*.lee"))]
        for m in re.finditer(r"^```lee\n(.*?)^```$", md.read_text(encoding="utf-8"), re.M | re.S):
            block = m[1]
            if block.startswith(("-- 摘自", "-- 規劃中")):
                continue
            if block.startswith("-- 接續上例"):
                block = block.split("\n", 1)[1]
            total += 1
            if not any(block in f for f in files):
                bad.append(f"{md.name}：{block.splitlines()[0]} …")
    return total, bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prefix", nargs="*", help="只測試這幾篇，例如 03.2 或 09")
    ap.add_argument("--projects", default=os.environ.get("LEE_PROJECTS", "~/lee-projects"),
                    help="姊妹專案放在哪個資料夾（預設 ~/lee-projects）")
    ap.add_argument("--no-native", action="store_true", help="不編譯成執行檔")
    ap.add_argument("--jobs", type=int, default=min(6, os.cpu_count() or 1))
    ap.add_argument("--timeout", type=int, default=600, help="每一步的秒數上限")
    a = ap.parse_args()

    env = {**os.environ, "LEE_PROJECTS": str(Path(a.projects).expanduser().resolve())}
    if not shutil.which("lee"):
        sys.exit("找不到 lee。請執行 cargo install lee@2.4.0，並把 ~/.cargo/bin 放進 PATH。")
    native = not a.no_native and shutil.which("cc") is not None

    files = [p for p in sorted(HERE.glob("*/*")) if p.suffix in (".lee", ".sh")
             and (not a.prefix or any(p.parent.name.startswith(x) for x in a.prefix))]
    if not files:
        sys.exit("沒有符合的範例。")
    version = call(["lee", "version"], env, 60)[1].strip()
    print(version)
    if VERSION not in version.split():
        print(f"注意：本書使用 lee {VERSION}，其他版本的結果可能不同。")
    for name, commit in {"lee": "2e7b0d0", **PROJECTS}.items():
        d = Path(env["LEE_PROJECTS"]) / name
        if (d / ".git").exists():
            now = call(["git", "-C", d, "rev-parse", "--short=7", "HEAD"], env, 60)[1].strip()
            print(f"{name} {now}" + ("" if now == commit else f"（注意：本書使用 {commit}）"))
    if not native:
        print("不測試執行檔（沒有 C 編譯器，或指定了 --no-native）")

    def job(p):
        try:
            return test(p, env, a.timeout, native)
        except subprocess.TimeoutExpired:
            return "fail", f"超過 {a.timeout} 秒"

    count, exes, untested = {"ok": 0, "fail": 0, "skip": 0}, 0, []
    with cf.ThreadPoolExecutor(a.jobs) as pool:
        for p, (state, note) in zip(files, pool.map(job, files)):
            name = p.relative_to(HERE).as_posix()
            count[state] += 1
            exes += note == "含執行檔"
            if state == "skip":
                untested.append(f"  {name}（{note}）")
            mark = {"ok": "通過", "fail": "失敗", "skip": "未測試"}[state]
            print(f"{mark}  {name}" + (f"  {note}" if note else ""), flush=True)
    print(f"\n通過 {count['ok']}（其中 {exes} 個也測試了執行檔），失敗 {count['fail']}，未測試 {count['skip']}")
    for line in untested:
        print(line)
    total, bad = compare_articles(a.prefix)
    print(f"文章裡的程式 {total} 段，和檔案不同的 {len(bad)} 段")
    for line in bad:
        print(f"  {line}")
    sys.exit(1 if count["fail"] or bad else 0)


if __name__ == "__main__":
    main()
