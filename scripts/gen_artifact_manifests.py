#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gen_artifact_manifests.py — dicts / models 产物清单生成与校验（DAT-11 / GIT-04）

背景
    `dicts/*.pkl`（42 个，约 402MB）与 `models/*.pkl`（5 个，约 56.5MB）已入库但仓库没有
    artifact-manifest / SHA256SUMS（W1 派发单 P1 X-7）。本脚本只做**非破坏部分**：
    登记每个已跟踪产物的 sha256 / 大小 / 版本 / 来源 / 生成命令，并写出校验清单。
    不移动、不删除、不改写任何 pkl；外置与历史清理属 GIT-06 业主批准范围。

用法
    python3 scripts/gen_artifact_manifests.py            # dry-run：只打印统计，不写文件
    python3 scripts/gen_artifact_manifests.py --write    # 写清单 + 给 models/manifest_*.json 补 DAT-11 字段
    python3 scripts/gen_artifact_manifests.py --check    # 只校验现有清单与文件是否一致（退出码 0/1）

产物
    dicts/MANIFEST.json      逐文件 manifest（schema/sha256/bytes/version/source/generator/retention）
    dicts/SHA256SUMS         `<sha256>  <path>`，可用 `shasum -a 256 -c dicts/SHA256SUMS` 校验
    models/SHA256SUMS        同上（5 个 pkl）
    models/manifest_*.json   原地补充 DAT-11 必填字段（source/sha256/size_bytes/generator/schema_version/
                             artifact_version/rows/retention_cut），不改动原有训练血缘与指标字段

说明
    · 历史产物生成时未记录 `git_dirty`，清单如实写 `null` 并在 provenance_note 说明，不伪造。
    · 字段口径以 yiAgent `docs/10-数据与同步.md` DAT-11 为准；代码版本 vs 产物版本双轨见 VER-18。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
from core.config import SYSTEM_VERSION as CONFIG_SYSTEM_VERSION  # noqa: E402
from core.config import VERSION as CONFIG_DICT_VERSION  # noqa: E402

DICT_DIR = BASE / "dicts"
MODEL_DIR = BASE / "models"
MANIFEST_SCHEMA = "1.0"
MANIFEST_DATE = "2026-12-11"
SCRIPT_VERSION = "1.0.0"

DICT_RE = re.compile(r"^(loc|org|poi|brand)_v(\d+\.\d+\.\d+)\.pkl$")
PRUNE_RE = re.compile(r"^(loc|poi|bare)_prune_v([\d.]+)(?:_applied)?\.json$")

ROLE_BY_VERSION = {
    "v1.6.0": ("historical-rejected", "v1.6 自举实验未过门禁，证伪留档"),
    "v1.2.x": ("v2-baseline", "v2 冻结 baseline 与 legacy 测试锚定，保留"),
    "v1.1.x": ("fallback", "兜底词典，不可删除（AGENTS 红线 #1）"),
}

GEN_COMMANDS = {
    "loc": (
        "python3 tools/loc_build_v140.py && python3 tools/merge_gaode_roads.py "
        "&& python3 tools/clean_loc_villages.py（版本号复用，见 docs/architecture.md §2.2 第 4 步）"
    ),
    "org": (
        "DICT_VERSION={v} python3 tools/org_aggregate.py && "
        "python3 tools/patch_v141.py --src-v {v} --dst-v {v} && "
        "python3 tools/patch_v142.py --src-v {v} --dst-v {v}"
    ),
    "poi": (
        "DICT_VERSION={v} python3 tools/poi_aggregate.py && "
        "python3 v3/poi_prune.py --dict poi_{v}.pkl --out dicts/poi_prune_{v}.json --chunks 4 && "
        "python3 tools/patch_v141.py --src-v {v} --dst-v {v} && "
        "python3 tools/patch_v142.py --src-v {v} --dst-v {v}"
    ),
    "brand": (
        "python3 -c \"from v3.brand_model import BrandModel; m=BrandModel('dicts', version='{v}'); "
        "m.train_from_d2_csv('dicts/iter_{v}/org_d2_freqs_{v}.csv', min_freq=3, min_bigram_count=10); m.save()\""
    ),
}

