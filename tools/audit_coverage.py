#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""词表覆盖率审计（独立版，随仓库分发）。

作用：把抓包里「会显示日文的文本」逐类与 pack.json 对照，找出**还没翻译**的条目。
     规则（类目清单、排除项）在 tools/audit-rules.json 里，随仓库同步，
     任何设备 pull 后都用同一套规则，不会因为换机器而漏查。

用法：
    python tools/audit_coverage.py --master <含 MasterData 的目录>
    python tools/audit_coverage.py --master <目录> --pack zh-CN/pack.json --json

    --master 指向的那层同时含 AdvScene/ 时，会顺带审计「剧情对话人名字」
    （AdvScene/**/*.book.json 里文本行的 Arg1 列；对照 names 词表）。

依赖：仅 Python 3.8+ 标准库。
"""
import argparse
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_RULES = os.path.join(HERE, "audit-rules.json")


def norm(s):
    """与插件 TextNormalizer 近似的归一化：去空白/零宽、统一换行。"""
    if not isinstance(s, str):
        return ""
    s = s.replace("\r\n", "\n").replace("\r", "\n")
    for ch in ("\u200b", "\u200c", "\u200d", "\ufeff"):
        s = s.replace(ch, "")
    return re.sub(r"[\s\u3000]+", "", s)


def load_pack(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def covered_set(pack):
    out = set()
    for e in (pack.get("names") or {}).get("entries") or []:
        if e.get("Ja"):
            out.add(norm(e["Ja"]))
    for e in (pack.get("profiles") or {}).get("entries") or []:
        for k in ("titleJa", "textJa"):
            if e.get(k):
                out.add(norm(e[k]))
    for e in (pack.get("extras") or {}).get("entries") or []:
        if e.get("ja") and str(e.get("zh") or "").strip():
            out.add(norm(e["ja"]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--master", required=True, help="含 MasterData 的目录")
    ap.add_argument("--pack", default=os.path.join(HERE, "..", "zh-CN", "pack.json"))
    ap.add_argument("--rules", default=DEFAULT_RULES)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    with open(a.rules, encoding="utf-8") as f:
        rules = json.load(f)
    pack = load_pack(a.pack)
    have = covered_set(pack)

    data_dir = os.path.join(a.master, "MasterData", "data")
    if not os.path.isdir(data_dir):
        data_dir = os.path.join(a.master, "data")
    if not os.path.isdir(data_dir):
        sys.exit("[FAIL] 找不到 data 目录，检查 --master 是否指向含 MasterData 的那层")

    skip_fields = set(rules.get("skipFieldNames") or [])
    skip_prefix = tuple(rules.get("skipPrefix") or ())
    ph = re.compile(rules.get("placeholderPattern") or r"$^")
    cats = rules.get("categories") or []

    results = []
    for c in cats:
        if c.get("source") == "advscene":
            continue  # 剧情对话人名字：不走 MasterData，见下方单独处理
        # 两种数据形态：
        #   1) data/xxx.json 里的 {records:[{field: ...}]}（可带 nested）
        #   2) 目录形态：message/*.json 每个文件是 {m_Name, m_value}（dir 键）
        if c.get("dir"):
            dir_path = os.path.join(a.master, "MasterData", c["dir"]) if os.path.isdir(
                os.path.join(a.master, "MasterData", c["dir"])) else os.path.join(a.master, c["dir"])
            if not os.path.isdir(dir_path):
                continue
            field = c["field"]
            vals, seen = [], set()
            for fp in sorted(glob.glob(os.path.join(dir_path, "*.json"))):
                try:
                    with open(fp, encoding="utf-8") as f:
                        d = json.load(f)
                except Exception:
                    continue
                v = d.get(field) if isinstance(d, dict) else None
                if not isinstance(v, str) or field in skip_fields:
                    continue
                v = v.strip()
                if not v or v.startswith(skip_prefix) or ph.search(v):
                    continue
                if not re.search(r"[ぁ-んァ-ヶ]", v):
                    continue
                if v in seen:
                    continue
                seen.add(v)
                vals.append(v)
            miss = [v for v in vals if norm(v) not in have]
            results.append({
                "category": c["label"], "file": c["dir"] + "/*.json", "field": field,
                "excluded": bool(c.get("excluded")),
                "total": len(vals), "covered": len(vals) - len(miss), "missing": len(miss),
                "samples": miss[:8],
            })
            continue

        path = os.path.join(data_dir, c["file"])
        if not os.path.exists(path):
            continue
        try:
            with open(path, encoding="utf-8") as f:
                recs = json.load(f).get("records") or []
        except Exception:
            continue
        field = c["field"]
        nested = c.get("nested")          # 可选：记录里再嵌一层或多层（如 Datas / Datas.TierRewardData）
        vals, seen = [], set()

        def iter_items(rec):
            """按 nested 路径（点号分隔）展开出待检查的对象列表。"""
            if not nested:
                return [rec]
            level = [rec]
            for seg in str(nested).split("."):
                nxt = []
                for obj in level:
                    if not isinstance(obj, dict):
                        continue
                    sub = obj.get(seg)
                    if isinstance(sub, list):
                        nxt.extend(x for x in sub if isinstance(x, dict))
                    elif isinstance(sub, dict):
                        nxt.append(sub)
                level = nxt
            return level

        for r in recs:
            if not isinstance(r, dict):
                continue
            for item in iter_items(r):
                v = item.get(field)
                if not isinstance(v, str) or field in skip_fields:
                    continue
                v = v.strip()
                if not v or v.startswith(skip_prefix) or ph.search(v):
                    continue
                if not re.search(r"[ぁ-んァ-ヶ]", v):
                    continue
                if v in seen:
                    continue
                seen.add(v)
                vals.append(v)
        miss = [v for v in vals if norm(v) not in have]
        results.append({
            "category": c["label"], "file": c["file"], "field": field,
            "excluded": bool(c.get("excluded")),
            "total": len(vals), "covered": len(vals) - len(miss), "missing": len(miss),
            "samples": miss[:8],
        })

    # 档案单独按 (groupId, level) 核
    prof_path = os.path.join(data_dir, "profile_description_data.json")
    if os.path.exists(prof_path):
        with open(prof_path, encoding="utf-8") as f:
            recs = json.load(f).get("records") or []
        prof = {(e.get("groupId"), e.get("level")) for e in (pack.get("profiles") or {}).get("entries") or []
                if str(e.get("titleZh") or "").strip() and str(e.get("textZh") or "").strip()}
        total = missn = 0
        samples = []
        for rec in recs:
            g = rec.get("id")
            for blk in rec.get("datas") or []:
                total += 1
                if (g, blk.get("level")) not in prof:
                    missn += 1
                    if len(samples) < 8:
                        samples.append("g%s lv%s %s" % (g, blk.get("level"), (blk.get("title") or "")[:30]))
        results.append({"category": "角色档案（标题+正文）", "file": "profile_description_data.json",
                        "field": "title/text", "excluded": False,
                        "total": total, "covered": total - missn, "missing": missn, "samples": samples})

    # ---- 剧情对话人名字（AdvScene 的 Arg1 列）----
    # 不在 MasterData 里：扫 AdvScene/**/*.book.json 里「文本行」（Command 空 + Text 非空）的 Arg1 列。
    # 对照的是 names 词表 —— 说话人名走名词表在 UI 层翻译，不写剧情包。
    adv_category = next((c for c in cats if c.get("source") == "advscene"), None)
    if adv_category is not None:
        for adv_root in (os.path.join(a.master, "AdvScene"),
                         os.path.join(a.master, "MasterData", "..", "AdvScene")):
            if os.path.isdir(adv_root):
                break
        else:
            adv_root = None
        if adv_root:
            vals, seen = [], set()
            for fp in glob.glob(os.path.join(adv_root, "**", "*.json"), recursive=True):
                try:
                    with open(fp, encoding="utf-8") as f:
                        d = json.load(f)
                except Exception:
                    continue
                if not isinstance(d, dict):
                    continue
                for g in (d.get("importGridList") or []):
                    rows = (g or {}).get("rows") or []
                    if not rows:
                        continue
                    hdr = rows[0].get("strings") or []
                    if "Arg1" not in hdr or "Text" not in hdr:
                        continue
                    i1 = hdr.index("Arg1")
                    it = hdr.index("Text")
                    ic = hdr.index("Command") if "Command" in hdr else -1
                    for r in rows[1:]:
                        s = r.get("strings") or []
                        a1 = (s[i1] if i1 < len(s) else "").strip()
                        tx = s[it] if it < len(s) else ""
                        cmd = s[ic] if (ic >= 0 and ic < len(s)) else ""
                        if cmd or not a1 or not tx:
                            continue
                        if a1 in seen or a1.startswith(skip_prefix) or ph.search(a1):
                            continue
                        if not re.search(r"[ぁ-んァ-ヶ]", a1):
                            continue
                        seen.add(a1)
                        vals.append(a1)
                pass
            miss = [v for v in vals if norm(v) not in have]
            results.append({
                "category": adv_category.get("label", "剧情对话人名字"),
                "file": "AdvScene", "field": "Arg1",
                "excluded": bool(adv_category.get("excluded")),
                "total": len(vals), "covered": len(vals) - len(miss), "missing": len(miss),
                "samples": miss[:8],
            })

    # ---- 未登记字段自检 ----
    # categories 只列「已知类目」。游戏更新若新增了表/字段，审计原来看不见 → 会漏译。
    # 这里扫一遍 data/*.json 的叶子字符串字段：含假名、但 (file, field) 不在 categories 里的，都报出来。
    known = set()
    known_dirs = set()
    for c in cats:
        if c.get("source") == "advscene":
            continue
        if c.get("dir"):
            known_dirs.add((c["dir"], c.get("field")))
        else:
            known.add((c.get("file"), c.get("field")))
    known.add(("profile_description_data.json", "title"))
    known.add(("profile_description_data.json", "text"))

    def collect_leaves(v, key, out):
        if isinstance(v, str):
            if re.search(r"[ぁ-んァ-ヶ]", v):
                out.setdefault(key, set()).add(v)
        elif isinstance(v, dict):
            for k2, v2 in v.items():
                collect_leaves(v2, k2, out)
        elif isinstance(v, list):
            for x in v:
                collect_leaves(x, key, out)

    unreg = 0
    master_dir = os.path.dirname(os.path.abspath(data_dir))
    for fp in sorted(glob.glob(os.path.join(master_dir, "**", "*.json"), recursive=True)):
        fn = os.path.basename(fp)
        pdir = os.path.basename(os.path.dirname(fp))
        try:
            with open(fp, encoding="utf-8") as f:
                dd = json.load(f)
        except Exception:
            continue
        recs = dd.get("records") if isinstance(dd, dict) else dd
        if not isinstance(recs, list):
            recs = [dd] if isinstance(dd, dict) else []
        if not recs:
            continue
        acc = {}
        for rr in recs[:3000]:
            if isinstance(rr, dict):
                collect_leaves(rr, None, acc)
        for fld, vals in acc.items():
            if (fn, fld) in known or (pdir, fld) in known_dirs:
                continue
            if fld in skip_fields:
                continue
            vals = sorted(v for v in vals if not v.startswith(skip_prefix) and not ph.search(v))
            if not vals:
                continue
            miss = [v for v in vals if norm(v) not in have]
            if not miss:
                continue
            unreg += 1
            results.append({
                "category": "未登记字段:" + str(fld),
                "file": fn, "field": fld,
                "excluded": False,
                "total": len(vals), "covered": len(vals) - len(miss), "missing": len(miss),
                "samples": miss[:8],
            })

    if a.json:
        print(json.dumps({"results": results}, ensure_ascii=False, indent=2))
        return 0

    print("%-24s %-30s %6s %6s %6s %7s" % ("类目", "表/字段", "总", "已覆盖", "缺", "覆盖率"))
    print("-" * 88)
    for r in sorted(results, key=lambda x: -x["missing"]):
        pct = r["covered"] / r["total"] * 100 if r["total"] else 100.0
        flag = ""
        if r["missing"] and not r["excluded"]:
            flag = "  <== 待补"
        elif r["missing"]:
            flag = "  (已排除)"
        print("%-24s %-30s %6d %6d %6d %6.1f%%%s"
              % (r["category"][:24], ("%s::%s" % (r["file"], r["field"]))[:30],
                 r["total"], r["covered"], r["missing"], pct, flag))

    todo = [r for r in results if r["missing"] and not r["excluded"]]
    print()
    if todo:
        print("=== 仍需补齐（%d 个类目） ===" % len(todo))
        for r in todo:
            print("\n[%s] 缺 %d" % (r["category"], r["missing"]))
            for s in r["samples"]:
                print("    ", repr(s[:80]))
    else:
        print("[OK] 所有需翻译类目均已覆盖（剩余缺口都在排除清单内）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
