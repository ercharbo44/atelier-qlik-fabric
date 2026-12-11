#!/usr/bin/env python3
"""Reconstruit les tables du modèle de données d'un QVF Qlik Sense, sans Qlik.

USAGE ATELIER UNIQUEMENT. Le format QVF n'est pas documenté par Qlik : ce
décodeur a été écrit par rétro-ingénierie sur l'application d'exemple
(Qlik Sense 12.x, QVFFileVersion 1.43). Il peut échouer ou se tromper sur
d'autres versions. Toujours contrôler les résultats (nombres de lignes,
totaux) avant de s'en servir.

    python3 tools/qvf_to_parquet.py <fichier.qvf> <dossier_sortie> [--csv-only]

Sortie, pour chaque table du modèle (les tables système $$SysTable sont ignorées) :
    <Table>.parquet (si pyarrow est installé) et <Table>.csv
    _schema.json : tables, champs, types déduits, nombres de lignes

Principe du format (observé) :
- le fichier est une suite de pages ; des entrées nommées field_<n> et
  table_<n> pointent vers un descripteur, qui pointe vers la liste des pages ;
- field_<n> : table de symboles du champ (valeurs distinctes), compressée zlib ;
  un champ d'entiers consécutifs est stocké comme une plage (base + nombre) ;
- table_<n> : nom, lignée, nombre de champs et de lignes, puis pour chaque champ
  (id du champ, biais, largeur en bits), puis une colonne compressée par champ :
  chaque ligne y est un index de symbole sur <largeur> bits (petit-boutiste) ;
  index final = index lu + biais ; un index négatif vaut NULL ;
- les tables système relient les id de champ à leurs noms.
"""
import json
import os
import re
import struct
import sys
import zlib
from datetime import date, datetime, timedelta

QLIK_EPOCH = date(1899, 12, 30)


# ---------------------------------------------------------------- stockage
def load_entries(d):
    ents = {}
    for m in re.finditer(rb'(field|table)_(\d+)U\x00\x00\x00\{"Con', d):
        s = m.start()
        off, _ = struct.unpack('<QQ', d[s - 20:s - 4])
        ents[(m.group(1).decode(), int(m.group(2)))] = off
    if not ents:
        raise SystemExit("Aucune entrée field_/table_ trouvée : format non reconnu.")
    return ents


def pages(d, desc_off):
    o, lf = struct.unpack('<QQ', d[desc_off + 32:desc_off + 48])
    raw = d[o:o + (lf & 0xffffffff)]
    out = []
    for i in range(0, len(raw) - 15, 16):
        po, pl = struct.unpack('<QQ', raw[i:i + 16])
        if po == 0:
            break
        out.append((po, pl))
    return out


def payload(d, ents, key):
    return b''.join(d[o:o + l] for o, l in pages(d, ents[key]))


def streams(p, start=0):
    out = []
    i = p.find(b'\x78\x9c', start)
    while i >= 0:
        do = zlib.decompressobj()
        try:
            data = do.decompress(p[i:])
        except zlib.error:
            i = p.find(b'\x78\x9c', i + 2)
            continue
        out.append((i, data))
        end = len(p) - len(do.unused_data)
        nxt = -1
        for t in range(end, min(len(p) - 1, end + 24)):
            if p[t] == 0x78 and p[t + 1] in (0x9c, 0x01, 0xda, 0x5e):
                try:
                    zlib.decompressobj().decompress(p[t:t + 64])
                    nxt = t
                    break
                except zlib.error:
                    pass
        i = nxt
    return out


# ---------------------------------------------------------------- symboles
def parse_symbols(b):
    if len(b) < 8:
        return []
    n = struct.unpack('<I', b[4:8])[0]
    p = 8
    out = []

    def rstr():
        nonlocal p
        ln = b[p]
        p += 1
        if ln == 0xff:
            ln = struct.unpack('<I', b[p:p + 4])[0]
            p += 4
        s = b[p:p + ln]
        p += ln
        try:
            return s.decode('utf-8')
        except UnicodeDecodeError:
            return s.decode('latin-1')

    for _ in range(n):
        t = b[p]
        p += 1
        if t == 1:
            out.append(struct.unpack('<i', b[p:p + 4])[0]); p += 4
        elif t == 2:
            out.append(struct.unpack('<d', b[p:p + 8])[0]); p += 8
        elif t == 4:
            out.append(rstr())
        elif t == 5:
            s = rstr(); v = struct.unpack('<i', b[p:p + 4])[0]; p += 4
            out.append((v, s))
        elif t == 6:
            s = rstr(); v = struct.unpack('<d', b[p:p + 8])[0]; p += 8
            out.append((v, s))
        else:
            raise ValueError(f"type de symbole inconnu {t}")
    return out