MODELS = [
    # (manifest 文件名, pkl 文件名, 产物版本, 说明)
    ("manifest_v3.json", "clf_v3.pkl", None, "现役基线（seed42，held-out calib）"),
    ("manifest_v3_baseline_v39.json", "clf_v3_baseline_v39.pkl", "v3.9-v1.5.0", "v3.9 旧基线归档"),
    ("manifest_v3_baseline_v42.json", "clf_v3_baseline_v42.pkl", "v4.0-labelfix-v1.5.0", "v4.0 标签治理基线归档"),
    ("manifest_v3_baseline_v420.json", "clf_v3_baseline_v420.pkl", "v4.2.0-clean", "v4.2.0 分组切分 clean 基线归档"),
    ("manifest_v3_compact.json", "clf_v3_compact.pkl", "v3.4-compact", "备选小模型（150 树），非现役"),
]


def sh(cmd: list[str]) -> str:
    try:
        out = subprocess.run(cmd, cwd=BASE, capture_output=True, text=True, timeout=120)
        return out.stdout if out.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


META_FILES = {"dicts/MANIFEST.json", "dicts/SHA256SUMS"}


def tracked(rel_dir: str) -> list[str]:
    """git 已跟踪文件（排除本脚本自己生成的清单文件，避免自引用）。"""
    out = sh(["git", "ls-files", "-z", rel_dir])
    return sorted(p for p in out.split("\0") if p and p not in META_FILES)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def dict_version_status(version: str) -> tuple[str, str]:
    current = CONFIG_DICT_VERSION
    if version == current:
        return ("current", f"现役词典（core.config.VERSION={CONFIG_DICT_VERSION}）")
    if version == "v1.6.0":
        return ROLE_BY_VERSION["v1.6.0"]
    if version.startswith("v1.2."):
        return ROLE_BY_VERSION["v1.2.x"]
    if version.startswith("v1.1."):
        return ROLE_BY_VERSION["v1.1.x"]
    return ("historical",
            f"历史版本（已被 {CONFIG_DICT_VERSION} 取代，保留作对比/留档）")


def dict_entry(rel: str) -> dict:
    path = BASE / rel
    name = path.name
    entry = {
        "path": rel,
        "bytes": path.stat().st_size,
        "sha256": sha256_file(path),
        "retention_cut": "永久保留（词典历史版本不删除；v1.1.x 兜底、v1.2.x v2 baseline 为红线）",
    }
    m = DICT_RE.match(name)
    if m:
        kind, version = m.group(1), "v" + m.group(2)
        status, status_note = dict_version_status(version)
        entry.update({
            "kind": kind,
            "version": version,
            "status": status,
            "status_note": status_note,
            "source": f"v3 词典自举链（{kind}，{version}）；语料/统计中间产物见 docs/architecture.md §2.2",
            "generator": GEN_COMMANDS[kind].format(v=version),
        })
        return entry
    if name == "d4_category_map.pkl":
        entry.update({
            "kind": "aux",
            "version": "v1.5.0-runtime",
            "status": "current-aux",
            "status_note": "运行时特征表（高德 d4 类别标注）",
            "source": "高德 POI 语料单遍扫描（scripts/build_gaode_index.py）",
            "generator": "python3 scripts/build_gaode_index.py",
        })
        return entry
    if PRUNE_RE.match(name):
        entry.update({
            "kind": "evidence",
            "version": "v" + PRUNE_RE.match(name).group(2),
            "status": "evidence",
            "status_note": "剪枝/补丁证据（可读 JSON），供审计与回滚",
            "source": "词典链剪枝/补丁步骤产物",
            "generator": "见 docs/architecture.md §2.2（poi_prune / bare_prune / patch_v14x）",
        })
        return entry
    entry.update({
        "kind": "evidence",
        "version": "v1.4.1",
        "status": "evidence",
        "status_note": "patch 日志（可读 JSON）",
        "source": "tools/patch_v141.py 日志",
        "generator": "python3 tools/patch_v141.py --src-v v1.4.1 --dst-v v1.4.1",
    })
    return entry


def local_untracked() -> list[dict]:
    """登记 dicts/ 下未跟踪的本机中间产物（可再生的不逐文件算哈希）。"""
    tracked_set = set(tracked("dicts"))
    groups: dict[str, dict] = {}
    untracked: list[Path] = []
    for root, _dirs, files in os.walk(DICT_DIR):
        for f in files:
            p = Path(root) / f
            rel = p.relative_to(BASE).as_posix()
            if rel not in tracked_set and rel not in META_FILES:
                untracked.append(p)
    for p in sorted(untracked):
        rel = p.relative_to(BASE).as_posix()
        g = Path(rel).parts[1] if len(Path(rel).parts) > 2 else Path(rel).name
        item = groups.setdefault(g, {"path": f"dicts/{g}", "files": 0, "bytes": 0})
        item["files"] += 1
        try:
            item["bytes"] += p.stat().st_size
        except OSError:
            pass
    out = []
    for g in sorted(groups.values(), key=lambda x: -x["bytes"]):
        out.append({
            **g,
            "note": "gitignored 本机中间产物，可再生，不入库、不参与哈希校验（GIT-04 外置范围外）",
        })
    return out


