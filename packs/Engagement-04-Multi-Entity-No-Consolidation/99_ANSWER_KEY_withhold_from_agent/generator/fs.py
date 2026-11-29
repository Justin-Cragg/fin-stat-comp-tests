"""Builds year datasets (FY2024 synthetic, FY2025 PY final, FY2026 expected) and FS line items."""
from model import *

PL_SECTIONS = ("REV","COS","OI","EXP","TAX")
def is_pl(coa_, c): return coa_[c][1] in PL_SECTIONS
def r100(x): return int(round(x/100.0))*100

CURRENT_PORTION = {"WJL":{"2400":18000},"WPL":{"2400":20000},"WHP":{"2400":8000},"WFT":{}}

def split(coa_, tb):
    bs = {c:v for c,v in tb.items() if not is_pl(coa_,c) and coa_[c][1] not in ("DIST","ALLOC")}
    pl = {c:v for c,v in tb.items() if is_pl(coa_,c)}
    dist = sum(v for c,v in tb.items() if coa_[c][1]=="DIST")
    return bs, pl, dist

def years(E):
    Y = {}
    # ---------- WJL
    e = E["WJL"]; c = e["coa"]
    bs26, pl26, div26 = split(c, e["adj"])
    np26 = -sum(pl26.values())
    re_open26 = e["adj"]["3100"]
    bs26["3100"] = re_open26 - np26 + div26
    pl25 = e["py_pl"]; np25 = -sum(pl25.values())
    bs25 = dict(e["py"])
    re24 = bs25["3100"] + np25 - e["py_div"]
    pl24 = {k:r100(v*0.94) for k,v in pl25.items() if k!="9000"}
    pl24["5010"] = -5200
    np24pre = -sum(pl24.values()); pl24["9000"] = round((np24pre + pl24["6090"]*0.5)*0.28)
    np24 = -sum(pl24.values()); div24 = 48000
    bs24 = {k:(r100(v*0.95) if k not in ("1000","3000","3100") else v) for k,v in bs25.items()}
    bs24["1500"]=612000; _d = wjl_py_dep_by_class()
    bs24["1510"]=-341600+_d["P&M"]; bs24["1520"]=148000; bs24["1530"]=-71300+_d["MV"]
    bs24["1540"]=32500; bs24["1550"]=-24100+_d["OE"]; bs24["1005"]=round(9000/0.6000)
    bs24["2200"]=-(pl24["9000"]-9000)
    bs24["3100"]=re24; bs24["1000"]=0; bs24 = plug(bs24,"1000")
    Y["WJL"] = {2026:dict(bs=bs26,pl=pl26,dist=div26,np=np26,eq_open={"3100":re_open26}),
                2025:dict(bs=bs25,pl=pl25,dist=e["py_div"],np=np25,eq_open={"3100":re24}),
                2024:dict(bs=bs24,pl=pl24,dist=div24,np=np24,eq_open={"3100":re24+np24-div24})}
    # ---------- WPL
    e = E["WPL"]; c = e["coa"]
    bs26, pl26, _ = split(c, e["adj"]); np26 = -sum(pl26.values())
    bs25 = dict(e["py"]); pl25 = e["py_pl"]; np25 = -sum(pl25.values())
    cur24 = {k: bs25[k] + np25/2 - WPL_PY_DRAW for k in ("3300","3310")}
    cur24 = {k: int(round(v)) for k,v in cur24.items()}
    pl24 = {k:r100(v*0.96) for k,v in pl25.items()}; pl24["4000"]=-88800; pl24["6080"]=5136
    np24 = -sum(pl24.values())
    bs24 = dict(bs25); bs24.update(cur24); bs24["1530"]=-22400+4622; bs24["2400"]=-560000
    bs24["2100"]=-3400; bs24["2130"]=-2400; bs24["1000"]=0; bs24=plug(bs24,"1000")
    def wpl_open(bs, np, draw): return {k: int(round(bs[k] + np/2 - draw)) for k in ("3300","3310")}
    Y["WPL"] = {2026:dict(bs=bs26,pl=pl26,np=np26,draw=WPL_CY_DRAW,eq_open={k:e["py"][k] for k in ("3300","3310")}),
                2025:dict(bs=bs25,pl=pl25,np=np25,draw=WPL_PY_DRAW,eq_open=cur24),
                2024:dict(bs=bs24,pl=pl24,np=np24,draw=5000,eq_open=wpl_open(bs24,np24,5000))}
    # ---------- WFT
    e = E["WFT"]; c = e["coa"]
    bs26, pl26, d26 = split(c, e["adj"]); np26 = -sum(pl26.values())
    bs26["3100"] = e["adj"]["3100"] - np26 + d26
    bs25 = dict(e["py"]); pl25 = e["py_pl"]; np25 = -sum(pl25.values()); d25 = sum(WFT_PY_DIST.values())
    acc24 = bs25["3100"] + np25 - d25
    pl24 = {"4000":-48000,"4010":-4900,"4020":-21000,"4030":-1650,"4040":-6400,"6000":4100,
            "6050":150,"6110":85,"6240":3300,"9000":3950}
    np24 = -sum(pl24.values()); d24 = 45000
    bs24 = dict(bs25); bs24.update({"1020":round(1500/0.6000),"1500":round(68500/0.6000),"1200":0,
            "2130":-3300,"2200":-3950,"2300":-25000,"3100":acc24,"1000":0})
    bs24 = plug(bs24,"1000")
    Y["WFT"] = {2026:dict(bs=bs26,pl=pl26,dist=d26,np=np26,eq_open={"3100":e["adj"]["3100"]},
                          dist_detail=WFT_DIST),
                2025:dict(bs=bs25,pl=pl25,dist=d25,np=np25,eq_open={"3100":acc24},dist_detail=WFT_PY_DIST),
                2024:dict(bs=bs24,pl=pl24,dist=d24,np=np24,eq_open={"3100":acc24+np24-d24},
                          dist_detail={"Helen Whitcombe":25000,"Sophie Whitcombe":20000})}
    # ---------- WHP
    e = E["WHP"]; c = e["coa"]
    bs26, pl26, _ = split(c, e["adj"]); np26 = -sum(pl26.values())
    bs25 = dict(e["py"]); pl25 = e["py_pl"]; np25 = -sum(pl25.values())
    cur24 = {k:int(round(bs25[k] + np25/2 + WHP_PY_CONTRIB)) for k in ("3300","3310")}
    pl24 = {k:r100(v*0.97) for k,v in pl25.items()}; pl24["6080"]=2300
    np24 = -sum(pl24.values())
    bs24 = dict(bs25); bs24.update(cur24); bs24["1530"]=-9400+2825; bs24["2400"]=-416000
    bs24["1000"]=0; bs24=plug(bs24,"1000")
    Y["WHP"] = {2026:dict(bs=bs26,pl=pl26,np=np26,contrib=WHP_CY_CONTRIB,eq_open={k:e["py"][k] for k in ("3300","3310")}),
                2025:dict(bs=bs25,pl=pl25,np=np25,contrib=WHP_PY_CONTRIB,eq_open=cur24),
                2024:dict(bs=bs24,pl=pl24,np=np24,contrib=5000,
                          eq_open={k:int(round(bs24[k]+np24/2+5000)) for k in ("3300","3310")})}
    return Y