class Field:
    def __init__(self, d, ents, fid):
        p = payload(d, ents, ('field', fid))
        st = streams(p)
        self.range = None
        self.symbols = []
        if not st:
            return
        i0, first = st[0]
        # en-tête avant le flux : [type][base]? [taille][drapeaux][taille compressée]
        if len(first) == 4 and struct.unpack('<I', p[i0 - 20:i0 - 16])[0] == 7:
            base = struct.unpack('<I', p[i0 - 16:i0 - 12])[0]
            self.range = (base, struct.unpack('<I', first)[0])
            return
        self.symbols = parse_symbols(b''.join(s for _, s in st))

    def value(self, idx):
        if idx < 0:
            return None
        if self.range:
            return self.range[0] + idx if idx < self.range[1] else None
        return self.symbols[idx] if idx < len(self.symbols) else None


# ---------------------------------------------------------------- tables
def table_meta(p):
    nl = p[0]
    name = p[1:1 + nl].decode('utf-8', 'replace')
    for k in range(1 + nl, min(len(p) - 12, 8000)):
        nf, nr, m1 = struct.unpack('<IIi', p[k:k + 12])
        if m1 != -1 or not (0 < nf < 500) or nr <= 0:
            continue
        recs = []
        for j in range(nf):
            r = p[k + 24 + 27 * j:k + 24 + 27 * (j + 1)]
            fid, bias = struct.unpack('<Ii', r[:8])
            w = r[16]
            if fid > 100000 or w > 40:
                break
            recs.append((fid, bias, w))
        if len(recs) == nf:
            return name, nr, recs, k + 24 + 27 * nf
    raise ValueError(f"métadonnées introuvables pour la table {name!r}")


def unpack(b, width, n):
    v = int.from_bytes(b, 'little')
    mask = (1 << width) - 1
    return [(v >> (i * width)) & mask for i in range(n)]


def read_table(d, ents, tid):
    p = payload(d, ents, ('table', tid))
    name, nrows, recs, end = table_meta(p)
    cols = streams(p, end)
    stored = [r for r in recs if r[2] > 0]
    if len(cols) < len(stored):
        raise ValueError(f"{name} : {len(stored)} colonnes attendues, {len(cols)} trouvées")
    idx = {}
    it = iter(cols)
    for fid, bias, w in recs:
        if w == 0:
            idx[fid] = [bias] * nrows
        else:
            raw = unpack(next(it)[1], w, nrows)
            idx[fid] = [x + bias for x in raw]
    return name, nrows, recs, idx


# ---------------------------------------------------------------- typage
def to_python(v, kind):
    if v is None:
        return None
    num, txt = (v if isinstance(v, tuple) else (v, None))
    if kind == 'date':
        return (QLIK_EPOCH + timedelta(days=int(num))).isoformat() if isinstance(num, (int, float)) else txt
    if kind == 'timestamp':
        return (datetime(1899, 12, 30) + timedelta(days=float(num))).isoformat(sep=' ') if isinstance(num, (int, float)) else txt
    if kind == 'string':
        return txt if txt is not None else (str(int(num)) if isinstance(num, float) and num.is_integer() else str(num))
    if kind == 'integer':
        return int(num) if isinstance(num, (int, float)) else None
    if kind == 'double':
        return float(num) if isinstance(num, (int, float)) else None
    return num