def build_dict_manifest(files: list[dict], sums_sha256: str) -> dict:
    rels = [f["path"] for f in files]
    pkl = [f for f in files if f["path"].endswith(".pkl")]
    return {
        "schema_version": MANIFEST_SCHEMA,
        "dataset": "dict_ner-dicts",
        "version": CONFIG_DICT_VERSION.lstrip("v"),
        "generated_at": MANIFEST_DATE,
        "hash_algorithm": "sha256",
        "sha256": sums_sha256,
        "sha256_semantics": "dicts/SHA256SUMS 文件内容的 sha256（清单整体摘要，随文件内容变动）",
        "count": len(files),
        "size": sum(f["bytes"] for f in files),
        "source": "词典构建链：stats 重切 → aggregate → prune/patch 固化 → 四词典统一版本（docs/architecture.md §2.2）",
        "generator": {
            "command": "python3 scripts/gen_artifact_manifests.py --write",
            "script": "scripts/gen_artifact_manifests.py",
            "version": SCRIPT_VERSION,
            "git_dirty": None,
            "provenance_note": "历史产物生成时未记录 git_dirty/commit；清单按当前文件计算哈希，不追认生成时状态",
        },
        "retention_cut": "永久保留（v1.5.0 现役 + v1.2.x v2 baseline + v1.1.x 兜底 + 历史版本留档；不自动清理）",
        "counts": {
            "tracked_files": len(files),
            "pkl_files": len(pkl),
            "evidence_files": len(files) - len(pkl),
            "bytes": sum(f["bytes"] for f in files),
        },
        "policy": {
            "git_tracking": "51 个文件当前已入库（GIT-04 存量）；外置/历史清理需 GIT-06 业主书面批准，未批准前不 git rm --cached、不移动、不删除",
            "version_rule": "任一词典变更 → loc/org/poi/brand 四词典版本号同升（AGENTS 红线 #3）",
            "single_file_limit": "单文件 >50MB 禁止入库、>10MB 需说明（GIT-02）；当前最大 loc pkl 30.6MB，属存量告警",
        },
        "files": files,
        "local_untracked": local_untracked(),
        "verification": {
            "hash_check": "shasum -a 256 -c dicts/SHA256SUMS",
            "manifest_check": "python3 scripts/gen_artifact_manifests.py --check",
        },
    }


def model_source(manifest: dict) -> str:
    parts = [manifest.get("train_path") or "unknown"]
    if manifest.get("calib_path"):
        parts.append(manifest["calib_path"])
    if manifest.get("train_md5"):
        parts.append(f"train_md5={manifest['train_md5']}")
    if manifest.get("calib_md5"):
        parts.append(f"calib_md5={manifest['calib_md5']}")
    return " + ".join(parts)


def model_generator(manifest: dict) -> dict:
    train = manifest.get("train_path") or "output/v3_feat/final_train7.csv"
    cmd = f"python3 v3/train.py --train {train}"
    if manifest.get("calib_path"):
        cmd += f" --calib-set {manifest['calib_path']}"
    seed = (manifest.get("params") or {}).get("random_state")
    if seed is not None:
        cmd += f" --random-state {seed}"
    return {
        "command": cmd,
        "script": "v3/train.py",
        "git_dirty": None,
        "provenance_note": "历史训练未记录 git_dirty；命令按 manifest 的 train/calib/params 重建，参数以 manifest.params 为准",
    }


