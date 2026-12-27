#!/usr/bin/env python3
"""Transfer verification and IPA structure checks; never signs or installs an app."""
import argparse, hashlib, json, pathlib, plistlib, re, stat, zipfile, shutil
P = pathlib.Path
ZIP_LIMIT = 10 * 1024**3

def safe_extract(source, destination):
    destination = P(destination)
    if destination.exists() and any(destination.iterdir()):
        raise ValueError("Extraction directory must be empty")
    destination.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(source) as z:
        entries = z.infolist()
        if sum(i.file_size for i in entries) > ZIP_LIMIT:
            raise ValueError("Unexpectedly large export")
        seen = set()
        for i in entries:
            name = i.filename
            p = pathlib.PurePosixPath(name)
            if (not p.parts or p.is_absolute() or ".." in p.parts or "\\" in name
                    or ":" in name or stat.S_ISLNK(i.external_attr >> 16)):
                raise ValueError("Unsafe ZIP member: " + name)
            key = str(p).casefold()
            if key in seen:
                raise ValueError("Duplicate ZIP member: " + name)
            seen.add(key)
        for i in entries:
            p = destination.joinpath(*pathlib.PurePosixPath(i.filename).parts)
            if i.is_dir(): p.mkdir(parents=True, exist_ok=True)
            else:
                p.parent.mkdir(parents=True, exist_ok=True)
                with z.open(i) as f, p.open("wb") as out:
                    shutil.copyfileobj(f, out)
                mode = i.external_attr >> 16
                if mode & 0o111: p.chmod(p.stat().st_mode | 0o111)
    candidates = list(destination.rglob("Unity-iPhone.xcodeproj"))
    if len(candidates) != 1 or not (candidates[0] / "project.pbxproj").is_file():
        raise ValueError("Expected exactly one Unity-iPhone.xcodeproj")
    return candidates[0].parent.resolve()

def read_request(path):
    d = json.loads(P(path).read_text(encoding="utf-8-sig"))
    tag, digest = d.get("release_tag", ""), d.get("sha256", "")
    if not re.fullmatch(r"world159-ios-export-[0-9]{8}-[0-9]{6}-[a-f0-9]{8}", tag):
        raise ValueError("Invalid export release tag")
    if not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError("Invalid export SHA-256")
    if d.get("format") != 1: raise ValueError("Unexpected request version")
    return {"release_tag": tag, "sha256": digest}

def verify_hash(path, expected):
    h = hashlib.sha256()
    with P(path).open("rb") as f:
        for block in iter(lambda: f.read(1024*1024), b""): h.update(block)
    if h.hexdigest() != expected: raise ValueError("Export SHA-256 mismatch")

def inspect_ipa(path, unity):
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        if z.testzip() is not None: raise ValueError("IPA CRC check failed")
        info = [n for n in names if re.fullmatch(r"Payload/[^/]+\.app/Info\.plist",n)]
        if len(info) != 1: raise ValueError("Expected one app bundle")
        root = info[0].rsplit("/",1)[0]
        plist = plistlib.loads(z.read(info[0]))
        exe = plist["CFBundleExecutable"]
        if "/" in exe or not exe or root+"/"+exe not in names:
            raise ValueError("Executable missing")
        if "iPhoneOS" not in plist.get("CFBundleSupportedPlatforms",[]):
            raise ValueError("Not an iPhone device build")
        framework = root+"/Frameworks/UnityFramework.framework/UnityFramework"
        if unity and framework not in names: raise ValueError("UnityFramework missing")
        return {"bundle":plist["CFBundleIdentifier"],"display_name":plist.get("CFBundleDisplayName",plist.get("CFBundleName")),
                "minimum_ios":plist.get("MinimumOSVersion"), "file_count":len(names),
                "unity_framework":framework in names, "bytes":P(path).stat().st_size}

def main():
    a=argparse.ArgumentParser(); sub=a.add_subparsers(dest="cmd",required=True)
    p=sub.add_parser("request");p.add_argument("path")
    p=sub.add_parser("extract");p.add_argument("archive");p.add_argument("destination");p.add_argument("sha256")
    p=sub.add_parser("inspect");p.add_argument("ipa");p.add_argument("--unity",action="store_true")
    n=a.parse_args()
    if n.cmd=="request":
        d=read_request(n.path);print(d["release_tag"]);print(d["sha256"])
    elif n.cmd=="extract":
        verify_hash(n.archive,n.sha256);print(safe_extract(n.archive,n.destination))
    else: print(json.dumps(inspect_ipa(n.ipa,n.unity),indent=2))
if __name__=="__main__": main()
