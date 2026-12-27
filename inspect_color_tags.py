"""Compare explicit SDR video tags from two independently collected ffprobe records.
No file, network or subprocess access. This is a supplemental metadata gate only.
"""
import json
import re
import sys
from fractions import Fraction

KEYS=("width","height","sample_aspect_ratio","pix_fmt","color_range","color_space","color_transfer","color_primaries")
ALLOWED={
 "color_range":{"tv","pc"},
 "color_space":{"bt709","smpte170m","bt470bg","smpte240m","fcc","gbr","bt2020nc","bt2020c"},
 "color_transfer":{"bt709","smpte170m","bt470m","bt470bg","smpte240m","iec61966-2-1","linear","bt2020-10","bt2020-12","smpte2084","arib-std-b67"},
 "color_primaries":{"bt709","bt470m","bt470bg","smpte170m","smpte240m","film","bt2020","smpte428","smpte431","smpte432"},
}
HDR_OR_WIDE={"bt2020","bt2020nc","bt2020c","bt2020-10","bt2020-12","smpte2084","arib-std-b67","smpte428","smpte431","smpte432","linear"}
PIX=re.compile(r"(?:yuvj?4[124][024]p(?:9|10|12|14|16)?(?:le|be)?|gbrp(?:9|10|12|14|16)?(?:le|be)?|rgb24|bgr24|nv12|p010le)\Z")
SAR=re.compile(r"([1-9][0-9]{0,6}):([1-9][0-9]{0,6})\Z")

def normalize(key,value):
    if key in ("width","height"):
        return value if type(value) is int and 1<=value<=16384 else None
    if not isinstance(value,str): return None
    if key=="sample_aspect_ratio":
        match=SAR.fullmatch(value)
        return Fraction(int(match[1]),int(match[2])) if match else None
    if key=="pix_fmt": return value if PIX.fullmatch(value) else None
    return value if value in ALLOWED[key] else None

def compare(master,delivery):
    missing=[]; different=[]; wide=[]
    for key in KEYS:
        a=normalize(key,master.get(key) if isinstance(master,dict) else None)
        b=normalize(key,delivery.get(key) if isinstance(delivery,dict) else None)
        if a is None: missing.append("master."+key)
        if b is None: missing.append("delivery."+key)
        if a is not None and b is not None and a!=b: different.append(key)
        if key in ("color_space","color_transfer","color_primaries") and (a in HDR_OR_WIDE or b in HDR_OR_WIDE): wide.append(key)
    status="HOLD" if missing or different or wide else "MATCH_SDR_METADATA_ONLY"
    return {"status":status,"missing_or_invalid":missing,"different":different,"wide_or_hdr_review":wide,"release_approval":False}

def main():
    try:
        raw=sys.stdin.buffer.read(65537)
        if len(raw)>65536: raise ValueError("input exceeds 64 KiB")
        def pairs(items):
            out={}
            for k,v in items:
                if k in out: raise ValueError("duplicate JSON key")
                out[k]=v
            return out
        obj=json.loads(raw,object_pairs_hook=pairs)
        if not isinstance(obj,dict) or set(obj)!={"master","delivery"}:
            raise ValueError("expected exactly master and delivery records")
        result=compare(obj["master"],obj["delivery"])
    except (ValueError,UnicodeError,RecursionError) as exc:
        print(json.dumps({"status":"HOLD","error":str(exc),"release_approval":False}));return 2
    print(json.dumps(result,separators=(",",":")))
    return 0 if result["status"]=="MATCH_SDR_METADATA_ONLY" else 3

if __name__=="__main__": raise SystemExit(main())
