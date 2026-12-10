# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Apple パスワード CSV と Google パスワードマネージャー CSV の相互変換。

使い方:
    uv run passconv.py input.csv [--otp-to-note]

入力のヘッダーで形式を自動判定し、変換結果を標準出力に書きます。
    Apple : Title,URL,Username,Password,Notes,OTPAuth
    Google: name,url,username,password,note

注意:
    - Google 形式には OTPAuth の欄がありません。既定では破棄され、
      件数が標準エラーに警告として出ます。--otp-to-note を付けると
      note の末尾に "OTPAuth: <値>" として追記して保持します。
    - パスキーはどちらの CSV にも含まれません。
"""

import csv
import sys

APPLE_COLS = ["Title", "URL", "Username", "Password", "Notes", "OTPAuth"]
GOOGLE_COLS = ["name", "url", "username", "password", "note"]


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if not a.startswith("--")]
    opts = {a for a in argv[1:] if a.startswith("--")}
    if len(args) != 1 or opts - {"--otp-to-note"}:
        print("usage: uv run passconv.py input.csv [--otp-to-note]", file=sys.stderr)
        return 2
    otp_to_note = "--otp-to-note" in opts

    try:
        with open(args[0], newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames is None:
                print("ヘッダーが読めませんでした", file=sys.stderr)
                return 1
            header = [h.strip() for h in reader.fieldnames]
            rows = [
                {
                    (k.strip().lstrip("\ufeff") if k else k): (v if v is not None else "")
                    for k, v in row.items()
                }
                for row in reader
            ]
    except OSError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    if "Title" in header and "OTPAuth" in header:
        out_rows = []
        otp_dropped = 0
        for r in rows:
            note = r.get("Notes", "")
            otp = r.get("OTPAuth", "")
            if otp:
                if otp_to_note:
                    note = (note + "\n" if note else "") + "OTPAuth: " + otp
                else:
                    otp_dropped += 1
            out_rows.append(
                {
                    "name": r.get("Title", ""),
                    "url": r.get("URL", ""),
                    "username": r.get("Username", ""),
                    "password": r.get("Password", ""),
                    "note": note,
                }
            )
        cols = GOOGLE_COLS
        if otp_dropped:
            print(
                "警告: OTPAuth が %d 件ありましたが、Google 形式に欄がないため破棄しました。"
                "保持するには --otp-to-note を付けてください。" % otp_dropped,
                file=sys.stderr,
            )
    elif "name" in header and "url" in header:
        def apple_title(name: str, username: str) -> str:
            # Apple 形式の名称は「名称 (ユーザー名)」の形にする
            import re

            m = re.match(r"^(.*?)\s*\(([^()]*)\)\s*$", name.strip())
            base = m.group(1).strip() if m and m.group(2).strip() == username.strip() else name.strip()
            return "%s (%s)" % (base, username) if username.strip() else base

        out_rows = [
            {
                "Title": apple_title(r.get("name", ""), r.get("username", "")),
                "URL": r.get("url", ""),
                "Username": r.get("username", ""),
                "Password": r.get("password", ""),
                "Notes": r.get("note", ""),
                "OTPAuth": "",
            }
            for r in rows
        ]
        cols = APPLE_COLS
    else:
        print("形式を自動判定できませんでした（ヘッダー: %s）" % ",".join(header), file=sys.stderr)
        return 1

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", newline="")
    writer = csv.DictWriter(sys.stdout, fieldnames=cols)
    writer.writeheader()
    writer.writerows(out_rows)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
