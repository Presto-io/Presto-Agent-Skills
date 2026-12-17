"""Convert an approved Schema 2 manuscript to standalone Typst."""
import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
ROLES = dict(zip(("一辩", "二辩", "三辩", "四辩"), ("first", "second", "third", "fourth")))
TABLES = {
    "来源": "来源 ID|类型|名称|定位",
    "赛程": "辩位|环节|秒数|对象|反问|打断|状态",
    "争点": "争点 ID|关键词",
    "证据": "证据 ID|名称|争点|口头出处|对应论点|能说明|不能推出|来源|核验|摘录",
    "复核记录": "定位|来源|处理|状态|说明",
}
REQUIRED = "revision event motion side position thesis edition rules_status".split()
OPTIONAL = "rules_source paper_allowed paper_policy timing_signal stage_order free_debate_handoff".split()
PERMISSIONS = {"允许", "禁止", "主持示意", "不适用", "待确认", ""}


def check(condition, line, message):
    if not condition:
        raise ValueError(f"{line}: {message}")


def plain(value, line):
    check(not re.search(r"[\x00-\x1f\x7f\ud800-\udfff]|</?[A-Za-z][^>]*>|\[[^\]]*\]\([^)]*\)", value),
          line, "文本包含不支持的控制字符、HTML 或链接")
    return value


def table(lines, header):
    for number, row in lines:
        check(row.startswith("|") and row.endswith("|"), number, "表格须有首尾竖线")
    decoded = []
    for number, row in lines:
        parts = [[]]
        for token in re.findall(r"\\[\\|]|\\.|\\|[^\\|]+|\|", row[1:-1]):
            if token == "|":
                parts.append([])
            else:
                check(not token.startswith("\\") or token in (r"\|", r"\\"), number, "表格转义无效")
                parts[-1].append(token[-1] if token.startswith("\\") else token)
        result = [plain("".join(part).strip(), number) for part in parts]
        check(len(result) == len(header.split("|")), number, "表格列数不匹配")
        decoded.append((number, result))
    check(len(decoded) >= 2, lines[0][0] if lines else 1, "缺少表头或分隔行")
    check(decoded[0][1] == header.split("|"), decoded[0][0], f"表头须为 {header}")
    check(all(re.fullmatch(r"---+", c) for c in decoded[1][1]), decoded[1][0], "表格分隔行无效")
    return decoded[2:]


def scan(raw):
    numbered = list(enumerate(raw.split("\n"), 1))
    check(numbered[0][1] == "---", 1, "缺少 frontmatter")
    end = next((n for n, s in numbered[1:] if s == "---"), None)
    check(end is not None, 1, "frontmatter 未闭合")
    meta = {}
    locations = {}
    for n, line in numbered[1:end - 1]:
        key, sep, value = line.partition(":")
        check(sep and key in REQUIRED + OPTIONAL + ["schema_version"] and key not in meta, n,
              f"未知或重复的字段 {key}")
        try:
            value = json.loads(value)
        except ValueError as exc:
            raise ValueError(f"{n}: {key} 的值须为双引号字符串或版本整数") from exc
        if key == "schema_version":
            check(type(value) is int and value == 2, n, "仅支持 Schema 2")
        else:
            check(isinstance(value, str) and value.strip(), n, f"{key} 须为非空字符串")
            plain(value, n)
        meta[key], locations[key] = value, n
    check(not (set(REQUIRED + ["schema_version"]) - meta.keys()), 1, "frontmatter 缺少必填字段")
    for key, allowed in {
        "side": {"正方", "反方"}, "edition": {"practice", "competition"},
        "rules_status": {"mock", "pending", "confirmed"}, "paper_allowed": {"yes", "no"}, "free_debate_handoff": {"seat"},
    }.items():
        if key in meta:
            check(meta[key] in allowed, locations[key], f"{key} 的值无效")
    sections = {}
    current = None
    for n, line in numbered[end:]:
        plain(line, n)
        if not line.strip():
            continue
        if line.startswith("## "):
            current = line[3:]
            check(current not in sections, n, "二级标题重复")
            sections[current] = []
        else:
            check(current is not None, n, "正文须从「来源」开始")
            sections[current].append((n, line))
    order = ["来源", "赛程", "争点", "证据", *ROLES, "复核记录"]
    check(list(sections) == order, end + 1, "二级标题缺失、未知或次序错误")
    return meta, locations, sections


