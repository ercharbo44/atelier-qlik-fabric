#!/usr/bin/env python3
"""Lit l'en-tête XML d'un ou plusieurs QVD et produit leur schéma en JSON.

    python3 tools/qvd_header.py source/qvd/*.qvd > qvd-schemas.json

Ne lit que l'en-tête : aucune dépendance, rapide même sur de gros fichiers.
"""
import json
import sys
import xml.etree.ElementTree as ET

END = b"</QvdTableHeader>"


def read_header(path, chunk=1 << 20, limit=64 << 20):
    buf = b""
    with open(path, "rb") as f:
        while END not in buf:
            part = f.read(chunk)
            if not part or len(buf) > limit:
                raise ValueError(f"{path} : fin d'en-tête QVD introuvable")
            buf += part
    return buf[: buf.index(END) + len(END)].decode("utf-8")


def text(el, tag, cast=str):
    node = el.find(tag)
    if node is None or node.text is None:
        return None
    try:
        return cast(node.text)
    except ValueError:
        return node.text


def guess_type(fmt, tags):
    t = set(tags)
    if "$timestamp" in t or fmt == "TIMESTAMP":
        return "timestamp"
    if "$date" in t or fmt == "DATE":
        return "date"
    if "$integer" in t or fmt == "INTEGER":
        return "integer"
    if fmt == "MONEY":
        return "decimal"
    if "$numeric" in t or fmt in ("REAL", "FIX"):
        return "double"
    if "$text" in t or "$ascii" in t or fmt == "ASCII":
        return "string"
    return None


def schema(path):
    root = ET.fromstring(read_header(path))
    fields = []
    for fh in root.iter("QvdFieldHeader"):
        tags = [s.text for s in fh.findall("Tags/String") if s.text]
        fmt = text(fh, "NumberFormat/Type")
        fields.append({
            "name": text(fh, "FieldName"),
            "noOfSymbols": text(fh, "NoOfSymbols", int),
            "bitOffset": text(fh, "BitOffset", int),
            "bitWidth": text(fh, "BitWidth", int),
            "bias": text(fh, "Bias", int),
            "numberFormat": fmt,
            "tags": tags,
            "type": guess_type(fmt, tags),
        })
    return {
        "file": path,
        "tableName": text(root, "TableName"),
        "createUtcTime": text(root, "CreateUtcTime"),
        "noOfRecords": text(root, "NoOfRecords", int),
        "recordByteSize": text(root, "RecordByteSize", int),
        "fields": fields,
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    print(json.dumps([schema(p) for p in sys.argv[1:]], indent=2, ensure_ascii=False))
