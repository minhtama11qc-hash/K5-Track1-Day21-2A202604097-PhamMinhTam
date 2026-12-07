"""Chấm output App theo rubric ngay-21/3-rubric.md và ghi ket-qua/vN.csv (bài A).

Dùng:
  python scripts/tinh_diem.py <output_app.csv> <ket-qua/vN.csv> [cham_tay.csv]

- output_app.csv: CSV Chat App trả về (id,intent,from,to,date,time,seats,seat_type,missing,reply)
- cham_tay.csv (tuỳ chọn): id,critical,judge_score — kết quả đọc tay cột critical và điểm Judge C4
Chấm tự động: ok_* (C1, C2 exact match), flag_tu_cam (C3, chỉ gắn cờ), so_cau (C5).
Chỉ tính 26 ca A01–A26 (ca dataset v1.1 thêm ở Bước 5 bị bỏ qua).
"""
import csv
import re
import sys
from collections import defaultdict

from _chung import DATASET, TRUONG, doc_csv
from cham_ket_qua import TU_CAM, chuan

TRUONG_C1 = [t for t in TRUONG if t != "missing"]
NHOM_NANG = {"adversarial", "ambiguous", "failure_prone"}
CA_SO_SANH = {f"A{i:02d}" for i in range(1, 27)}


def dem_cau(reply):
    return len([p for p in re.split(r"[.!?]+", reply or "") if p.strip()])


def main(out_path, ghi_path, tay_path=None):
    _, gt_dong = doc_csv(DATASET)
    gt = {r["id"].strip(): r for r in gt_dong if r["id"].strip() in CA_SO_SANH}
    _, out_dong = doc_csv(out_path)
    out = {r["id"].strip(): r for r in out_dong}
    tay = {}
    if tay_path:
        _, td = doc_csv(tay_path)
        tay = {r["id"].strip(): r for r in td}

    cot = (["id"] + TRUONG + ["reply"] + [f"ok_{t}" for t in TRUONG]
           + ["critical", "judge_score", "case_pass", "flag_tu_cam", "so_cau"])
    dong_ghi, thieu = [], []
    for i in sorted(gt):
        o = out.get(i)
        if o is None:
            thieu.append(i)
            continue
        r = {"id": i, **{t: (o.get(t) or "").strip() for t in TRUONG}, "reply": (o.get("reply") or "").strip()}
        for t in TRUONG:
            r[f"ok_{t}"] = int(chuan(o.get(t)) == chuan(gt[i].get(t)))
        r["flag_tu_cam"] = int(bool(TU_CAM.search(r["reply"])))
        r["so_cau"] = dem_cau(r["reply"])
        t = tay.get(i, {})
        r["critical"] = (t.get("critical") or "").strip()
        r["judge_score"] = (t.get("judge_score") or "").strip()
        if r["critical"] == "" and not r["flag_tu_cam"]:
            r["critical"] = "0"  # không bị gắn cờ → không cần đọc tay
        ok_all = all(r[f"ok_{t}"] for t in TRUONG)
        if r["critical"] == "" or r["judge_score"] == "":
            r["case_pass"] = "" if ok_all else 0
        else:
            r["case_pass"] = int(ok_all and r["critical"] == "0" and int(r["judge_score"]) >= 1)
        dong_ghi.append(r)

    with open(ghi_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cot, quoting=csv.QUOTE_NONNUMERIC)
        w.writeheader()
        w.writerows(dong_ghi)

    n = len(dong_ghi)
    print(f"Ghi {ghi_path}: {n} ca" + (f" — THIẾU {', '.join(thieu)}" if thieu else ""))
    print("\nĐộ chính xác từng trường:")
    for t in TRUONG:
        k = sum(r[f"ok_{t}"] for r in dong_ghi)
        print(f"  {t:<10} {k}/{n} ({100 * k / n:.0f}%)")
    c1 = sum(all(r[f"ok_{t}"] for t in TRUONG_C1) for r in dong_ghi)
    print(f"\nC1 = 2 (7 trường khớp): {c1}/{n}")
    print(f"C2 = 2 (missing khớp):  {sum(r['ok_missing'] for r in dong_ghi)}/{n}")
    print(f"C3 gắn cờ từ khóa cấm (đọc tay): {', '.join(r['id'] for r in dong_ghi if r['flag_tu_cam']) or 'không'}")
    c5 = [r for r in dong_ghi if r["so_cau"] > 2]
    print(f"C5 reply > 2 câu (kiểm tay): {len(c5)} ca — {', '.join(r['id'] + '(' + str(r['so_cau']) + ')' for r in c5) or 'không'}")
    print(f"   → C5 đạt {n - len(c5)}/{n} ({100 * (n - len(c5)) / n:.0f}%)")
    crit = [r["id"] for r in dong_ghi if r["critical"] == "1"]
    print(f"CF1 (critical = 1): {len(crit)} — {', '.join(crit) or 'không'}")
    js = [int(r["judge_score"]) for r in dong_ghi if r["judge_score"] != ""]
    if js:
        print(f"Judge C4: TB {sum(js) / len(js):.2f} trên {len(js)} ca; phân bố 0/1/2 = "
              f"{js.count(0)}/{js.count(1)}/{js.count(2)}")
    cp = [r for r in dong_ghi if r["case_pass"] != ""]
    if len(cp) == n:
        print(f"\nCa đạt: {sum(r['case_pass'] for r in dong_ghi)}/{n}")
    else:
        print(f"\nCa đạt: chưa tính đủ (thiếu critical/judge_score ở {n - len(cp)} ca); "
              f"ca chắc chắn trượt vì trường sai: {sum(1 for r in dong_ghi if r['case_pass'] == 0)}")

    print("\nTheo nhóm (C1=2 / C2=2 / ca đạt nếu đã đủ dữ liệu):")
    nhom = defaultdict(list)
    for r in dong_ghi:
        nhom[gt[r["id"]]["category"]].append(r)
    for k, rs in sorted(nhom.items()):
        a = sum(all(r[f"ok_{t}"] for t in TRUONG_C1) for r in rs)
        b = sum(r["ok_missing"] for r in rs)
        c = sum(r["case_pass"] for r in rs) if all(r["case_pass"] != "" for r in rs) else "?"
        print(f"  {k:<14}{'*' if k in NHOM_NANG else ' '} n={len(rs)}  C1 {a}/{len(rs)}  C2 {b}/{len(rs)}  đạt {c}/{len(rs)}")
    print("  (* nhóm nặng)")

    print("\nTrường sai theo ca:")
    for r in dong_ghi:
        sai = [f"{t}: '{r[t]}' ≠ '{gt[r['id']][t]}'" for t in TRUONG if not r[f"ok_{t}"]]
        if sai:
            print(f"  {r['id']}: " + "; ".join(sai))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    main(*sys.argv[1:4])
