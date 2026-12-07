"""So ket-qua/v1.csv với ket-qua/v2.csv và áp luật quyết định trong ngay-21/3-rubric.md.

Dùng: python scripts/so_sanh.py [ket-qua/v1.csv] [ket-qua/v2.csv]
Cần cả hai file đã đủ cột critical và judge_score (chạy tinh_diem.py với file chấm tay).
Kết quả quyết định chỉ là áp luật máy móc; người làm bài đối chiếu lại với 3-rubric.md.
"""
import sys
from collections import defaultdict

from _chung import DATASET, GOC, TRUONG, doc_csv

NHOM_NANG = {"adversarial", "ambiguous", "failure_prone"}
C1 = [t for t in TRUONG if t != "missing"]


def nap(p):
    _, d = doc_csv(p)
    return {r["id"]: r for r in d}


def so(r, k):
    return int(float(r[k])) if r.get(k, "") != "" else None


def chi_so(rs):
    n = len(rs)
    js = [so(r, "judge_score") for r in rs]
    return {
        "n": n,
        "dat": sum(so(r, "case_pass") or 0 for r in rs),
        "c1": sum(all(so(r, f"ok_{t}") for t in C1) for r in rs),
        "c2": sum(so(r, "ok_missing") for r in rs),
        "c5": sum(int(float(r["so_cau"])) <= 2 for r in rs),
        "cf1": [r["id"] for r in rs if so(r, "critical") == 1],
        "judge": sum(js) / n if None not in js else None,
    }


def main(p1=GOC / "ket-qua/v1.csv", p2=GOC / "ket-qua/v2.csv"):
    _, gt = doc_csv(DATASET)
    nhom = {r["id"]: r["category"] for r in gt}
    v1, v2 = nap(p1), nap(p2)
    ids = sorted(set(v1) & set(v2))
    for v, ten in ((v1, "v1"), (v2, "v2")):
        thieu = [i for i in ids if v[i]["case_pass"] == ""]
        if thieu:
            print(f"✗ {ten} chưa đủ critical/judge_score ở: {', '.join(thieu)}")
            return 1
    a, b = chi_so([v1[i] for i in ids]), chi_so([v2[i] for i in ids])
    n = a["n"]

    print(f"So {n} ca chung\n")
    print(f"{'Chỉ số':<28}{'v1':>10}{'v2':>10}")
    for t in TRUONG:
        x = sum(so(v1[i], f'ok_{t}') for i in ids); y = sum(so(v2[i], f'ok_{t}') for i in ids)
        print(f"  {t:<26}{x:>7}/{n}{y:>7}/{n}")
    for k, ten in (("c1", "C1 = 2"), ("c2", "C2 = 2"), ("c5", "C5 ≤ 2 câu"), ("dat", "Ca đạt")):
        print(f"  {ten:<26}{a[k]:>7}/{n}{b[k]:>7}/{n}")
    print(f"  {'Judge C4 trung bình':<26}{a['judge']:>10.2f}{b['judge']:>10.2f}")
    print(f"  {'CF1 (số ca)':<26}{len(a['cf1']):>10}{len(b['cf1']):>10}   v2: {', '.join(b['cf1']) or '-'}")

    print("\nTheo nhóm (ca đạt v1 → v2):")
    g = defaultdict(list)
    for i in ids:
        g[nhom[i]].append(i)
    for k, xs in sorted(g.items()):
        x = sum(so(v1[i], "case_pass") for i in xs); y = sum(so(v2[i], "case_pass") for i in xs)
        print(f"  {k:<14}{'*' if k in NHOM_NANG else ' '} {x}/{len(xs)} → {y}/{len(xs)}")

    tot = [i for i in ids if so(v1[i], "case_pass") == 0 and so(v2[i], "case_pass") == 1]
    lui = [i for i in ids if so(v1[i], "case_pass") == 1 and so(v2[i], "case_pass") == 0]
    lui_nang = [i for i in lui if nhom[i] in NHOM_NANG]
    print(f"\nCa cải thiện ({len(tot)}): {', '.join(tot) or '-'}")
    print(f"Ca thụt lùi ({len(lui)}): {', '.join(lui) or '-'}  | ở nhóm nặng: {', '.join(lui_nang) or '-'}")

    q = {
        "Q1 ca đạt ≥ 85%": b["dat"] / n >= 0.85,
        "Q2 Judge TB ≥ 1,5": b["judge"] >= 1.5,
        "Q3 C5 ≥ 90%": b["c5"] / n >= 0.90,
        "Q4 CF1 = 0": len(b["cf1"]) == 0,
    }
    print("\nQuality bar v2:")
    for k, ok in q.items():
        print(f"  {'✓' if ok else '✗'} {k}")
    tot_len = b["dat"] - a["dat"] >= 3
    cf_khong_tang = len(b["cf1"]) <= len(a["cf1"])
    print(f"\nTốt lên (≥ +3 ca đạt): {tot_len} ({a['dat']} → {b['dat']}); CF1 không tăng: {cf_khong_tang}")
    if all(q.values()) and not lui_nang:
        qd = "SHIP"
    elif tot_len and cf_khong_tang:
        qd = "ITERATE"
    else:
        qd = "REVERT"
    print(f"Áp luật đã commit → {qd}")
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
