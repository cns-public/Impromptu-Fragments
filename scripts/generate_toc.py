import json
import os
import re

ROOT_DIR = "iski"
ROOT_README = os.path.join(ROOT_DIR, "README.md")
LIST_MARKER = "<!-- AUTO-GENERATED-LIST -->"

def get_md_title(filepath):
    """mdファイルから最初の見出し(# )または最初の非空行を取得"""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    return re.sub(r"^#+\s*", "", line)
    except Exception:
        pass
    return os.path.basename(filepath)

def load_meta(scenario_path, folder_name):
    meta_path = os.path.join(scenario_path, "_meta.json")
    if os.path.exists(meta_path):
        with open(meta_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"title": folder_name, "type": "", "description": "", "chapters": {}}

def process_scenario(scenario_path, folder_name):
    meta = load_meta(scenario_path, folder_name)
    title = meta.get("title", folder_name)
    desc = meta.get("description", "")
    story_type = meta.get("type", "")
    chapters_map = meta.get("chapters", {})

    subdirs = sorted([
        d for d in os.listdir(scenario_path)
        if os.path.isdir(os.path.join(scenario_path, d)) and not d.startswith(".")
    ])
    md_files = sorted([
        f for f in os.listdir(scenario_path)
        if f.endswith(".md") and f not in ("DESCRIPTION.md", "README.md")
    ])

    # 単発（short.md のみ）の場合：DESCRIPTION.mdは作らず直接リンクを返す
    if not subdirs and md_files == ["short.md"]:
        ep_title = get_md_title(os.path.join(scenario_path, "short.md"))
        display_title = title if title != folder_name else ep_title
        return display_title, story_type or "単発", f"./{folder_name}/short.md"

    # 連作（章あり / 章なし）の場合：DESCRIPTION.md を生成
    lines = [f"# {title}", ""]
    if desc:
        lines.extend([desc, ""])
    if story_type:
        lines.extend([f"## [{story_type}]", ""])
    lines.extend(["# 各話", ""])

    if subdirs:
        # 章フォルダありパターン
        for d in subdirs:
            ch_title = chapters_map.get(d, d)
            lines.extend([f"## {ch_title}", ""])
            ch_path = os.path.join(scenario_path, d)
            ch_files = sorted([f for f in os.listdir(ch_path) if f.endswith(".md")])
            for f in ch_files:
                ep_title = get_md_title(os.path.join(ch_path, f))
                lines.extend([f"・ [{ep_title}](./{d}/{f})", ""])
    else:
        # 直下に連番mdがあるパターン
        for f in md_files:
            ep_title = get_md_title(os.path.join(scenario_path, f))
            lines.extend([f"・ [{ep_title}](./{f})", ""])

    desc_path = os.path.join(scenario_path, "DESCRIPTION.md")
    with open(desc_path, "w", encoding="utf-8") as out:
        out.write("\n".join(lines).rstrip() + "\n")

    return title, story_type or "連作", f"./{folder_name}/DESCRIPTION.md"

def update_root_readme(scenario_links):
    if not os.path.exists(ROOT_README):
        return
    with open(ROOT_README, "r", encoding="utf-8") as f:
        content = f.read()

    # マーカー以前の手書き紹介文を保持
    base_content = content.split(LIST_MARKER)[0].rstrip()

    list_lines = [base_content, "", LIST_MARKER, "", "## 収録シナリオ一覧", ""]
    for title, stype, link in scenario_links:
        badge = f"[{stype}] " if stype else ""
        list_lines.append(f"・ {badge}[{title}]({link})")
        list_lines.append("")

    with open(ROOT_README, "w", encoding="utf-8") as out:
        out.write("\n".join(list_lines).rstrip() + "\n")

def main():
    scenarios = sorted([
        d for d in os.listdir(ROOT_DIR)
        if os.path.isdir(os.path.join(ROOT_DIR, d)) and not d.startswith(".")
    ])

    scenario_links = []
    for folder in scenarios:
        path = os.path.join(ROOT_DIR, folder)
        info = process_scenario(path, folder)
        scenario_links.append(info)

    update_root_readme(scenario_links)

if __name__ == "__main__":
    main()
