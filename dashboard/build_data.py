# -*- coding: utf-8 -*-
"""
中選會 2000–2024 選舉資料 ETL 與地圖 SVG 生成腳本
產出：
1. F:\code\elec\dashboard\election_data.json — 經總票數驗算之 2000–2024 縣市與 2016–2024 區域立委 73 選區完整資料
2. F:\code\elec\dashboard\taiwan_map_paths.json — 由 counties-10t.json 轉換與簡化之 22 縣市 SVG 路徑（含澎湖、金門、連江外島圖框）
"""
import csv
import json
import math
import os
from collections import defaultdict

BASE_DIR = r"F:\code\elec"
OUT_DIR = r"F:\code\elec\dashboard"

# 統一 22 縣市標準代碼與名稱（對齊 2016-2024 中選會新碼與 taiwan-atlas）
CANONICAL_COUNTIES = [
    ("63000", "臺北市", "北部"),
    ("65000", "新北市", "北部"),
    ("10017", "基隆市", "北部"),
    ("68000", "桃園市", "北部"),
    ("10018", "新竹市", "北部"),
    ("10004", "新竹縣", "北部"),
    ("10002", "宜蘭縣", "北部"),
    ("10005", "苗栗縣", "中部"),
    ("66000", "臺中市", "中部"),
    ("10007", "彰化縣", "中部"),
    ("10008", "南投縣", "中部"),
    ("10009", "雲林縣", "中部"),
    ("10020", "嘉義市", "南部"),
    ("10010", "嘉義縣", "南部"),
    ("67000", "臺南市", "南部"),
    ("64000", "高雄市", "南部"),
    ("10013", "屏東縣", "南部"),
    ("10015", "花蓮縣", "東部"),
    ("10014", "臺東縣", "東部"),
    ("10016", "澎湖縣", "離島"),
    ("09020", "金門縣", "離島"),
    ("09007", "連江縣", "離島"),
]

NAME_TO_CODE = {name: code for code, name, _ in CANONICAL_COUNTIES}
CODE_TO_NAME = {code: name for code, name, _ in CANONICAL_COUNTIES}
CODE_TO_REGION = {code: region for code, _, region in CANONICAL_COUNTIES}

# 2000–2008 舊行政區名稱對應至現行 22 縣市（升格合併）
OLD_NAME_TO_CANONICAL = {
    "臺北市": "63000",
    "新北市": "65000",
    "臺北縣": "65000",
    "基隆市": "10017",
    "桃園市": "68000",
    "桃園縣": "68000",
    "新竹市": "10018",
    "新竹縣": "10004",
    "宜蘭縣": "10002",
    "苗栗縣": "10005",
    "臺中市": "66000",
    "臺中縣": "66000",
    "彰化縣": "10007",
    "南投縣": "10008",
    "雲林縣": "10009",
    "嘉義市": "10020",
    "嘉義縣": "10010",
    "臺南市": "67000",
    "臺南縣": "67000",
    "高雄市": "64000",
    "高雄縣": "64000",
    "屏東縣": "10013",
    "花蓮縣": "10015",
    "臺東縣": "10014",
    "澎湖縣": "10016",
    "金門縣": "09020",
    "連江縣": "09007",
}


def clean(s):
    return s.strip().lstrip("'").strip()


def normalize_party(name):
    """將政黨名稱歸類至主要陣營代碼，保留原始政黨全名"""
    n = name.strip()
    if "民主進步黨" in n:
        return "DPP", "民進黨"
    if "中國國民黨" in n:
        return "KMT", "國民黨"
    if "台灣民眾黨" in n or "臺灣民眾黨" in n:
        return "TPP", "民眾黨"
    if "親民黨" in n:
        return "PFP", "親民黨"
    if "時代力量" in n:
        return "NPP", "時代力量"
    if "台灣基進" in n:
        return "TSP", "台灣基進"
    if "新黨" in n:
        return "NP", "新黨"
    if "台灣團結聯盟" in n:
        return "TSU", "台聯"
    if "綠黨" in n:
        return "GP", "綠黨"
    if "無黨團結聯盟" in n:
        return "NPSU", "無盟"
    if n in ("無", "無黨籍", "無黨籍及未經政黨推薦", "連署", ""):
        return "IND", "無黨籍/連署"
    return "OTH", n


