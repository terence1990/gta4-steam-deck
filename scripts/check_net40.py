#!/usr/bin/env python3
"""Check whether .NET mod DLLs only use types/methods that exist in real .NET 4.0.

Needs:  pip install dnfile
        copies of mscorlib.dll, System.dll, System.Core.dll, System.Drawing.dll and
        System.Windows.Forms.dll from the prefix:
        <prefix>/drive_c/windows/Microsoft.NET/Framework/v4.0.30319/

Usage:  python3 scripts/check_net40.py --fx <folder with those 5 DLLs> <mod folder or dll> ...

It reads the DLLs only (nothing is run). It flags references the 4.0 libraries lack,
e.g. System.Array::Empty or System.ValueTuple (.NET 4.6/4.7+). It matches method
names, not overloads, so a pass is "probably fine", not a guarantee.
Native .asi/.dll files are reported as native and need no .NET.
"""
import argparse, glob, os, sys
import dnfile

FXN = ("mscorlib", "System", "System.Core", "System.Drawing", "System.Windows.Forms")

def load_index(fx):
    idx = {}
    for n in FXN:
        pe = dnfile.dnPE(os.path.join(fx, n + ".dll"))
        for td in pe.net.mdtables.TypeDef.rows:
            k = (str(td.TypeNamespace), str(td.TypeName))
            idx.setdefault(k, set()).update(
                [str(m.row.Name) for m in (td.MethodList or [])] + [str(f.row.Name) for f in (td.FieldList or [])])
    return idx

def check(path, idx):
    try:
        pe = dnfile.dnPE(path)
    except Exception:
        return "native (no .NET needed)"
    if not getattr(pe, "net", None) or not pe.net.mdtables or not pe.net.mdtables.TypeRef:
        return "native (no .NET needed)"
    t = pe.net.mdtables
    refs = {i: str(a.Name) for i, a in enumerate(t.AssemblyRef.rows, 1)}
    bad = set()
    for tr in t.TypeRef.rows:
        sc = tr.ResolutionScope
        if sc is not None and sc.table.name == "AssemblyRef" and refs.get(sc.row_index) in FXN \
                and (str(tr.TypeNamespace), str(tr.TypeName)) not in idx:
            bad.add(f"type {tr.TypeNamespace}.{tr.TypeName}")
    for mr in t.MemberRef.rows:
        if mr.Class.table.name != "TypeRef":
            continue
        tr = mr.Class.row
        sc = tr.ResolutionScope
        if sc is not None and sc.table.name == "AssemblyRef" and refs.get(sc.row_index) in FXN:
            k = (str(tr.TypeNamespace), str(tr.TypeName))
            if k in idx and str(mr.Name) not in idx[k]:
                bad.add(f"method {k[1]}::{mr.Name}")
    return "OK on 4.0" if not bad else "NEEDS NEWER .NET: " + "; ".join(sorted(bad)[:10])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fx", required=True)
    ap.add_argument("paths", nargs="+")
    a = ap.parse_args()
    idx = load_index(a.fx)
    for root in a.paths:
        files = [root] if os.path.isfile(root) else glob.glob(root + "/**/*", recursive=True)
        for f in sorted(files):
            if os.path.isfile(f) and f.lower().endswith((".dll", ".asi", ".exe")):
                print(f"{f}: {check(f, idx)}")
    print("Note: .cs source scripts are compiled by the game with .NET 4.0's C# 4 compiler;"
          " avoid mods using C# 6+ syntax ($\"\", ?., nameof, =>-bodied members).", file=sys.stderr)

if __name__ == "__main__":
    main()