def enrich_model_manifests(write: bool) -> list[dict]:
    out = []
    for manifest_name, pkl_name, artifact_version, note in MODELS:
        mpath, ppath = MODEL_DIR / manifest_name, MODEL_DIR / pkl_name
        if not mpath.exists() or not ppath.exists():
            print(f"[跳过] 缺文件：{manifest_name} 或 {pkl_name}", file=sys.stderr)
            continue
        manifest = json.loads(mpath.read_text(encoding="utf-8"))
        # 优先保留已登记的产物版本；重训后 train.py 会重写 manifest（不含该字段），
        # 此时才回退到当前系统版本，避免“只升代码不重训”把旧模型误标成新版本。
        artifact_version = (artifact_version or manifest.get("artifact_version")
                            or CONFIG_SYSTEM_VERSION)
        digest = sha256_file(ppath)
        manifest.update({
            "schema_version": MANIFEST_SCHEMA,
            "artifact_version": artifact_version,
            "artifact_path": f"models/{pkl_name}",
            "artifact_note": note,
            "sha256": digest,
            "size_bytes": ppath.stat().st_size,
            "source": model_source(manifest),
            "generator": model_generator(manifest),
            "rows": manifest.get("n_train"),
            "rows_semantics": "训练样本行数（n_train）",
            "parent": None,
            "parent_note": "无派生父产物；数据血缘见 source 与 train/calib 路径",
            "retention_cut": "永久保留（发布基线/证伪留档；实验模型 models/exp_* 不入库）",
        })
        out.append({"manifest": manifest_name, "path": f"models/{pkl_name}", "sha256": digest,
                    "bytes": ppath.stat().st_size, "version": artifact_version})
        if write:
            mpath.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


def sums_body(paths: list[str]) -> str:
    return "\n".join(f"{sha256_file(BASE / p)}  {p}" for p in paths) + "\n"


def write_sums(body: str, out_path: Path, write: bool) -> None:
    if write:
        out_path.write_text(body, encoding="utf-8")
    print(f"{'写入' if write else '将写入'} {out_path.relative_to(BASE)}（{body.count(chr(10))} 行）")


