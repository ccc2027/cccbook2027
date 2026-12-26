#!/usr/bin/env python3
# 11.2 2016年語言伺服器到AI作者的工具
# 扮演編輯器，和 lee lsp 對話：查目標、收錯誤
import json, pathlib, subprocess, sys

server = subprocess.Popen(["lee", "lsp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)


def send(method, params, id=None):
    message = {"jsonrpc": "2.0", "method": method, "params": params}
    if id is not None:
        message["id"] = id
    body = json.dumps(message).encode()
    server.stdin.write(b"Content-Length: %d\r\n\r\n" % len(body) + body)
    server.stdin.flush()


def receive():
    length = 0
    while line := server.stdout.readline().strip():
        if line.lower().startswith(b"content-length:"):
            length = int(line.split(b":")[1])
    return json.loads(server.stdout.read(length))


def open_file(uri, text):
    send("textDocument/didOpen", {"textDocument": {
        "uri": uri, "languageId": "lee", "version": 1, "text": text}})
    return receive()["params"]["diagnostics"]


send("initialize", {"capabilities": {}}, id=1)
info = receive()["result"]["serverInfo"]
print(f"伺服器：{info['name']} {info['version']}")
send("initialized", {})

path = pathlib.Path(sys.argv[1]).resolve()
print(f"錯誤：{len(open_file(path.as_uri(), path.read_text(encoding='utf-8')))} 個")
send("textDocument/hover", {"textDocument": {"uri": path.as_uri()},
                            "position": {"line": int(sys.argv[2]), "character": 5}}, id=2)
print(receive()["result"]["contents"]["value"])

wrong = "def x : Nat := true\ndef y : Nat := lenght\n"
for e in open_file("file:///tmp/wrong.lee", wrong):
    print(f"第 {e['range']['start']['line'] + 1} 行：{e['message'].splitlines()[0]}")

send("shutdown", None, id=3)
receive()
send("exit", None)
