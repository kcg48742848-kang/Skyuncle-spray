"""스카이엉클 방제 일지 — 최초 1회 준비 스크립트.

1) 파이어베이스 이메일/비밀번호 계정 확인(없으면 만들고, 있으면 로그인)
2) 농가대장(miniapps/farmers-full.json)을 Firestore farmers 컬렉션에 올린다

비밀번호는 환경변수 SPRAY_WEB_PASSWORD 로만 받는다(금고 → 셸).
농가 개인정보는 여기서 Firestore로만 가고, 저장소나 화면에는 남기지 않는다.
"""
import json
import os
import sys
import urllib.request

KEY = "AIzaSyC12cm1FkebHJMWHuP7FpKMz7JzsYi8vec"      # 웹 API 키(공개 값)
PROJECT = "skyuncle-spray"
EMAIL = "kcg48742848@gmail.com"
PASSWORD = os.environ["SPRAY_WEB_PASSWORD"]
SRC = os.path.join(os.path.dirname(__file__), "..", "..", "..", "miniapps", "farmers-full.json")


def post(url, body, token=None):
    data = json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return {"__error": e.code, "body": json.loads(e.read().decode() or "{}")}


def sign_in_or_up():
    up = post("https://identitytoolkit.googleapis.com/v1/accounts:signUp?key=" + KEY,
              {"email": EMAIL, "password": PASSWORD, "returnSecureToken": True})
    if "idToken" in up:
        print("계정 새로 만듦 · uid =", up["localId"])
        return up["idToken"]
    err = up.get("body", {}).get("error", {}).get("message", "")
    if err == "EMAIL_EXISTS":
        si = post("https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=" + KEY,
                  {"email": EMAIL, "password": PASSWORD, "returnSecureToken": True})
        if "idToken" in si:
            print("기존 계정으로 로그인됨 · uid =", si["localId"])
            return si["idToken"]
        print("로그인 실패:", si.get("body", {}).get("error", {}).get("message"))
        return None
    print("계정 준비 실패:", err)
    return None


def normalize(f):
    """원본 데이터에서 한반도농협 줄은 열이 한 칸 밀려 있다.
    tel 자리에 단지/개인 메모, eup 자리에 도로주소, addr 자리에 전화번호가 들어 있어
    전화번호 → tel, 도로주소 → addr 로 바로잡고 면 이름은 농협으로 채운다."""
    tel = (f.get("tel") or "").strip()
    eup = (f.get("eup") or "").strip()
    addr = (f.get("addr") or "").strip()
    note = ""
    phone_like = lambda s: s.replace("-", "").isdigit() and len(s.replace("-", "")) >= 9
    if not phone_like(tel) and phone_like(addr):
        note = tel
        tel, addr = addr, eup
        eup = "한반도면" if f.get("coop") == "한반도농협" else ""
    return {
        "id": f.get("id", ""),
        "name": f.get("name", ""),
        "coop": f.get("coop", ""),
        "ok": f.get("ok"),
        "tel": tel,
        "eup": eup,
        "addr": addr,
        "ri": (f.get("ri") or "").strip(),
        "jibun": (f.get("jibun") or "").strip(),
        "crop": (f.get("crop") or "").strip(),
        "note": note,
    }


def fields(rec):
    out = {}
    for k, v in rec.items():
        if v is None or v == "":
            if k == "ok":
                out[k] = {"nullValue": None}
            continue
        if k == "ok":
            out[k] = {"doubleValue": float(v)}
        else:
            out[k] = {"stringValue": str(v)}
    return out


def main():
    token = sign_in_or_up()
    if not token:
        sys.exit(1)
    farmers = json.load(open(os.path.abspath(SRC), encoding="utf-8"))
    writes = []
    for f in farmers:
        rec = normalize(f)
        if not rec["id"]:
            continue
        writes.append({"update": {
            "name": "projects/%s/databases/(default)/documents/farmers/%s" % (PROJECT, rec["id"]),
            "fields": fields(rec),
        }})
    total = 0
    url = "https://firestore.googleapis.com/v1/projects/%s/databases/(default)/documents:commit" % PROJECT
    for i in range(0, len(writes), 150):
        chunk = writes[i:i + 150]
        r = post(url, {"writes": chunk}, token)
        if "__error" in r:
            print("올리기 실패:", r["__error"], json.dumps(r["body"])[:400])
            sys.exit(1)
        total += len(r.get("writeResults", []))
    print("농가대장", total, "건 Firestore farmers 컬렉션에 저장")


if __name__ == "__main__":
    main()