def references(value, pool, line):
    parts = [item.strip() for item in value.split(",")] if value else []
    check(len(parts) == len(set(parts)), line, "引用重复")
    for part in parts:
        check(part in pool, line, f"未定义的引用 {part!r}")
    return parts


def registry(rows, prefix, optional_tail=False):
    result = {}
    for n, (key, *values) in rows:
        check(re.fullmatch(prefix + r"[0-9]{2,4}", key) and key not in result, n,
              f"编号无效或重复 {key}")
        check(all(values[:-1] if optional_tail else values), n, f"{key} 缺少必填值")
        result[key] = (n, values)
    return result


def parse_page(title, n, lines, role, rounds, topics, evidence):
    stage, sep, heading = title.partition(" · ")
    check(sep and heading.strip(), n, "标题应为「环节 · 页题」")
    check(stage in rounds or stage == "备练短答", n, f"{role} 无启用环节「{stage}」")
    ids, sep, name = heading.partition("｜")
    topic_ids = references(ids, topics, n) if sep else []
    name = (name if sep else heading).strip()
    check(name, n, "页题为空")
    lines = list(lines)
    citations = []
    citation_line = n
    if lines and lines[-1][1].startswith("证据："):
        citation_line, tail = lines.pop()
        citations = references(tail.removeprefix("证据：").strip(), evidence, citation_line)
        check(citations, citation_line, "证据引用不能为空")
    check(lines, n, "缺少正文")
    page = dict(title=name, name=name, stage=stage, line=n, citations=citations,
                citation_line=citation_line)
    if lines[0][1].startswith("|"):
        rows = table(lines, "段落|争点|必讲|可跳")
        check(rows and stage != "备练短答", n, "顺读陈述须有内容和启用环节")
        sections = []
        for ln, (label, topic, must, extra) in rows:
            check(label and must, ln, "段落和必讲不能为空")
            if topic:
                check(topic in topics, ln, f"未知争点 {topic}")
                if topic not in topic_ids:
                    topic_ids.append(topic)
            sections.append([f"{topic} · {label}" if topic else label, must, extra])
        page.update(kind="speech", sections=sections)
    else:
        check(topic_ids, n, "卡片标题须标注争点")
        actions = []
        for ln, paragraph in lines:
            match = re.fullmatch(r"\*\*(先说|首问|目标|开场|可跳|收束|(?:回应|提示|追问|展开|中段)（[^（）]+）)\*\*[ 　]+(.+)", paragraph)
            check(match, ln, "无法识别的提示段")
            action, body = match.groups()
            check(body.strip(), ln, "提示段正文为空")
            key, _, label = action.rstrip("）").partition("（")
            actions.append((key, label or key, body.strip(), ln))
        types = [a[0] for a in actions]
        if types[0] == "开场":
            middle = actions[1:-1]
            flow = types[1:-1]
            if flow and flow[-1] == "可跳":
                flow = flow[:-1]
            check(len(actions) >= 2 and types[-1] == "收束" and
                  all(t == "中段" for t in flow), n, "结辩须按开场、中段、可跳、收束排列")
            page.update(kind="closing", opening=actions[0][2], ending=actions[-1][2],
                        middle=[[label, body] for key, label, body, _ in middle if key == "中段"],
                        optional=next((body for key, _, body, _ in middle if key == "可跳"), ""))
        else:
            if types[0] == "首问":
                check(types[1:2] == ["目标"] and types.count("追问") >= 2
                      and all(t in {"追问", "提示"} for t in types[2:]), n, "质询须有目标和至少两条追问")
                check(stage != "备练短答", n, "首问须绑定启用环节")
            else:
                check(types[0] == "先说" and all(t in {"回应", "提示", "展开"} for t in types[1:]),
                      n, "回应卡须先写「先说」")

            labels = set()
            for _, label, _, ln in actions[1:]:
                check(label not in labels, ln, f"提示标签重复 {label}")
                labels.add(label)
            page.update(kind="card", say=actions[0][2], details=[[key, label, body] for key, label, body, _ in actions[1:]],
                        choices=[a[1] for a in actions if a[0] == "追问"])
        page["title"] = f"{topic_ids[0]}｜{name}"
    check(stage != "备练短答" or page["kind"] == "card", n, "备练短答须用回应卡")
    for key in citations:
        check(set(topic_ids) & set(evidence[key]["topics"]), citation_line, f"{key} 与本页争点无关")
    action = {"closing": "结辩", "speech": stage, "card": "追问" if page.get("choices")
              else ("短答" if stage == "备练短答" else stage)}[page["kind"]]
    page["refs"] = [[key, action] for key in topic_ids]
    return page