def read_party_map(path):
    pm = {}
    with open(path, encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            if not row:
                continue
            code = clean(row[0])
            name = clean(row[1]) if len(row) > 1 else ""
            pm[code] = name
    return pm


def extract_presidential(year, folder, suffix=""):
    base_path = os.path.join(folder, f"elbase{suffix}.csv")
    cand_path = os.path.join(folder, f"elcand{suffix}.csv")
    ctks_path = os.path.join(folder, f"elctks{suffix}.csv")
    paty_path = os.path.join(folder, "elpaty.csv")
    prof_path = os.path.join(folder, f"elprof{suffix}.csv")

    party_map = read_party_map(paty_path)

    # 讀取候選人（僅取總統，排除副總統 is_vp == 'Y'）
    cands = {}
    with open(cand_path, encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            if not row:
                continue
            no = clean(row[5])
            name = clean(row[6])
            pcode = clean(row[7])
            is_vp = clean(row[15]) if len(row) > 15 else ""
            if is_vp == "Y":
                continue
            pname = party_map.get(pcode, "無")
            # 2000 宋楚瑜為連署(98)，特別標註以便與親民黨/橘營對齊
            camp, short_p = normalize_party(pname)
            if year == 2000 and "宋楚瑜" in name:
                camp, short_p = "PFP", "宋楚瑜(連署)"
            cands[no] = {
                "no": no,
                "name": name,
                "party": pname,
                "camp": camp,
                "shortParty": short_p,
            }

    # 讀取縣市層級名稱 (dept == '000', li == '0000', area == '00')
    geo_to_canon = {}
    with open(base_path, encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            if not row:
                continue
            prv, city, area, dept, li, name = [clean(x) for x in row[:6]]
            if prv == "00" and city == "000" and dept == "000" and li == "0000":
                continue
            if area == "00" and dept == "000" and li == "0000":
                cname = name.replace("台", "臺")
                if cname in OLD_NAME_TO_CANONICAL:
                    geo_to_canon[(prv, city)] = OLD_NAME_TO_CANONICAL[cname]

    # 彙總全國與 22 縣市票數（舊縣市合併時先加總再重算得票率）
    nat_votes = defaultdict(int)
    county_votes = defaultdict(lambda: defaultdict(int))
    with open(ctks_path, encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            if not row:
                continue
            prv, city, area, dept, li, tbox, no, votes = [clean(x) for x in row[:8]]
            if dept != "000" or li != "0000" or tbox not in ("0", "0000"):
                continue
            v = int(votes)
            if prv == "00" and city == "000":
                nat_votes[no] += v
            elif (prv, city) in geo_to_canon:
                c_code = geo_to_canon[(prv, city)]
                county_votes[c_code][no] += v

    # 彙總全國與 22 縣市投票概況 (elprof)
    nat_prof = {"valid": 0, "invalid": 0, "total": 0, "electors": 0}
    county_prof = defaultdict(lambda: {"valid": 0, "invalid": 0, "total": 0, "electors": 0})
    with open(prof_path, encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            if not row:
                continue
            prv, city, area, dept, li, tbox = [clean(x) for x in row[:6]]
            if dept != "000" or li != "0000" or tbox not in ("0", "0000"):
                continue
            valid, invalid, total, electors = int(clean(row[6])), int(clean(row[7])), int(clean(row[8])), int(clean(row[9]))
            if prv == "00" and city == "000":
                nat_prof["valid"] += valid
                nat_prof["invalid"] += invalid
                nat_prof["total"] += total
                nat_prof["electors"] += electors
            elif (prv, city) in geo_to_canon:
                c_code = geo_to_canon[(prv, city)]
                county_prof[c_code]["valid"] += valid
                county_prof[c_code]["invalid"] += invalid
                county_prof[c_code]["total"] += total
                county_prof[c_code]["electors"] += electors

    # 驗算：22 縣市有效票總和 == 全國有效票 == 候選人總票數
    sum_c_valid = sum(p["valid"] for p in county_prof.values())
    sum_c_cand = sum(sum(cv.values()) for cv in county_votes.values())
    assert sum_c_valid == nat_prof["valid"] == sum_c_cand == sum(nat_votes.values()), (
        f"Presidential {year} mismatch: nat_valid={nat_prof['valid']}, sum_c_valid={sum_c_valid}, sum_c_cand={sum_c_cand}"
    )

    def format_result(votes_dict, prof_dict):
        valid = prof_dict["valid"]
        total = prof_dict["total"]
        electors = prof_dict["electors"]
        ranked = sorted(
            [
                {
                    "no": no,
                    "name": cands[no]["name"],
                    "camp": cands[no]["camp"],
                    "party": cands[no]["shortParty"],
                    "votes": v,
                    "pct": round(v / valid * 100, 2) if valid else 0.0,
                }
                for no, v in votes_dict.items()
            ],
            key=lambda x: -x["votes"],
        )
        margin_pct = round(ranked[0]["pct"] - ranked[1]["pct"], 2) if len(ranked) >= 2 else 0.0
        margin_votes = ranked[0]["votes"] - ranked[1]["votes"] if len(ranked) >= 2 else 0
        return {
            "winner": ranked[0]["camp"],
            "winnerName": ranked[0]["name"],
            "winnerPct": ranked[0]["pct"],
            "marginPct": margin_pct,
            "marginVotes": margin_votes,
            "valid": valid,
            "invalid": prof_dict["invalid"],
            "total": total,
            "electors": electors,
            "turnout": round(total / electors * 100, 2) if electors else 0.0,
            "invalidRate": round(prof_dict["invalid"] / total * 100, 2) if total else 0.0,
            "candidates": ranked,
        }

    return {
        "national": format_result(nat_votes, nat_prof),
        "counties": {c: format_result(county_votes[c], county_prof[c]) for c, _, _ in CANONICAL_COUNTIES},
    }


def extract_party_list_and_regional(year, folder):
    p_suffix = "_P1" if year == 2016 else ""
    t1_suffix = "_T1" if year == 2016 else ""
    t4_suffix = "_T4" if year == 2016 else ""

    # --- 1. 不分區政黨票 (T4) ---
    t4_dir = os.path.join(folder, "不分區政黨")
    t4_paty = read_party_map(os.path.join(t4_dir, "elpaty.csv"))
    t4_cands = {}
    with open(os.path.join(t4_dir, f"elcand{t4_suffix}.csv"), encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            if not row:
                continue
            no = clean(row[5])
            name = clean(row[6])
            camp, short_p = normalize_party(name)
            t4_cands[no] = {"no": no, "name": name, "camp": camp, "shortParty": short_p}

    # 建立 (prv, city) -> canonical code
    t4_geo = {}
    with open(os.path.join(t4_dir, f"elbase{t4_suffix}.csv"), encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            if not row:
                continue
            prv, city, area, dept, li, name = [clean(x) for x in row[:6]]
            if area == "00" and dept == "000" and li == "0000" and prv != "00":
                cname = name.replace("台", "臺")
                if cname in OLD_NAME_TO_CANONICAL:
                    t4_geo[(prv, city)] = OLD_NAME_TO_CANONICAL[cname]

    # --- 2. 區域立委 (T1) 選區與村里映射 ---
    t1_dir = os.path.join(folder, "區域立委")
    t1_paty = read_party_map(os.path.join(t1_dir, "elpaty.csv"))

    # 讀取區域立委選區、所屬鄉鎮區名稱與村里映射 (prv, city, dept, li) -> area
    li_to_area = {}
    area_depts = defaultdict(list)
    area_dept_seen = defaultdict(set)
    dept_names = {}
    constituencies_meta = {}
    with open(os.path.join(t1_dir, f"elbase{t1_suffix}.csv"), encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            if not row:
                continue
            prv, city, area, dept, li, name = [clean(x) for x in row[:6]]
            if prv == "00":
                continue
            c_code = t4_geo.get((prv, city))
            if not c_code:
                cname = name.replace("台", "臺")
                if cname in OLD_NAME_TO_CANONICAL:
                    t4_geo[(prv, city)] = OLD_NAME_TO_CANONICAL[cname]
                    c_code = t4_geo[(prv, city)]
            if area != "00":
                cid = f"{c_code}-{area}"
                if cid not in constituencies_meta and c_code:
                    constituencies_meta[cid] = {
                        "id": cid,
                        "countyCode": c_code,
                        "countyName": CODE_TO_NAME[c_code],
                        "area": area,
                        "areaNum": int(area),
                        "depts": [],
                    }
                if dept != "000" and li == "0000":
                    dept_names[(prv, city, dept)] = name
                    if name not in area_dept_seen[cid]:
                        area_dept_seen[cid].add(name)
                        area_depts[cid].append(name)
                elif dept != "000" and li != "0000":
                    li_to_area[(prv, city, dept, li)] = cid

    for cid, meta in constituencies_meta.items():
        meta["depts"] = area_depts[cid]

    # 讀取區域立委候選人
    t1_cands = defaultdict(dict)
    with open(os.path.join(t1_dir, f"elcand{t1_suffix}.csv"), encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            if not row:
                continue
            prv, city, area = clean(row[0]), clean(row[1]), clean(row[2])
            c_code = t4_geo[(prv, city)]
            cid = f"{c_code}-{area}"
            no = clean(row[5])
            name = clean(row[6])
            pcode = clean(row[7])
            pname = t1_paty.get(pcode, "無")
            camp, short_p = normalize_party(pname)
            elected = clean(row[14]) == "*" if len(row) > 14 else False
            t1_cands[cid][no] = {
                "no": no,
                "name": name,
                "party": pname,
                "camp": camp,
                "shortParty": short_p,
                "elected": elected,
            }

    # 讀取區域立委選區票數與概況 (dept == '000', li == '0000', tbox in ('0','0000'))
    t1_votes = defaultdict(lambda: defaultdict(int))
    with open(os.path.join(t1_dir, f"elctks{t1_suffix}.csv"), encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            if not row:
                continue
            prv, city, area, dept, li, tbox, no, votes = [clean(x) for x in row[:8]]
            if area != "00" and dept == "000" and li == "0000" and tbox in ("0", "0000"):
                c_code = t4_geo[(prv, city)]
                cid = f"{c_code}-{area}"
                t1_votes[cid][no] += int(votes)

    t1_prof = {}
    with open(os.path.join(t1_dir, f"elprof{t1_suffix}.csv"), encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            if not row:
                continue
            prv, city, area, dept, li, tbox = [clean(x) for x in row[:6]]
            if area != "00" and dept == "000" and li == "0000" and tbox in ("0", "0000"):
                c_code = t4_geo[(prv, city)]
                cid = f"{c_code}-{area}"
                t1_prof[cid] = {
                    "valid": int(clean(row[6])),
                    "invalid": int(clean(row[7])),
                    "total": int(clean(row[8])),
                    "electors": int(clean(row[9])),
                }

    # --- 3. 彙總不分區政黨票（全國、縣市、以及「各區域立委選區」） ---
    t4_nat_votes = defaultdict(int)
    t4_county_votes = defaultdict(lambda: defaultdict(int))
    t4_cid_votes = defaultdict(lambda: defaultdict(int))
    with open(os.path.join(t4_dir, f"elctks{t4_suffix}.csv"), encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            if not row:
                continue
            prv, city, area, dept, li, tbox, no, votes = [clean(x) for x in row[:8]]
            v = int(votes)
            if dept == "000" and li == "0000" and tbox in ("0", "0000"):
                if prv == "00" and city == "000":
                    t4_nat_votes[no] += v
                elif (prv, city) in t4_geo:
                    t4_county_votes[t4_geo[(prv, city)]][no] += v
            elif li != "0000" and tbox in ("0", "0000"):
                cid = li_to_area.get((prv, city, dept, li))
                if cid:
                    t4_cid_votes[cid][no] += v

    t4_nat_prof = {"valid": 0, "invalid": 0, "total": 0, "electors": 0}
    t4_county_prof = {}
    with open(os.path.join(t4_dir, f"elprof{t4_suffix}.csv"), encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            if not row:
                continue
            prv, city, area, dept, li, tbox = [clean(x) for x in row[:6]]
            if dept == "000" and li == "0000" and tbox in ("0", "0000"):
                d = {
                    "valid": int(clean(row[6])),
                    "invalid": int(clean(row[7])),
                    "total": int(clean(row[8])),
                    "electors": int(clean(row[9])),
                }
                if prv == "00" and city == "000":
                    t4_nat_prof = d
                elif (prv, city) in t4_geo:
                    t4_county_prof[t4_geo[(prv, city)]] = d

    # 驗算：73 選區加總之政黨票是否等於全國政黨票
    cid_t4_sum = sum(sum(v.values()) for v in t4_cid_votes.values())
    nat_t4_sum = sum(t4_nat_votes.values())
    print(f"[{year}] Party-list check: nat={nat_t4_sum:,}, sum_73_constituencies={cid_t4_sum:,}, diff={nat_t4_sum - cid_t4_sum:,}")

    # --- 4. 彙總「各區域立委選區」內的總統票 ---
    p_dir = os.path.join(folder, "總統")
    p_paty = read_party_map(os.path.join(p_dir, "elpaty.csv"))
    p_cands = {}
    with open(os.path.join(p_dir, f"elcand{p_suffix}.csv"), encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            if not row:
                continue
            is_vp = clean(row[15]) if len(row) > 15 else ""
            if is_vp == "Y":
                continue
            no = clean(row[5])
            name = clean(row[6])
            pname = p_paty.get(clean(row[7]), "無")
            camp, short_p = normalize_party(pname)
            p_cands[no] = {"no": no, "name": name, "camp": camp, "shortParty": short_p}

    p_cid_votes = defaultdict(lambda: defaultdict(int))
    with open(os.path.join(p_dir, f"elctks{p_suffix}.csv"), encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            if not row:
                continue
            prv, city, area, dept, li, tbox, no, votes = [clean(x) for x in row[:8]]
            if li != "0000" and tbox in ("0", "0000"):
                cid = li_to_area.get((prv, city, dept, li))
                if cid:
                    p_cid_votes[cid][no] += int(votes)

    cid_p_sum = sum(sum(v.values()) for v in p_cid_votes.values())
    print(f"[{year}] Presidential in 73 constituencies: sum={cid_p_sum:,}, constituencies={len(constituencies_meta)}")

    # 格式化政黨票結果（保留前 6 大政黨 + 其餘合併）
    def format_party_votes(vdict, prof=None):
        total_v = sum(vdict.values())
        ranked = sorted(
            [
                {
                    "camp": t4_cands[no]["camp"],
                    "party": t4_cands[no]["shortParty"],
                    "fullName": t4_cands[no]["name"],
                    "votes": v,
                    "pct": round(v / total_v * 100, 2) if total_v else 0.0,
                }
                for no, v in vdict.items()
            ],
            key=lambda x: -x["votes"],
        )
        # 依主要政黨查詢方便建立 campMap
        camp_pct = {}
        for r in ranked:
            if r["camp"] in ("DPP", "KMT", "TPP", "PFP", "NPP", "TSP"):
                camp_pct[r["camp"]] = r["pct"]
        res = {
            "winner": ranked[0]["camp"],
            "winnerParty": ranked[0]["party"],
            "winnerPct": ranked[0]["pct"],
            "marginPct": round(ranked[0]["pct"] - ranked[1]["pct"], 2) if len(ranked) >= 2 else 0.0,
            "valid": total_v,
            "top": ranked[:6],
            "campPct": camp_pct,
        }
        if prof:
            res["turnout"] = round(prof["total"] / prof["electors"] * 100, 2) if prof["electors"] else 0.0
            res["invalid"] = prof["invalid"]
            res["invalidRate"] = round(prof["invalid"] / prof["total"] * 100, 2) if prof["total"] else 0.0
        return res

    # 格式化 73 選區完整資料（區域立委 + 該選區總統 + 該選區政黨票）
    constituencies_out = []
    county_seat_summary = defaultdict(lambda: {"total": 0, "DPP": 0, "KMT": 0, "TPP": 0, "NPP": 0, "TSP": 0, "IND": 0, "OTH": 0})
    for cid in sorted(constituencies_meta.keys(), key=lambda x: (x.split("-")[0], int(x.split("-")[1]))):
        meta = constituencies_meta[cid]
        prof = t1_prof[cid]
        valid = prof["valid"]
        ranked_reg = sorted(
            [
                {
                    "name": t1_cands[cid][no]["name"],
                    "camp": t1_cands[cid][no]["camp"],
                    "party": t1_cands[cid][no]["shortParty"],
                    "votes": v,
                    "pct": round(v / valid * 100, 2) if valid else 0.0,
                    "elected": t1_cands[cid][no]["elected"],
                }
                for no, v in t1_votes[cid].items()
            ],
            key=lambda x: -x["votes"],
        )
        winner = ranked_reg[0]
        margin_pct = round(ranked_reg[0]["pct"] - ranked_reg[1]["pct"], 2) if len(ranked_reg) >= 2 else 100.0
        margin_votes = ranked_reg[0]["votes"] - ranked_reg[1]["votes"] if len(ranked_reg) >= 2 else ranked_reg[0]["votes"]

        # 縣市席次統計
        cs = county_seat_summary[meta["countyCode"]]
        cs["total"] += 1
        cs[winner["camp"] if winner["camp"] in cs else "OTH"] += 1

        # 該選區總統分布
        p_tot = sum(p_cid_votes[cid].values())
        ranked_p = sorted(
            [
                {
                    "name": p_cands[no]["name"],
                    "camp": p_cands[no]["camp"],
                    "party": p_cands[no]["shortParty"],
                    "votes": v,
                    "pct": round(v / p_tot * 100, 2) if p_tot else 0.0,
                }
                for no, v in p_cid_votes[cid].items()
            ],
            key=lambda x: -x["votes"],
        )

        # 該選區政黨票分布
        party_res = format_party_votes(t4_cid_votes[cid])

        # 判斷是否發生分裂投票（區域立委勝出陣營 != 該選區總統勝出陣營）
        split_pres = winner["camp"] != ranked_p[0]["camp"]
        split_party = winner["camp"] != party_res["winner"]

        constituencies_out.append(
            {
                "id": cid,
                "countyCode": meta["countyCode"],
                "countyName": meta["countyName"],
                "area": meta["areaNum"],
                "label": f"{meta['countyName']}第{meta['areaNum']}選區" if len([m for m in constituencies_meta.values() if m["countyCode"] == meta["countyCode"]]) > 1 else f"{meta['countyName']}單一選區",
                "depts": meta["depts"],
                "winner": winner["camp"],
                "winnerName": winner["name"],
                "winnerParty": winner["party"],
                "winnerPct": winner["pct"],
                "marginPct": margin_pct,
                "marginVotes": margin_votes,
                "valid": valid,
                "invalid": prof["invalid"],
                "invalidRate": round(prof["invalid"] / prof["total"] * 100, 2) if prof["total"] else 0.0,
                "turnout": round(prof["total"] / prof["electors"] * 100, 2) if prof["electors"] else 0.0,
                "regTop": ranked_reg[:4],
                "presWinner": ranked_p[0]["camp"],
                "presTop": ranked_p,
                "partyWinner": party_res["winner"],
                "partyTop": party_res["top"][:4],
                "splitPres": split_pres,
                "splitParty": split_party,
            }
        )

    return {
        "partyList": {
            "national": format_party_votes(t4_nat_votes, t4_nat_prof),
            "counties": {c: format_party_votes(t4_county_votes[c], t4_county_prof[c]) for c, _, _ in CANONICAL_COUNTIES},
        },
        "regional": {
            "countySeats": {c: county_seat_summary[c] for c, _, _ in CANONICAL_COUNTIES},
            "constituencies": constituencies_out,
        },
    }


def build_svg_paths():
    """將 taiwan-atlas counties-10t.json 轉換為乾淨的 SVG 路徑（含澎湖、金門、連江外島圖框定位）"""
    topo_path = os.path.join(OUT_DIR, "counties-10t.json")
    with open(topo_path, encoding="utf-8") as f:
        topo = json.load(f)

    sx, sy = topo["transform"]["scale"]
    tx, ty = topo["transform"]["translate"]

    # 解碼所有 arcs 為經緯度座標
    decoded_arcs = []
    for arc in topo["arcs"]:
        x, y = 0, 0
        pts = []
        for dx, dy in arc:
            x += dx
            y += dy
            pts.append((x * sx + tx, y * sy + ty))
        decoded_arcs.append(pts)

    def ring_coords(arc_indices):
        coords = []
        for idx in arc_indices:
            pts = decoded_arcs[idx] if idx >= 0 else list(reversed(decoded_arcs[~idx]))
            if coords:
                coords.extend(pts[1:])
            else:
                coords.extend(pts)
        return coords

    def polygon_area(pts):
        a = 0.0
        for i in range(len(pts) - 1):
            a += pts[i][0] * pts[i + 1][1] - pts[i + 1][0] * pts[i][1]
        return abs(a) * 0.5

    # 投影參數：台灣本島 (lon 119.95..122.05, lat 21.85..25.35) -> SVG 畫布 380 x 520
    # 考量台灣緯度約 23.5 度，cos(23.5°) ≈ 0.917
    def project_main(lon, lat):
        x = 95 + (lon - 119.85) * 124.0
        y = 495 - (lat - 21.85) * 134.0
        return x, y

    # 外島獨立圖框投影（左上角三個精緻小框：連江、金門、澎湖）
    # 框座標：
    # 連江縣框: x in [12, 92], y in [18, 86] (lon 119.88..120.52, lat 25.92..26.40)
    # 金門縣框: x in [12, 92], y in [98, 166] (lon 118.20..118.50, lat 24.37..24.55)
    # 澎湖縣框: x in [12, 92], y in [178, 266] (lon 119.30..119.72, lat 23.18..23.78)
    def project_island(code, lon, lat):
        if code == "09007":  # 連江
            x = 18 + (lon - 119.88) / (120.52 - 119.88) * 68
            y = 80 - (lat - 25.92) / (26.40 - 25.92) * 56
            return x, y
        if code == "09020":  # 金門（排除烏坵過遠點以保持主島比例）
            x = 18 + (lon - 118.20) / (118.50 - 118.20) * 68
            y = 160 - (lat - 24.37) / (24.55 - 24.37) * 56
            return x, y
        if code == "10016":  # 澎湖
            x = 18 + (lon - 119.30) / (119.72 - 119.30) * 68
            y = 260 - (lat - 23.18) / (23.78 - 23.18) * 74
            return x, y
        return project_main(lon, lat)

    def simplify_pts(pts, min_dist=1.0):
        if len(pts) <= 4:
            return pts
        out = [pts[0]]
        for p in pts[1:-1]:
            if math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) >= min_dist:
                out.append(p)
        out.append(pts[-1])
        return out

    paths = {}
    centroids = {}
    for geom in topo["objects"]["counties"]["geometries"]:
        props = geom["properties"]
        cname = props.get("COUNTYNAME", "").replace("台", "臺")
        c_code = NAME_TO_CODE.get(cname)
        if not c_code:
            print("Warning: unmatched county in TopoJSON:", props)
            continue

        polys = []
        if geom["type"] == "Polygon":
            polys = [geom["arcs"]]
        elif geom["type"] == "MultiPolygon":
            polys = geom["arcs"]

        d_parts = []
        best_area = -1.0
        best_center = (0.0, 0.0)

        for poly in polys:
            outer = ring_coords(poly[0])
            # 過濾掉離台灣太遠的極小離島（如太平島、東沙、釣魚台、烏坵）避免拉歪圖框
            xs_raw = [p[0] for p in outer]
            ys_raw = [p[1] for p in outer]
            cx_raw = sum(xs_raw) / len(xs_raw)
            cy_raw = sum(ys_raw) / len(ys_raw)

            if c_code == "09020":
                if not (118.15 <= cx_raw <= 118.55 and 24.30 <= cy_raw <= 24.60):
                    continue
            elif c_code == "09007":
                if not (119.80 <= cx_raw <= 120.60 and 25.85 <= cy_raw <= 26.45):
                    continue
            elif c_code == "10016":
                if not (119.25 <= cx_raw <= 119.80 and 23.15 <= cy_raw <= 23.85):
                    continue
            else:
                if not (119.85 <= cx_raw <= 122.15 and 21.80 <= cy_raw <= 25.40):
                    continue

            proj = [project_island(c_code, lon, lat) for lon, lat in outer]
            area = polygon_area(proj)
            # 過濾肉眼不可見的極小礁岩
            if area < 0.8 and c_code not in ("09007", "09020", "10016"):
                continue
            if area < 0.3:
                continue

            min_dist = 1.2 if c_code not in ("09007", "09020", "10016") else 0.7
            spts = simplify_pts(proj, min_dist=min_dist)
            if len(spts) < 3:
                continue

            seg = "M" + "L".join(f"{p[0]:.1f},{p[1]:.1f}" for p in spts) + "Z"
            d_parts.append(seg)

            # 保留多邊形內環（holes），例如新北市鏤空臺北市、嘉義縣鏤空嘉義市，搭配 fill-rule="evenodd"
            for hole_arc in poly[1:]:
                hole_raw = ring_coords(hole_arc)
                hole_proj = [project_island(c_code, lon, lat) for lon, lat in hole_raw]
                hole_spts = simplify_pts(hole_proj, min_dist=min_dist)
                if len(hole_spts) >= 3:
                    d_parts.append("M" + "L".join(f"{p[0]:.1f},{p[1]:.1f}" for p in hole_spts) + "Z")

            if area > best_area:
                best_area = area
                bx = sum(p[0] for p in spts) / len(spts)
                by = sum(p[1] for p in spts) / len(spts)
                best_center = (round(bx, 1), round(by, 1))

        paths[c_code] = "".join(d_parts)
        centroids[c_code] = best_center

    return {"paths": paths, "centroids": centroids}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pres_sources = [
        (2000, os.path.join(BASE_DIR, "2000年10任總統"), ""),
        (2004, os.path.join(BASE_DIR, "2004   11任總統"), ""),
        (2008, os.path.join(BASE_DIR, "2008 12任總統"), ""),
        (2012, os.path.join(BASE_DIR, "20120114-總統及立委", "總統"), ""),
        (2016, os.path.join(BASE_DIR, "2016總統立委", "總統"), "_P1"),
        (2020, os.path.join(BASE_DIR, "2020總統立委", "總統"), ""),
        (2024, os.path.join(BASE_DIR, "2024總統立委", "總統"), ""),
    ]

    presidential = {}
    for yr, folder, sfx in pres_sources:
        presidential[str(yr)] = extract_presidential(yr, folder, sfx)
        nat = presidential[str(yr)]["national"]
        print(f"[{yr}] Presidential verified: {nat['winnerName']} ({nat['winnerPct']}%) | valid={nat['valid']:,} | turnout={nat['turnout']}%")

    legislative = {}
    for yr, folder in [
        (2012, os.path.join(BASE_DIR, "20120114-總統及立委")),
        (2016, os.path.join(BASE_DIR, "2016總統立委")),
        (2020, os.path.join(BASE_DIR, "2020總統立委")),
        (2024, os.path.join(BASE_DIR, "2024總統立委")),
    ]:
        legislative[str(yr)] = extract_party_list_and_regional(yr, folder)

    map_data = build_svg_paths()
    print(f"Map SVG paths built: {len(map_data['paths'])} counties")

    payload = {
        "counties": [{"code": c, "name": n, "region": r} for c, n, r in CANONICAL_COUNTIES],
        "presYears": [2000, 2004, 2008, 2012, 2016, 2020, 2024],
        "legYears": [2012, 2016, 2020, 2024],
        "presidential": presidential,
        "legislative": legislative,
        "map": map_data,
    }

    out_json = os.path.join(OUT_DIR, "election_data.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
    print(f"Saved {out_json} ({os.path.getsize(out_json):,} bytes)")


if __name__ == "__main__":
    main()
