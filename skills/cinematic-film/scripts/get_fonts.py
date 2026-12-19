#!/usr/bin/env python3
"""Fetch open-licensed fonts for any text role this machine cannot match (Linux and Windows lack the
Mac faces the looks were designed with), into <project>/fonts/<role>.ttf where the engine finds them.

  python3 get_fonts.py --project my-film            # only roles that would fall back to the system default
  python3 get_fonts.py --project my-film --force    # replace them all
  python3 get_fonts.py --project my-film --arabic   # also the Arabic faces, for a film with Arabic text

  cond -> Bebas Neue (SIL Open Font License): condensed caps for labels, numbers, stamps, captions
  hand -> Homemade Apple (Apache 2.0): handwriting for ledger entries

  ar_* -> Noto Kufi Arabic and Noto Naskh Arabic (SIL Open Font License): Arabic for every role

All come from the Google Fonts and Noto repositories on GitHub. Keep the licence notes with the project if
you share it.
"""
import argparse
import pathlib
import sys
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
UA = "cinematic-film/1.0 (+https://github.com/Moh4696/cinematic-skill)"
FONTS = {
    "cond": ("https://raw.githubusercontent.com/google/fonts/main/ofl/bebasneue/BebasNeue-Regular.ttf", "Bebas Neue", "SIL Open Font License 1.1"),
    "hand": ("https://raw.githubusercontent.com/google/fonts/main/apache/homemadeapple/HomemadeApple-Regular.ttf", "Homemade Apple", "Apache License 2.0"),
}
NOTO = "https://raw.githubusercontent.com/notofonts/notofonts.github.io/main/fonts/"
OFL = "SIL Open Font License 1.1"
AR_FONTS = {
    "ar_cond": (NOTO + "NotoKufiArabic/hinted/ttf/NotoKufiArabic-Black.ttf", "Noto Kufi Arabic Black", OFL),
    "ar_label": (NOTO + "NotoKufiArabic/hinted/ttf/NotoKufiArabic-Bold.ttf", "Noto Kufi Arabic Bold", OFL),
    "ar_mono": (NOTO + "NotoKufiArabic/hinted/ttf/NotoKufiArabic-Bold.ttf", "Noto Kufi Arabic Bold", OFL),
    "ar_labelm": (NOTO + "NotoKufiArabic/hinted/ttf/NotoKufiArabic-Regular.ttf", "Noto Kufi Arabic", OFL),
    "ar_serif": (NOTO + "NotoNaskhArabic/hinted/ttf/NotoNaskhArabic-Bold.ttf", "Noto Naskh Arabic Bold", OFL),
    "ar_hand": (NOTO + "NotoNaskhArabic/hinted/ttf/NotoNaskhArabic-Regular.ttf", "Noto Naskh Arabic", OFL),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--arabic", action="store_true", help="also fetch Arabic faces (fonts/ar_<role>.ttf)")
    a = ap.parse_args()
    from engine import resolve_typeface
    fdir = pathlib.Path(a.project) / "fonts"; fdir.mkdir(parents=True, exist_ok=True)
    notes = []
    wanted = {**FONTS, **(AR_FONTS if a.arabic else {})}
    for role, (url, name, lic) in wanted.items():
        _, desc = resolve_typeface(role, fdir)
        if not a.force and not desc.startswith("system default"):
            print(f"{role:<9} already {desc}"); continue
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            (fdir / f"{role}.ttf").write_bytes(r.read())
        print(f"{role:<9} -> fonts/{role}.ttf  ({name}, {lic})")
        notes.append(f"{role}.ttf: {name}, {lic}, from {url}")
    if notes:
        with open(fdir / "LICENSES.txt", "a") as f:
            f.write("\n".join(notes) + "\n")


if __name__ == "__main__":
    main()
