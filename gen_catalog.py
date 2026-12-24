"""自動掃描目錄生成首頁、各分類書目總覽頁與 MkDocs 導覽 (SUMMARY.md)"""
import os
import posixpath
import re
from pathlib import Path

import mkdocs_gen_files

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "課程"
SKIP_NAMES = {"todo.md", "prompts.md", "prompt.md", "list.md"}
SKIP_PREFIX = ("session-", ".")
SKIP_DIRS = {"javascripts", "stylesheets"}


def natural_key(name: str):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", name)]


def keep(path: Path) -> bool:
    if path.name in SKIP_NAMES or path.name.startswith(SKIP_PREFIX):
        return False
    if any(part.startswith(("_", ".")) for part in path.parts):
        return False
    return True


def description(readme: Path) -> str:
    try:
        for line in readme.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith(("#", "!", "[", "<", ">", "|", "```")):
                continue
            text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", line)
            text = re.sub(r"[*_`]", "", text)
            if text:
                return text[:80] + ("…" if len(text) > 80 else "")
    except Exception:
        pass
    return ""


def books_in(category: Path):
    """以目錄自動辨識書籍：含有 .md 檔案的子目錄即視為一本書。"""
    books = set()
    for md in category.rglob("*.md"):
        if not keep(md):
            continue
        rel = md.parent
        while rel != category:
            parent = rel.parent
            # 最接近 category 且自身直接含 md 的目錄即為書目
            if any(keep(p) and p.suffix == ".md" for p in rel.iterdir()):
                books.add(rel)
                break
            rel = parent
    return sorted(books, key=lambda p: natural_key(p.as_posix()))


def book_link(book: Path) -> str:
    readme = book / "README.md"
    if readme.exists():
        return readme.as_posix()
    return (book / "index.md").as_posix()


def write_generated_index(item: Path, children: list[Path]):
    """為沒有 README.md 的目錄生成虛擬 index.md，避免站內連結 404"""
    with mkdocs_gen_files.open(item / "index.md", "w", encoding="utf-8") as f:
        f.write(f"# {item.name}\n\n")
        if not children:
            f.write("（本目錄尚無內容）\n")
            return
        for child in children:
            if child.is_dir():
                link = "README.md" if (child / "README.md").exists() else "index.md"
                f.write(f"- [{child.name}]({link})\n")
            else:
                f.write(f"- [{child.stem}]({child.name})\n")


def children_of(item: Path):
    dirs = sorted(
        [p for p in item.iterdir() if keep(p) and p.is_dir() and p.name not in SKIP_DIRS],
        key=lambda p: natural_key(p.name),
    )
    files = sorted(
        [p for p in item.iterdir() if keep(p) and p.is_file() and p.suffix == ".md"],
        key=lambda p: natural_key(p.name),
    )
    return dirs + files


def write_nav_item(nav_file, item: Path, depth: int):
    indent = "    " * depth
    if item.is_dir():
        readme = item / "README.md"
        has_readme = readme.exists()
        link = book_link(item)
        children = children_of(item)
        if not has_readme:
            write_generated_index(item, children)
        nav_file.write(f"{indent}- [{item.name}]({link})\n")
        for child in children:
            write_nav_item(nav_file, child, depth + 1)
    else:
        nav_file.write(f"{indent}- [{item.stem}]({item.as_posix()})\n")


def write_catalog(category: Path, category_name: str):
    books = books_in(category)
    out_path = Path("catalog") / f"{category_name}.md"
    with mkdocs_gen_files.open(out_path, "w", encoding="utf-8") as f:
        f.write(f"# {category_name}（共 {len(books)} 本）\n\n")
        for book in books:
            rel = posixpath.relpath(book_link(book), "catalog")
            desc = description(book / "README.md") if (book / "README.md").exists() else ""
            f.write(f"- [{book.name}]({rel})")
            if desc:
                f.write(f"\n  > {desc}")
            f.write("\n")
    return out_path, books


def main():
    os.chdir(DOCS)
    categories = sorted(
        [
            p
            for p in Path(".").iterdir()
            if p.is_dir() and keep(p) and p.name not in SKIP_DIRS
        ],
        key=lambda p: natural_key(p.name),
    )

    index_lines = [
        "# ccc 用 AI 寫的個人百科全書（2027）",
        "",
        "> 用 AI 寫的課程教材，未經人工校對，閱讀時請留意。",
        "",
        "**📖 [站內搜尋](search.md)**",
        "",
    ]

    with mkdocs_gen_files.open("SUMMARY.md", "w", encoding="utf-8") as nav_file:
        nav_file.write("- [首頁](index.md)\n")
        nav_file.write("- [搜尋](search.md)\n")
        for category in categories:
            catalog_path, books = write_catalog(category, category.name)
            nav_file.write(f"- [{category.name}]({catalog_path.as_posix()})\n")
            children = children_of(category)
            if not (category / "README.md").exists():
                write_generated_index(category, children)
            for child in children:
                if child.is_dir() and not (child / "README.md").exists():
                    write_generated_index(child, children_of(child))
                write_nav_item(nav_file, child, 1)
            index_lines.append(f"## [{category.name}]({catalog_path.as_posix()})（{len(books)} 本）")
            index_lines.append("")
            for book in books:
                desc = description(book / "README.md") if (book / "README.md").exists() else ""
                line = f"- [{book.name}]({book_link(book)})"
                if desc:
                    line += f" — {desc}"
                index_lines.append(line)
            index_lines.append("")

    with mkdocs_gen_files.open("index.md", "w", encoding="utf-8") as f:
        f.write("\n".join(index_lines).rstrip() + "\n")


main()