def infer_kind(name, values):
    vals = [v for v in values if v is not None]
    if not vals:
        return 'string'
    if any(isinstance(v, tuple) for v in vals) or any(isinstance(v, str) for v in vals):
        return 'string'
    if re.search(r'(Date|MonthYear)$', name):
        return 'timestamp' if any(isinstance(v, float) and not v.is_integer() for v in vals) else 'date'
    if all(isinstance(v, int) or (isinstance(v, float) and v.is_integer()) for v in vals):
        return 'integer'
    return 'double'


# ---------------------------------------------------------------- export
def main(qvf, out, csv_only=False):
    d = open(qvf, 'rb').read()
    ents = load_entries(d)
    os.makedirs(out, exist_ok=True)
    tables = [read_table(d, ents, tid) for (k, tid) in sorted(x for x in ents if x[0] == 'table')]
    by_name = {t[0]: t for t in tables}

    # noms des champs : $$SysTable avec ($Table, $Field, $FieldNo)
    names_field = Field(d, ents, 0)        # symboles $Field
    table_field = Field(d, ents, 1)        # symboles $Table
    fieldno = Field(d, ents, 4)            # symboles $FieldNo
    link = next(t for t in tables if t[0].startswith('$$SysTable') and {r[0] for r in t[2]} == {0, 1, 4})
    fid_name = {}
    rows = list(zip(link[3][1], link[3][0], link[3][4]))  # ($Table, $Field, $FieldNo)
    for t_i, f_i, n_i in rows:
        tname = table_field.value(t_i)
        fname = names_field.value(f_i)
        no = fieldno.value(n_i)
        no = int(no[0] if isinstance(no, tuple) else no)
        recs = by_name[tname][2]
        fid_name[recs[no - 1][0]] = fname

    fields = {}
    schema = {"source": os.path.basename(qvf),
              "method": "décodage direct du QVF (non officiel, usage atelier)",
              "tables": []}
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq
    except ImportError:
        pa = None
    for name, nrows, recs, idx in tables:
        if name.startswith('$$'):
            continue
        cols, tschema = {}, []
        for fid, bias, w in recs:
            fname = fid_name.get(fid, f"field_{fid}")
            if fid not in fields:
                fields[fid] = Field(d, ents, fid)
            raw = [fields[fid].value(i) for i in idx[fid]]
            kind = infer_kind(fname, raw)
            cols[fname] = [to_python(v, kind) for v in raw]
            tschema.append({"name": fname, "type": kind,
                            "distinct": len({c for c in cols[fname] if c is not None}),
                            "nulls": sum(c is None for c in cols[fname])})
        schema["tables"].append({"name": name, "rowCount": nrows, "fields": tschema})
        safe = re.sub(r'[^A-Za-z0-9_\-]+', '_', name)
        with open(os.path.join(out, f"{safe}.csv"), "w", encoding="utf-8", newline="") as f:
            import csv
            wr = csv.writer(f)
            wr.writerow(cols.keys())
            for r in zip(*cols.values()):
                wr.writerow(["" if v is None else v for v in r])
        if pa is not None and not csv_only:
            arrays = {}
            for c, meta in zip(cols, tschema):
                v = cols[c]
                if meta["type"] == "date":
                    arrays[c] = pa.array([date.fromisoformat(x) if x else None for x in v], pa.date32())
                elif meta["type"] == "timestamp":
                    arrays[c] = pa.array([datetime.fromisoformat(x) if x else None for x in v], pa.timestamp("us"))
                elif meta["type"] == "integer":
                    arrays[c] = pa.array(v, pa.int64())
                elif meta["type"] == "double":
                    arrays[c] = pa.array(v, pa.float64())
                else:
                    arrays[c] = pa.array(v, pa.string())
            pq.write_table(pa.table(arrays), os.path.join(out, f"{safe}.parquet"))
        print(f"{name:22s} {nrows:6d} lignes  {len(recs):3d} champs")
    with open(os.path.join(out, "_schema.json"), "w", encoding="utf-8") as f:
        json.dump(schema, f, indent=2, ensure_ascii=False)
    if pa is None and not csv_only:
        print("pyarrow absent : seuls les CSV ont été écrits (pip install pyarrow pour le Parquet)")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 2:
        sys.exit(__doc__)
    main(args[0], args[1], csv_only="--csv-only" in sys.argv)