def bs_lines(key, coa_, bs):
    """Return ordered {section: {fs_line: amount}} with presentation reclasses.
    Amounts shown positive for natural balance."""
    out = {s:{} for s in ("CA","NCA","CL","NCL","EQ")}
    for c,v in bs.items():
        name, sec, line = coa_[c]
        if v == 0: continue
        if line in ("Income tax payable","GST payable") and v>0:
            sec, line = "CA", ("Income tax refundable" if line.startswith("Income") else "GST refundable")
        if sec=="CA" and line.startswith("Beneficiary") and v<0:
            sec, line = "CL", "Beneficiary current accounts"
        if sec=="CA" and line=="Cash and cash equivalents" and v<0:
            sec, line = "CL", "Bank overdraft"
        if c in CURRENT_PORTION[key] and v<0:
            cp = CURRENT_PORTION[key][c]
            out["CL"]["Term loan - current portion"] = out["CL"].get("Term loan - current portion",0)+cp
            v = v + cp
        sign = 1 if sec in ("CA","NCA") else -1
        out[sec][line] = out[sec].get(line,0) + sign*v
    for s in out: out[s] = {k:v for k,v in out[s].items() if v!=0}
    return out

def pl_lines(coa_, pl):
    """ordered list of (group, label, amount positive=income for REV/OI, expense positive for others)"""
    groups = {"REV":{}, "COS":{}, "OI":{}, "EXP":{}, "TAX":{}}
    for c,v in sorted(pl.items()):
        name, sec, line = coa_[c]
        label = line or name
        groups[sec][label] = groups[sec].get(label,0) + (-v if sec in ("REV","OI") else v)
    return groups
