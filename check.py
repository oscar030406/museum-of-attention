"""检查网站的数据和页面。改过 curation/ 或 site/ 之后先运行 build_data.py，再运行它。

用法：python check.py        需要 Node.js。全部通过时退出码为 0，没通过的会列出具体条目。
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE / "site"
sys.path.insert(0, str(HERE))
import build_data as bd  # noqa: E402
from fetch_paper_metadata import WORK_ID, identifiers  # noqa: E402

failures: list[str] = []


def check(name: str, bad: list) -> None:
    if bad:
        failures.append(name)
        print(f"FAIL {name}：{len(bad)} 处")
        for b in bad[:10]:
            print("     ", b)
    else:
        print(f"ok   {name}")


def english_cjk(data: dict) -> list[str]:
    """列出英文模式会显示、却含中日韩字符的数据字段。范围和 app.js 英文模式取的字段一致。"""
    bad = []

    def look(where: str, field: str, v) -> None:
        if isinstance(v, str) and bd.CJK.search(v):
            bad.append(f"{where} {field}: {v[:60]}")

    for e in data["exhibits"]:
        look(e["id"], "name_en", e["name_en"])
        for k, v in e.get("en", {}).items():
            look(e["id"], f"en.{k}", v)
        for k in ("fig_no", "caption"):
            look(e["id"], f"figure.{k}", (e.get("figure") or {}).get(k))
        for k in ("repo", "commit", "arxiv", "doi"):
            look(e["id"], k, e.get(k))
        for i, c in enumerate(e["copies"]):
            for k, v in c.get("en", {}).items():
                look(e["id"], f"copies[{i}].en.{k}", v)
            for k in ("repo", "commit"):
                look(e["id"], f"copies[{i}].{k}", c.get(k))
            for fn in c.get("code_files", []):
                look(e["id"], f"copies[{i}].code_files", fn)
    for n in data["graph"]["nodes"]:
        look(n["id"], "label" if n["kind"] == "exhibit" else "label_en", n["label"] if n["kind"] == "exhibit" else n.get("label_en"))
    for h in data["halls"]["fields"]:
        look(h["field"], "en", h.get("en") or h["field"])
        for tk in h["tasks"]:
            look(tk["task"], "en", tk.get("en") or tk["task"])
    for k, d in data["directions"].items():
        look(f"方向 {k}", "en", d.get("en") or d["zh"])
    story = data.get("story") or {}
    look("导览", "thesis_en", story.get("thesis_en"))
    for c in story.get("chapters", []):
        for k in ("title_en", "lede_en"):
            look(f"导览 {c.get('id')}", k, c.get(k))
        for sec in c["sections"]:
            look(f"导览 {c.get('id')}", "text_en", sec.get("text_en"))
        for a in c.get("anchors", []):
            look(f"导览 {c.get('id')}/{a.get('id')}", "note_en", a.get("note_en"))
    return bad


def citation_errors(data: dict) -> list:
    graph = data["citation_graph"]
    works = graph["works"]
    curation = bd.load_curation_json(bd.CURATION / "paper_citations.json")
    lookup = curation.get("identifiers", {})
    refs = curation.get("references", {})
    exhibits = {e["id"]: e for e in data["exhibits"]}
    bad = []
    seen = Counter()
    for work, members in works.items():
        if not WORK_ID.fullmatch(work) or work not in refs or not members:
            bad.append(work)
        seen.update(members)
        for exhibit_id in members:
            ids = identifiers(exhibits.get(exhibit_id, {}))
            if {lookup[key] for key in ids if key in lookup} != {work}:
                bad.append((work, exhibit_id))
    actual = Counter((edge["citing"], edge["cited"]) for edge in graph["edges"])
    expected = {(work, ref) for work in works for ref in refs.get(work, []) if ref in works and work != ref}
    bad.extend(pair for pair in actual.keys() | expected if actual[pair] != (pair in expected))
    matched = {e["id"] for e in data["exhibits"] if len({lookup[k] for k in identifiers(e) if k in lookup}) == 1}
    bad.extend(i for i in seen.keys() | matched if seen[i] != (i in matched))
    if (bd.CURATION / "paper_citations.json").exists() and (
        curation.get("provider"), curation.get("license")
    ) != ("OpenAlex", "CC0-1.0"):
        bad.append("OpenAlex / CC0-1.0")
    return bad


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    data = json.loads((SITE / "data" / "museum.json").read_text(encoding="utf-8"))
    code = json.loads((SITE / "data" / "code.json").read_text(encoding="utf-8"))
    ex = data["exhibits"]
    ids = [e["id"] for e in ex]

    # 展品编号唯一，页面靠它定位展品
    check("展品编号唯一", [k for k, n in Counter(ids).items() if n > 1])

    # 谱系边和图谱边的两端都存在
    idset = set(ids)
    check("谱系边两端都是展品", [g for g in data["edges"] if g["source"] not in idset or g["target"] not in idset])
    gids = {n["id"] for n in data["graph"]["nodes"]}
    check("图谱边两端都存在", [l for l in data["graph"]["links"] if l["source"] not in gids or l["target"] not in gids])
    check("馆内引用方向、论文标识和出处一致", citation_errors(data))

    # code.json 只放我照论文写的代码：别人仓库的代码有不少没有写明许可证
    own = {c["name_en"]: c["code_files"] for e in ex for c in e["copies"] if c["source_type"] == "repro" and c.get("code_files")}
    check("code.json 只含照论文写的代码", [n for n in own.keys() | code.keys() if list(code.get(n, {})) != own.get(n)])

    # 测试结果说清做没做对照，内部记录的说法不出现在网站上
    texts = [(e["id"], v) for e in ex for v in [e["mechanism"], e["verification"], e.get("skip_reason"), *(c.get("verification") for c in e["copies"])] if v]
    check("测试结果没有自相矛盾", [i for i, v in texts if bd.contradictory(v)])
    check("展品文字里没有内部记录的说法", [f"{i}: {v[:60]}" for i, v in texts if re.search(r"队列第|队列备注|工单|验证记录|本机|库内|收集会话", v)])

    # 「缺」的标记和字段实际取值一致：页面上写缺的必须真的为空
    bad = []
    for e in ex:
        for k in e["missing"]:
            if k != "paper_link" and e.get(k):
                bad.append((e["id"], k))
    check("缺字段标记与取值一致", bad)

    # 页面不从外部域名加载资源：国内访问不了 Google Fonts 等，也不把访客信息交给第三方
    ext_refs = []
    for f in [SITE / "index.html", *sorted((SITE / "assets").glob("*.css")), *sorted((SITE / "assets").glob("*.js")), SITE / "assets" / "fonts" / "fonts.css"]:
        t = f.read_text(encoding="utf-8")
        for m in re.finditer(r'(?:src=|href=|url\(|@import\s+)["\']?(https?:)?//[^"\')\s]+', t):
            if f.suffix == ".html" and "<a " in t[max(0, m.start() - 40):m.start()]:
                continue
            ext_refs.append(f"{f.relative_to(HERE)}: {m.group(0)[:80]}")
    check("不从外部域名加载资源", ext_refs)

    # index.html 引用的本地文件都存在
    html = (SITE / "index.html").read_text(encoding="utf-8")
    refs = re.findall(r'(?:src|href)="(assets/[^"#?]+)', html) + ["data/museum.json", "data/code.json", "assets/vendor/graph3d.min.js", "assets/rose.svg", "assets/motion.js", "assets/overview.js", "assets/overview.css", "assets/frame-light.svg", "assets/frame-dark.svg"]
    check("引用的本地文件都存在", [p for p in refs if not (SITE / p).exists()])

    # 中英文案的键一致：切换语言时不出现空白
    app = (SITE / "assets" / "app.js").read_text(encoding="utf-8")
    graph = (SITE / "assets" / "graph.js").read_text(encoding="utf-8")
    decl = re.search(r"const I18N = \{.*?\n\};", app, re.S).group(0)
    assigns = "\n".join(re.findall(r"Object\.assign\(I18N\.(?:zh|en), \{.*?\n\}\);", graph, re.S))
    js = decl + "\n" + assigns + """
      const flat = (o, p = "") => Object.entries(o).flatMap(([k, v]) =>
        v && typeof v === "object" ? flat(v, p + k + ".") : [p + k]);
      const zh = new Set(flat(I18N.zh)), en = new Set(flat(I18N.en));
      const vals = (o, p = "") => Object.entries(o).flatMap(([k, v]) => {
        if (typeof v === "function") { try { v = v({ fig_no: "Figure 1" }, 2, 3); } catch (e) { v = String(e); } }
        return v && typeof v === "object" ? vals(v, p + k + ".") : [[p + k, String(v)]];
      });
      const cjk = vals(I18N.en).filter(([k, v]) => /[\\u3000-\\u303f\\u3400-\\u9fff\\uff00-\\uffef]/.test(v)).map(([k, v]) => k + ": " + v);
      console.log(JSON.stringify({ keys: [...zh].filter(k => !en.has(k)).concat([...en].filter(k => !zh.has(k))), cjk }));"""
    r = subprocess.run(["node", "-e", js], capture_output=True, text=True, encoding="utf-8")
    res = {"keys": [r.stderr.strip()], "cjk": [r.stderr.strip()]} if r.returncode else json.loads(r.stdout)
    check("中英文案的键一致", res["keys"])

    # museum.json 引用的论文图都在 site/ 下
    check("引用的论文图文件都存在", [f"{e['id']}: {e['figure']['file']}" for e in ex if e.get("figure") and not (SITE / e["figure"]["file"]).is_file()])

    # 英文模式显示的文字里没有中日韩字符：切到英文后不该再看到中文
    check("英文模式显示的字段没有中文", res["cjk"] + english_cjk(data))

    # 导览稿点名的展品都在馆内：展品编号随年份和名字生成，改名后导览会指向不存在的展品
    chapters = (data.get("story") or {}).get("chapters", [])
    check("导览的代表展品都在馆内", [f"{c.get('id')}: {a.get('id')}" for c in chapters for a in c.get("anchors", []) if a.get("id") not in idset])

    # 关于页写的第三方版本和实际打包的一致：升级依赖时容易忘改页面
    deps = json.loads((HERE / "vendor-build" / "package.json").read_text(encoding="utf-8"))["dependencies"]
    check("关于页的第三方版本与打包一致",
          [f"{k} {v}" for k, v in deps.items() if k in ("3d-force-graph", "three") and f"{'three.js' if k == 'three' else k} {v}" not in app])
    versions = (SITE / "assets" / "vendor" / "VERSIONS.txt").read_text(encoding="utf-8").splitlines()
    check("打包记录的版本与依赖一致", sorted(set(versions) ^ {f"{k} {v}" for k, v in deps.items()}))

    print()
    print("全部通过" if not failures else f"{len(failures)} 项没有通过：{'、'.join(failures)}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
