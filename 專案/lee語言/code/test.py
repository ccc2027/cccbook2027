#!/usr/bin/env python3
"""執行 code/ 裡的全部範例，逐行比對註解裡寫的預期輸出。

本書固定使用 lee v0.126（提交 c306a2e）。在 lee 專案裡切換並建置：
    git checkout c306a2e && cargo build --release

用法（在 code/ 資料夾裡）：
    python3 test.py                      全部
    python3 test.py 03.1 09              只跑這幾篇或這幾章
    python3 test.py --lee ~/lee          指定 lee 專案的位置

規則：
    -- expect: 文字    執行後應該印出的一行；全部的行都要相同，順序也要相同
    -- error: 文字     這個檔案應該被拒絕，而且錯誤訊息裡有這段文字
    -- needs: 工具     需要額外的工具；沒有安裝就列為「未測試」，不算通過
    -- ffi: 檔名       執行時一起載入的 C 檔
    -- checked-by: 檔名  輸出由這個 .sh 檔比對
    -- run-by: 檔名   不能直接執行，這裡只檢查型別，由這個 .sh 檔編譯後執行
有 main 的程式另外會編譯成執行檔，結果必須和虛擬機相同（--no-native 可以跳過）。
.sh 檔用 bash 執行，規則相同，只是註解記號換成 #。
任何一項失敗，結束代碼就是 1。
"""
import argparse, concurrent.futures as cf, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

VERSION, COMMIT = "0.126.0", "c306a2e"      # 本書使用的 lee 版本
HERE = Path(__file__).resolve().parent


def tags(text, name):
    return re.findall(rf"^(?:--|#) {name}: ?(.*)$", text, re.M)


def call(args, env, timeout):
    r = subprocess.run([str(a) for a in args], cwd=HERE, env=env, text=True,
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, timeout=timeout)
    return r.returncode, r.stdout, r.stderr


def has(tool, env):
    if tool == "lee-source":
        return (Path(env["LEE_PATH"]) / "../tests/run").is_dir()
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
    missing = [t for n in tags(text, "needs") for t in n.split() if not has(t, env)]
    if missing:
        return "skip", "缺少 " + "、".join(missing)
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
        code, out, err = call(["leec", "check", path], env, timeout)
        if code != 1:
            return "fail", f"應該被拒絕（結束代碼 1），實際是 {code}\n{out}{err}"
        lost = [e for e in errors if e not in out + err]
        return ("fail", f"錯誤訊息裡沒有：{lost}\n{out}{err}") if lost else ("ok", "")

    if tags(text, "run-by"):
        code, out, err = call(["leec", "check", path], env, timeout)
        return ("fail", f"結束代碼 {code}\n{out}{err}") if code else ("ok", "只檢查型別，由腳本執行")

    ffi = [x for f in tags(text, "ffi") for x in ("--ffi", path.parent / f)]
    code, out, err = call(["leec", "run", *ffi, path], env, timeout)
    if code:
        return "fail", f"結束代碼 {code}\n{out}{err}"
    if not tags(text, "checked-by"):
        bad = differ(out.splitlines(), expect)
        if bad:
            return "fail", bad

    if native and re.search(r"^def main\b", text, re.M):
        code, vm, err = call(["leec", "run", "--no-eval", *ffi, path], env, timeout)
        if code:
            return "fail", f"只執行 main 時，結束代碼 {code}\n{err}"
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "program"
            code, out, err = call(["leec", "build", *ffi, "-o", exe, path], env, timeout)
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
        files = [p.read_text(encoding="utf-8") for p in sorted((HERE / num).glob("*.lee"))]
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
    ap.add_argument("prefix", nargs="*", help="只測試這幾篇，例如 03.1 或 09")
    ap.add_argument("--lee", help="lee 專案的位置（用它的 target/release 與 lib）")
    ap.add_argument("--no-native", action="store_true", help="不編譯成執行檔")
    ap.add_argument("--jobs", type=int, default=min(6, os.cpu_count() or 1))
    ap.add_argument("--timeout", type=int, default=300, help="每一步的秒數上限")
    a = ap.parse_args()

    env = dict(os.environ)
    if a.lee:
        root = Path(a.lee).expanduser().resolve()
        env["PATH"] = f"{root / 'target/release'}{os.pathsep}{env['PATH']}"
        env["LEE_PATH"] = str(root / "lib")
    if not shutil.which("leec", path=env["PATH"]):
        sys.exit("找不到 leec。請用 --lee 指定 lee 專案的位置，或把 leec 放進 PATH。")
    if "LEE_PATH" not in env:
        sys.exit("沒有設定 LEE_PATH（lee 專案的 lib 資料夾）。也可以用 --lee 指定專案的位置。")
    native = not a.no_native and (shutil.which("cc", path=env["PATH"]) is not None)

    files = [p for p in sorted(HERE.glob("*/*")) if p.suffix in (".lee", ".sh")
             and (not a.prefix or any(p.parent.name.startswith(x) for x in a.prefix))]
    if not files:
        sys.exit("沒有符合的範例。")
    version = call(["leec", "version"], env, 60)[1].strip()
    print(version)
    if VERSION not in version.split():
        print(f"注意：本書使用 lee {VERSION}（git checkout {COMMIT}），其他版本的結果可能不同。")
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
