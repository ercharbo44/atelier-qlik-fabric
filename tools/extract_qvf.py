#!/usr/bin/env python3
"""Extraction d'une application Qlik Sense (.qvf) sans moteur Qlik.

USAGE ATELIER UNIQUEMENT : le format QVF n'est pas documenté. Ce script
décompresse les blocs zlib du fichier et range les objets JSON reconnus.
Pour un usage réel, préférer `qlik app unbuild`.

    python3 tools/extract_qvf.py <fichier.qvf> <dossier_sortie>

Sortie : script.qvs, measures.json, dimensions.json, variables.json,
app-properties.json, loadmodel.json, sheets/*.json, masterobjects/*.json,
summary.json
"""
import json
import os
import re
import sys
import zlib

ZLIB_HEADERS = re.compile(rb"\x78[\x01\x5e\x9c\xda]")


def iter_blocks(data):
    """Renvoie (offset, contenu décompressé) pour chaque flux zlib valide."""
    for m in ZLIB_HEADERS.finditer(data):
        off = m.start()
        try:
            d = zlib.decompressobj()
            out = d.decompress(data[off:off + 50_000_000])
        except zlib.error:
            continue
        if len(out) > 20:
            yield off, out


def as_json(raw):
    raw = raw.rstrip(b"\x00")
    i = raw.find(b"{")
    if i < 0 or i > 8:
        return None
    try:
        obj = json.loads(raw[i:].decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    return obj if isinstance(obj, dict) else None


def slug(text):
    s = re.sub(r"[^A-Za-z0-9]+", "-", text or "sans-titre").strip("-").lower()
    return s or "sans-titre"


def main(qvf, out):
    data = open(qvf, "rb").read()
    os.makedirs(os.path.join(out, "sheets"), exist_ok=True)
    os.makedirs(os.path.join(out, "masterobjects"), exist_ok=True)
    measures, dimensions, variables = [], [], []
    sheets, masters, others = 0, 0, []
    script_found = False

    for off, raw in iter_blocks(data):
        obj = as_json(raw)
        if obj is None:
            continue
        if "qScript" in obj:
            with open(os.path.join(out, "script.qvs"), "w", encoding="utf-8") as f:
                f.write(obj["qScript"])
            script_found = True
            continue
        if obj.get("qId") == "qvapp_variablelist" or obj.get("qId") == "user_variablelist":
            variables.extend(obj.get("qEntryList", []))
            continue
        if "qLastReloadTime" in obj:
            json.dump(obj, open(os.path.join(out, "app-properties.json"), "w"), indent=2, ensure_ascii=False)
            continue
        info = obj.get("qInfo") or obj.get("qRoot", {}).get("qProperty", {}).get("qInfo", {})
        qtype = info.get("qType")
        if qtype == "measure":
            measures.append(obj)
        elif qtype == "dimension":
            dimensions.append(obj)
        elif qtype == "sheet":
            p = obj["qRoot"]["qProperty"]
            name = f"{p.get('rank', 0):05.1f}-{slug(p.get('qMetaDef', {}).get('title'))}.json"
            json.dump(obj, open(os.path.join(out, "sheets", name), "w"), indent=2, ensure_ascii=False)
            sheets += 1
        elif qtype == "masterobject":
            p = obj["qRoot"]["qProperty"]
            name = f"{slug(p.get('qMetaDef', {}).get('title'))}-{info.get('qId', '')[:8]}.json"
            json.dump(obj, open(os.path.join(out, "masterobjects", name), "w"), indent=2, ensure_ascii=False)
            masters += 1
        elif qtype == "LoadModel":
            json.dump(obj, open(os.path.join(out, "loadmodel.json"), "w"), indent=2, ensure_ascii=False)
        else:
            others.append({"offset": off, "keys": list(obj.keys())[:5], "qType": qtype})

    json.dump(measures, open(os.path.join(out, "measures.json"), "w"), indent=2, ensure_ascii=False)
    json.dump(dimensions, open(os.path.join(out, "dimensions.json"), "w"), indent=2, ensure_ascii=False)
    json.dump(variables, open(os.path.join(out, "variables.json"), "w"), indent=2, ensure_ascii=False)
    summary = {
        "source": os.path.basename(qvf),
        "method": "lecture directe du QVF (non officielle)",
        "script": script_found,
        "measures": len(measures),
        "dimensions": len(dimensions),
        "variables": len(variables),
        "sheets": sheets,
        "masterobjects": masters,
        "unclassified_json_blocks": others,
    }
    json.dump(summary, open(os.path.join(out, "summary.json"), "w"), indent=2, ensure_ascii=False)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
