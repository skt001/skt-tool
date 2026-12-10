# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Apple / Google パスワード CSV のマージ。

使い方:
    uv run passmerge.py input1.csv input2.csv > output.csv

仕様:
    - 出力の形式は input1 側の形式に合わせます（各ファイルの形式は
      ヘッダーで自動判定します）。
    - 比較は、意味を変えない範囲でのみ正規化してから行います。
      Apple 側の名称は「192.168.0.1 (skt001)」のように末尾に
      アカウント名が付くため、ユーザー名と完全に一致する末尾の
      括弧書きを取り除いて比較します。名称・ユーザー名は
      大文字小文字も含めて区別します（ユーザー名の大文字小文字を
      区別するサービスがあるため、同一視すると別アカウントの
      項目を消しかねません）。
      URL は同一視しません。http と https、末尾の「/」の有無、
      「www.」の有無は別の URL として扱います（スキーム名とホスト名の
      大文字小文字だけは、URI の仕様どおり区別しません）。
      出力される値そのものは、原則として元のままです。
    - 正規化後に完全に一致する項目は1つにまとめます（重複として報告します）。
    - OTPAuth は出力に含めず、対象の項目名を標準エラーに報告して削除します。
    - URL とユーザー名が同じでパスワードが異なる項目は、両方を残し、
      「競合」として標準エラーに報告します。
    - 出力は 名称 → URL → ユーザー名 の順にソートします。
    - 変換結果の CSV 本体は標準出力、報告はすべて標準エラーに出ます。
