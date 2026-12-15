#!/bin/sh
# 저장소가 생긴 뒤 한 번에: 코드 올리고 GitHub Pages 켜기
set -e
OWNER=kcg48742848-kang
REPO=skyuncle-spray
cd "$(dirname "$0")"

git add -A
git -c user.email=kcg48742848@gmail.com -c user.name=$OWNER commit -m "${1:-스카이엉클 방제 일지 웹 업데이트}" || echo "(커밋할 변경 없음)"
git remote get-url origin >/dev/null 2>&1 || git remote add origin "https://github.com/$OWNER/$REPO.git"
git push -u origin HEAD:main

echo "--- Pages 켜기 ---"
gh api -X POST "/repos/$OWNER/$REPO/pages" \
  -H "Accept: application/vnd.github+json" \
  -f 'source[branch]=main' -f 'source[path]=/' 2>&1 | head -20 || true

echo "--- 상태 ---"
gh api "/repos/$OWNER/$REPO/pages" --jq '.html_url, .status, (.source.branch + " " + .source.path)' 2>&1 | head -5 || true