def verify(check_dicts: bool = True, check_models: bool = True) -> list[str]:
    """返回错误列表；空 = 通过。"""
    errors: list[str] = []
    if check_dicts:
        sums = DICT_DIR / "SHA256SUMS"
        manifest = DICT_DIR / "MANIFEST.json"
        if not sums.exists() or not manifest.exists():
            errors.append("缺 dicts/SHA256SUMS 或 dicts/MANIFEST.json（先跑 --write）")
        else:
            listed: dict[str, str] = {}
            for line in sums.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                digest, _, rel = line.partition("  ")
                listed[rel] = digest
            tracked_dicts = tracked("dicts")
            if set(listed) != set(tracked_dicts):
                missing = sorted(set(tracked_dicts) - set(listed))
                extra = sorted(set(listed) - set(tracked_dicts))
                if missing:
                    errors.append(f"dicts/SHA256SUMS 缺 {len(missing)} 个文件：{missing[:3]}")
                if extra:
                    errors.append(f"dicts/SHA256SUMS 多 {len(extra)} 个文件：{extra[:3]}")
            for rel, digest in listed.items():
                p = BASE / rel
                if not p.is_file():
                    errors.append(f"清单文件不存在：{rel}")
                elif sha256_file(p) != digest:
                    errors.append(f"sha256 不符：{rel}")
            data = json.loads(manifest.read_text(encoding="utf-8"))
            mfiles = {f["path"]: f for f in data.get("files", [])}
            if set(mfiles) != set(listed):
                errors.append("dicts/MANIFEST.json 的 files 与 SHA256SUMS 集合不一致")
            for rel, f in mfiles.items():
                if sha256_file(BASE / rel) != f["sha256"]:
                    errors.append(f"MANIFEST sha256 不符：{rel}")
                if (BASE / rel).stat().st_size != f["bytes"]:
                    errors.append(f"MANIFEST bytes 不符：{rel}")
            # DAT-11 必填字段
            for key in ("schema_version", "source", "generator", "version", "retention_cut",
                        "sha256", "count", "size"):
                if data.get(key) in (None, "", 0):
                    errors.append(f"dicts/MANIFEST.json 缺 DAT-11 字段：{key}")
            want_version = CONFIG_DICT_VERSION.lstrip("v")
            if data.get("version") != want_version:
                errors.append(
                    f"dicts/MANIFEST.json version={data.get('version')!r} 与 "
                    f"core.config.VERSION={CONFIG_DICT_VERSION} 不一致（先跑 --write）")
            if (DICT_DIR / "SHA256SUMS").exists():
                body_sha = hashlib.sha256((DICT_DIR / "SHA256SUMS").read_bytes()).hexdigest()
                if data.get("sha256") != body_sha:
                    errors.append("dicts/MANIFEST.json 顶层 sha256 与 dicts/SHA256SUMS 内容不一致")
            if data.get("count") != len(tracked("dicts")):
                errors.append("dicts/MANIFEST.json count 与已跟踪文件数不一致")
    if check_models:
        sums = MODEL_DIR / "SHA256SUMS"
        if not sums.exists():
            errors.append("缺 models/SHA256SUMS（先跑 --write）")
        else:
            listed = {}
            for line in sums.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                digest, _, rel = line.partition("  ")
                listed[rel] = digest
            expected = {f"models/{pkl}" for _m, pkl, _v, _n in MODELS}
            if set(listed) != expected:
                errors.append(f"models/SHA256SUMS 集合不符：期望 {sorted(expected)}")
            tracked_pkl = {p for p in tracked("models") if p.endswith(".pkl")}
            if tracked_pkl != expected:
                missing = sorted(tracked_pkl - expected)
                extra = sorted(expected - tracked_pkl)
                if missing:
                    errors.append(f"models/ 有已跟踪但未登记 pkl：{missing[:3]}")
                if extra:
                    errors.append(f"models/ 清单中的 pkl 未入库：{extra[:3]}")
            for rel, digest in listed.items():
                p = BASE / rel
                if not p.is_file():
                    errors.append(f"清单文件不存在：{rel}")
                elif sha256_file(p) != digest:
                    errors.append(f"sha256 不符：{rel}")
        for manifest_name, pkl_name, _version, _note in MODELS:
            mpath, ppath = MODEL_DIR / manifest_name, MODEL_DIR / pkl_name
            if not mpath.exists():
                errors.append(f"缺模型 manifest：{manifest_name}")
                continue
            data = json.loads(mpath.read_text(encoding="utf-8"))
            for key in ("source", "sha256", "generator", "schema_version", "size_bytes", "retention_cut"):
                if data.get(key) in (None, "", 0):
                    errors.append(f"{manifest_name} 缺 DAT-11 字段：{key}")
            if data.get("sha256") != sha256_file(ppath):
                errors.append(f"{manifest_name} 的 sha256 与 {pkl_name} 不一致")
            if data.get("size_bytes") != ppath.stat().st_size:
                errors.append(f"{manifest_name} 的 size_bytes 与 {pkl_name} 不一致")
    return errors


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="gen_artifact_manifests.py",
        description="dicts/models 产物清单生成与校验（DAT-11；默认 dry-run）",
        epilog="退出码：0 成功/校验通过；1 校验失败；2 参数错误。")
    ap.add_argument("--write", action="store_true", help="写 dicts/MANIFEST.json、两家 SHA256SUMS，并补模型 manifest 字段")
    ap.add_argument("--check", action="store_true", help="只校验，不写文件；不一致退出 1")
    args = ap.parse_args(argv)
    if args.write and args.check:
        print("[参数错误] --write 与 --check 不能同时使用", file=sys.stderr)
        return 2

    if args.check:
        errors = verify()
        if errors:
            print(f"❌ 产物清单校验失败（{len(errors)} 项）")
            for e in errors[:20]:
                print(f"  - {e}")
            return 1
        dicts_n = len(tracked("dicts"))
        print(f"✅ SUMMARY: dicts {dicts_n} files + models {len(MODELS)} pkl 清单一致，sha256 全部匹配")
        return 0

    rels = tracked("dicts")
    files = [dict_entry(rel) for rel in rels]
    dict_sums = sums_body(rels)
    manifest = build_dict_manifest(files, hashlib.sha256(dict_sums.encode("utf-8")).hexdigest())
    model_rows = enrich_model_manifests(write=args.write)
    if args.write:
        (DICT_DIR / "MANIFEST.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{'写入' if args.write else '将写入'} dicts/MANIFEST.json（{manifest['counts']['tracked_files']} 个文件，"
          f"{manifest['counts']['bytes'] / 1048576:.1f} MB）")
    write_sums(dict_sums, DICT_DIR / "SHA256SUMS", args.write)
    write_sums(sums_body([f"models/{p}" for _m, p, _v, _n in MODELS]), MODEL_DIR / "SHA256SUMS", args.write)
    print(f"{'写入' if args.write else '将补充'} models/manifest_*.json × {len(model_rows)}（DAT-11 字段）")
    if not args.write:
        print("（dry-run：未写任何文件；加 --write 落盘）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
