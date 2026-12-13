#!/usr/bin/env python3
"""统一引擎门禁 — 新 DPEngine vs 旧识别器 逐段一致性对比

用法: python v3/engine/gate.py [--n 20000] [--seed 42] [--max-diff-rate 0.005]
样本: eval_set.csv 随机抽样 n 条, 三体系逐一对比 (text, seg_type) 序列。
判定: 每体系差异率 < --max-diff-rate 判 PASS (0 = 零差异), 退出码与打印同标准。
"""
import argparse
import csv
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def seg_sig(result):
    return [(s.text, s.seg_type.value) for s in result.segments]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--max-diff-rate", type=float, default=0.005,
                    help="每个体系允许的最大段差异率 (默认 0.005；0 表示要求零差异)")
    args = ap.parse_args()
    if not 0 <= args.max_diff_rate <= 1:
        ap.error("--max-diff-rate 必须在 [0, 1] 范围内")

    with open(os.path.join(BASE, "data", "eval_set.csv"), encoding="utf-8") as f:
        texts = [row["text"].strip() for row in csv.DictReader(f) if row["text"].strip()]
    if not texts:
        print("eval_set.csv 无有效文本", file=sys.stderr)
        sys.exit(2)
    random.seed(args.seed)
    texts = random.sample(texts, min(args.n, len(texts)))
    print(f"gate sample: {len(texts):,} texts")

    from v2.loc_builder import DictBuilder
    from v2.loc_recognizer import AddressRecognizer
    from v2.org_recognizer import OrgDPRecognizer
    from v2.poi_recognizer import PoiRecognizer
    from v3.engine.configs import build_loc_engine, build_org_engine, build_poi_engine

    pairs = []
    b = DictBuilder.load(os.path.join(BASE, "dicts"), "loc_v1.2.3")
    pairs.append(("loc", AddressRecognizer(b.dict_data), build_loc_engine()))
    pairs.append(("org", OrgDPRecognizer(os.path.join(BASE, "data"), version="v1.2.3"),
                  build_org_engine()))
    pairs.append(("poi", PoiRecognizer(os.path.join(BASE, "data"),
                                       dict_name="poi_v1.2.3.pkl"),
                  build_poi_engine()))

    total_bad = 0
    all_pass = True
    for name, legacy, new in pairs:
        bad = 0
        examples = []
        for t in texts:
            sig_old = seg_sig(legacy.recognize(t))
            sig_new = seg_sig(new.recognize(t))
            if sig_old != sig_new:
                bad += 1
                if len(examples) < 3:
                    examples.append((t, sig_old, sig_new))
        rate = bad / len(texts)
        passed = (rate < args.max_diff_rate) if args.max_diff_rate > 0 else (bad == 0)
        status = "PASS" if passed else "FAIL"
        print(f"[{status}] {name}: diff {bad}/{len(texts)} ({rate:.4%})")
        for t, so, sn in examples:
            print(f"  text: {t}")
            print(f"    old: {so}")
            print(f"    new: {sn}")
        total_bad += bad
        all_pass = all_pass and passed

    rule = ("zero diff" if args.max_diff_rate == 0
            else f"per-system diff rate < {args.max_diff_rate:.2%}")
    print(f"\n== GATE: {'PASS' if all_pass else 'FAIL'} "
          f"({rule}; total diff {total_bad}) ==")
    sys.exit(0 if all_pass else 1)


if __name__ == "__main__":
    main()