def manuscript(raw):
    meta, locations, sections = scan(raw)
    tables = {name: table(sections[name], header) for name, header in TABLES.items()}
    sources = registry(tables["来源"], "S")
    for n, (kind, _, _) in sources.values():
        check(kind in {"rules", "draft", "material", "mock"}, n, "来源类型无效")
    topics = registry(tables["争点"], "C")
    check(topics, 1, "至少需要一个争点")
    formal = meta["edition"] == "competition"
    if "rules_source" in meta:
        key = meta["rules_source"]
        check(key in sources and sources[key][1][0] == "rules", locations["rules_source"], "赛规须引用 rules 来源")
    if formal:
        check(meta["rules_status"] == "confirmed", locations["rules_status"], "正式版赛规尚未确认")
        for key in ("rules_source", "paper_policy", "timing_signal"):
            check(key in meta, 1, f"正式版缺少 {key}")
        check(meta.get("paper_allowed") == "yes", locations.get("paper_allowed", 1), "正式版须确认允许带纸稿")
    evidence = {}
    for key, (n, (title, ids, oral, applies, supports, limits, source, status, passage)) in registry(
            tables["证据"], "E", optional_tail=True).items():
        check(status in {"mock", "pending", "verified"}, n, "证据核验状态无效")
        references(source, sources, n)
        check(source in sources, n, "证据须引用单一来源")
        kind, name, location = sources[source][1]
        check(status != "verified" or kind == "material", n, "已核证据须引用 material 来源")
        evidence[key] = dict(id=key, title=title, topics=references(ids, topics, n), oral=oral,
                             applies=applies, supports=supports, limits=limits,
                             source=f"{name} · {location}", status=status, passage=passage)
    schedules = {role: {} for role in ROLES}
    for n, (role, stage, seconds, target, reply, interrupt, state) in tables["赛程"]:
        check(role in ROLES and stage and stage != "备练短答", n, "辩位或环节无效")
        check(stage not in schedules[role], n, "本辩位的环节重复")
        check(state in {"启用", "未启用", "待确认"} and reply in PERMISSIONS and interrupt in PERMISSIONS,
              n, "赛程状态或权限无效")
        check(not seconds or re.fullmatch(r"[1-9][0-9]*", seconds), n, "秒数须为正整数")
        if formal:
            check(state != "待确认", n, "正式版环节尚未确认")
            if state == "启用":
                check(seconds and target and reply not in {"", "待确认"} and interrupt not in {"", "待确认"},
                      n, "正式环节须填写时长、对象、反问和打断权限")
        time = f"{int(seconds)//60}:{int(seconds)%60:02}" if seconds else "待确认"
        rule = f"{target or '对象待确认'}　反问：{reply or '待确认'}　打断：{interrupt or '待确认'}"
        schedules[role][stage] = (state, [stage, time, rule])
    stage_order = {}
    if "stage_order" in meta:
        stages = [part.strip() for part in meta["stage_order"].split(",")]
        check(all(stages) and len(stages) == len(set(stages)), locations["stage_order"],
              "环节编号顺序有空项或重复")
        enabled = {name for role in schedules.values() for name, (state, _) in role.items()
                   if state == "启用"}
        check(set(stages) == enabled, locations["stage_order"], "顺序须覆盖全部已启用环节")
        stage_order = {stage: i for i, stage in enumerate(stages, 1)}
    reviews = {}
    for n, (where, source, action, state, info) in tables["复核记录"]:
        check(where and info and state in {"已确认", "待复核"} and
              action in {"摘录", "剪裁", "合并", "改写", "待补", "模拟"}, n, "复核记录字段无效")
        check(not source or source in sources, n, f"未知来源 {source}")
        check(not formal or state == "已确认", n, "正式版仍有待复核事项")
        reviews.setdefault(where, []).append((n, source))
    books = []
    locations_found = {"rules", *evidence}
    for role, book_id in ROLES.items():
        lines = list(sections[role])
        source = ""
        if lines and lines[0][1].startswith("原稿："):
            n, line = lines.pop(0)
            source = line.removeprefix("原稿：").strip()
            check(source in sources and sources[source][1][0] in {"draft", "mock"}, n, "原稿须引用 draft 或 mock 来源")
        active = {name: row for name, (state, row) in schedules[role].items() if state == "启用"}
        groups = []
        for n, line in lines:
            if line.startswith("### "):
                groups.append((n, line[4:], []))
            else:
                check(groups, n, f"{role} 须用三级标题开始发言块")
                groups[-1][2].append((n, line))
        titles = set()
        pages = []
        cited = {}
        for n, title, body in groups:
            page = parse_page(title, n, body, role, active, topics, evidence)
            name = page["name"]
            check(name not in titles, n, f"页题重复「{name}」")
            titles.add(name)
            where = f"{role}／{name}"
            locations_found.add(where)
            if formal and page["stage"] == "备练短答":
                continue
            if formal:
                local = [ref for _, ref in reviews.get(where, []) if ref] or [source]
                check(all(ref in sources and sources[ref][1][0] == "draft" for ref in local),
                      n, "正式发言须有可追溯的 draft 原稿来源")
            for key in page["citations"]:
                check(not formal or evidence[key]["status"] == "verified", page["citation_line"],
                      f"正式版不能引用模拟或待核证据 {key}")
                cited.setdefault(key, None)
            page["key"] = f"p{len(pages) + 1}"
            if page["stage"] in active:
                page["round"] = list(active).index(page["stage"])
            if page["stage"] in stage_order:
                page["phase"] = stage_order[page["stage"]]
            pages.append(page)
        check(pages, groups[0][0] if groups else 1, f"{role} 缺少发言块")
        if formal:
            check(active and set(active) <= {p["stage"] for p in pages}, 1, f"{role} 的启用赛程缺少对应发言")
        for key in cited:
            material = evidence[key]
            pages.append(dict(key=key, kind="evidence", title=material["title"], material=material,
                              refs=[[topic, f"证据 {key}"] for topic in material["topics"]]))
        pages.append(dict(key="notes", kind="notes", title="交锋现场记录", refs=[]))
        books.append(dict(id=book_id, role=role, rounds=list(active.values()), pages=pages,
                          optional="、".join(name for name, (state, _) in schedules[role].items() if state == "未启用"),
                          pending="、".join(name for name, (state, _) in schedules[role].items() if state == "待确认")))
    for where, entries in reviews.items():
        check(where in locations_found, entries[0][0], f"复核定位未找到「{where}」")
    return {**meta, "books": books, "topics": [[key, values[0]] for key, (_, values) in topics.items()]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path, help="新建 .typ 文件，省略则输出到 stdout")
    args = parser.parse_args()
    try:
        data = manuscript(args.input.read_text(encoding="utf-8"))
        layout = (ROOT / "templates/layout.typ").read_text(encoding="utf-8")
        # Typst receives one quoted JSON string, never Markdown as source code.
        payload = json.dumps(json.dumps(data, ensure_ascii=False, separators=(",", ":")), ensure_ascii=False)
        result = f"{layout}\n#handbook(json(bytes({payload})))\n"
        if args.output:
            if args.output.suffix != ".typ":
                raise ValueError("输出文件须使用 .typ 扩展名")
            with args.output.open("x", encoding="utf-8", newline="\n") as handle:
                handle.write(result)
        else:
            sys.stdout.write(result)
    except (OSError, ValueError) as error:
        print(f"{args.input}:{error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