"""

import csv
import re
import sys

APPLE_COLS = ["Title", "URL", "Username", "Password", "Notes", "OTPAuth"]
GOOGLE_COLS = ["name", "url", "username", "password", "note"]


def load(path: str) -> tuple[str, list[dict]]:
    """CSV を読み、正規化した dict のリストと形式名を返す。"""
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames is None:
                print("ヘッダーが読めませんでした: %s" % path, file=sys.stderr)
                sys.exit(1)
            header = [h.strip() for h in reader.fieldnames]
            raw_rows = [
                {
                    (k.strip().lstrip("\ufeff") if k else k): (v if v is not None else "")
                    for k, v in row.items()
                }
                for row in reader
            ]
    except OSError as e:
        print(f"Error: {path}: {e}", file=sys.stderr)
        sys.exit(1)
    if "Title" in header and "OTPAuth" in header:
        rows = [
            {
                "name": r.get("Title", ""),
                "url": r.get("URL", ""),
                "username": r.get("Username", ""),
                "password": r.get("Password", ""),
                "note": r.get("Notes", ""),
                "otpauth": r.get("OTPAuth", ""),
            }
            for r in raw_rows
        ]
        return "apple", rows
    if "name" in header and "url" in header:
        rows = [
            {
                "name": r.get("name", ""),
                "url": r.get("url", ""),
                "username": r.get("username", ""),
                "password": r.get("password", ""),
                "note": r.get("note", ""),
                "otpauth": "",
            }
            for r in raw_rows
        ]
        return "google", rows
    print("形式を自動判定できませんでした: %s（ヘッダー: %s）" % (path, ",".join(header)), file=sys.stderr)
    sys.exit(1)


_TITLE_SUFFIX = re.compile(r"^(.*?)\s*\(([^()]*)\)\s*$")


def strip_title_suffix(name: str, username: str) -> str:
    """名称末尾の「 (ユーザー名)」を取り除く（Apple 形式の表記ゆれ対策）。

    括弧内がユーザー名と完全に一致する場合だけ取り除く。
    """
    m = _TITLE_SUFFIX.match(name.strip())
    if m and m.group(2).strip() == username.strip():
        return m.group(1).strip()
    return name.strip()


def canon_name(row: dict) -> str:
    return strip_title_suffix(row["name"], row["username"])


def canon_url(url: str) -> str:
    """URL の比較キー。同一視はしない。

    スキーム名とホスト名の大文字小文字だけをそろえる（URI の仕様で
    区別されない部分）。http/https、末尾の「/」、「www.」の有無、
    パスやクエリはすべて区別する。
    """
    u = url.strip()
    m = re.match(r"^([A-Za-z][A-Za-z0-9+.-]*)://([^/?#]*)(.*)$", u, re.DOTALL)
    if m:
        userinfo, separator, host = m.group(2).rpartition("@")
        authority = f"{userinfo}@{host.lower()}" if separator else host.lower()
        return "%s://%s%s" % (m.group(1).lower(), authority, m.group(3))
    return u


def exact_key(row: dict) -> tuple:
    return (
        canon_name(row),
        canon_url(row["url"]),
        row["username"].strip(),
        row["password"],
        row["note"].strip(),
    )


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("usage: uv run passmerge.py input1.csv input2.csv > output.csv", file=sys.stderr)
        return 2

    fmt1, rows1 = load(argv[1])
    fmt2, rows2 = load(argv[2])
    print("入力1: %s 形式 %d 件" % (fmt1, len(rows1)), file=sys.stderr)
    print("入力2: %s 形式 %d 件" % (fmt2, len(rows2)), file=sys.stderr)

    merged = rows1 + rows2

    # OTPAuth は報告して削除
    otp_removed = [r for r in merged if r["otpauth"]]
    for r in otp_removed:
        print("OTPAuth を削除: %s (%s)" % (r["name"], r["url"]), file=sys.stderr)
    for r in merged:
        r["otpauth"] = ""

    # 正規化後に完全一致する重複を除去（最初の出現を残す）
    seen: set[tuple] = set()
    kept_by_key: dict[tuple, dict] = {}
    unique: list[dict] = []
    dup_count = 0
    norm_dup_count = 0
    for r in merged:
        key = exact_key(r)
        if key in seen:
            dup_count += 1
            raw = (r["name"], r["url"], r["username"], r["password"], r["note"])
            kept = kept_by_key[key]
            if raw != (kept["name"], kept["url"], kept["username"], kept["password"], kept["note"]):
                norm_dup_count += 1
            continue
        seen.add(key)
        kept_by_key[key] = r
        unique.append(r)
    if dup_count:
        print(
            "重複を除去: %d 件（うち表記ゆれの正規化で一致したもの %d 件）"
            % (dup_count, norm_dup_count),
            file=sys.stderr,
        )

    # 競合の検出（正規化した URL+ユーザー名が同じでパスワードが異なる）
    by_key: dict[tuple, set] = {}
    label: dict[tuple, tuple] = {}
    for r in unique:
        k = (canon_url(r["url"]) or canon_name(r), r["username"].strip())
        by_key.setdefault(k, set()).add(r["password"])
        label.setdefault(k, (r["url"], r["username"]))
    conflicts = [label[k] for k, pw in by_key.items() if len(pw) > 1]
    for url, username in conflicts:
        print("競合（同じ URL とユーザー名でパスワードが異なる）: %s / %s" % (url, username), file=sys.stderr)

    # ソート: 名称 → URL → ユーザー名（並び順のためだけのキーで、同一視には使わない）
    unique.sort(key=lambda r: (canon_name(r), canon_url(r["url"]), r["username"].strip()))

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", newline="")
    if fmt1 == "apple":
        writer = csv.DictWriter(sys.stdout, fieldnames=APPLE_COLS)
        writer.writeheader()
        for r in unique:
            # Apple 形式の名称は「名称 (ユーザー名)」の形にする
            base = strip_title_suffix(r["name"], r["username"])
            title = "%s (%s)" % (base, r["username"]) if r["username"].strip() else base
            writer.writerow(
                {
                    "Title": title,
                    "URL": r["url"],
                    "Username": r["username"],
                    "Password": r["password"],
                    "Notes": r["note"],
                    "OTPAuth": "",
                }
            )
    else:
        writer = csv.DictWriter(sys.stdout, fieldnames=GOOGLE_COLS)
        writer.writeheader()
        for r in unique:
            writer.writerow(
                {
                    # Google 形式の名称にはアカウント名の括弧書きを付けない
                    "name": strip_title_suffix(r["name"], r["username"]),
                    "url": r["url"],
                    "username": r["username"],
                    "password": r["password"],
                    "note": r["note"],
                }
            )

    print(
        "結果: %d 件（重複 %d 件を除去、OTPAuth %d 件を削除、競合 %d 件）"
        % (len(unique), dup_count, len(otp_removed), len(conflicts)),
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
