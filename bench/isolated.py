import base64
import json
import uuid
from concurrent.futures import ThreadPoolExecutor
from client import Browser, Client, ROOT


# 五个独立进程并发操作同一浏览器，读回各自的页面内容。
def exercise(c, i):
    first = c.call("new_page", url="about:blank")
    c.call("evaluate_script", function=f"()=>document.body.innerHTML='<input aria-label=\"name\"><b>client{i}</b>'")
    snap = c.call("take_snapshot")
    uid = next(line.split()[0] for line in snap.splitlines() if "textbox" in line)
    c.call("fill", uid=uid, value=f"agent{i}")
    c.call("press_key", key="Backspace")
    c.call("new_page", url="about:blank")
    own = c.call("select_page", pageId=1)
    value = c.call("evaluate_script", function="()=>[document.body.innerText,document.querySelector('input').value]")
    photo = base64.b64decode(c.call("take_screenshot", maxWidth=400, format="webp"))
    c.call("close_page", pageId=2)
    c.call("close_page", pageId=1)
    try:
        blocked = c.call("close_page", pageId=999)
    except RuntimeError as e:
        blocked = str(e)
    return dict(client=i, first=first, pages=own, readback=value, format=photo[8:12].decode(),
                bytes=len(photo), rejected=blocked, end=c.call("list_pages"))


# 只在专用配置中运行，输出可供人工复核的观察值。
if __name__ == "__main__":
    b = Browser()
    clients = []
    group = uuid.uuid4().hex
    try:
        with ThreadPoolExecutor(5) as pool:
            clients = list(pool.map(lambda _: Client("bt", b, group), range(5)))
            rows = list(pool.map(exercise, clients, range(5)))
            print(json.dumps(rows, indent=2))
            (ROOT / "results/isolated.json").write_text(json.dumps(rows, indent=2)+"\n")
    finally:
        for c in clients:
            c.close()
        b.close()
