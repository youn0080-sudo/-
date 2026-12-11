#!/usr/bin/env bash
# 한입 사진 압축기 — GitHub Pages 배포 스크립트
#
# 전제: 저장소 https://github.com/youn0080-sudo/photo-press 가 이미 존재(빈 repo 가능)해야 한다.
#       (피클의 GitHub 연결에는 "저장소 생성" 권한이 없어서 저장소는 사용자가 한 번 만들어 줘야 함)
#
# 사용법:  bash repos/photo-press/deploy.sh
set -uo pipefail

OWNER="youn0080-sudo"
REPO="photo-press"
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
URL="https://${OWNER}.github.io/${REPO}/"

cd "$DIR"

if [ ! -d .git ]; then
  git init -b main
fi

git add -A
git -c user.name="$OWNER" -c user.email="${OWNER}@users.noreply.github.com" \
  commit -m "한입 사진 압축기: 안드로이드 PWA (GitHub Pages)" 2>/dev/null || echo "· 새로 커밋할 변경 없음"

if ! git remote get-url origin >/dev/null 2>&1; then
  git remote add origin "https://github.com/${OWNER}/${REPO}.git"
fi

echo "· push"
if ! GIT_TERMINAL_PROMPT=0 git push -u origin main; then
  echo "!! push 실패. 저장소가 없거나 피클 GitHub 연결이 이 저장소에 접근할 수 없습니다."
  echo "   1) https://github.com/new 에서 이름 photo-press, Public, README 없이 생성"
  echo "   2) https://github.com/apps/pickle/installations/new 에서 저장소 접근 허용"
  exit 1
fi

echo "· Pages 활성화"
PAGES_JSON='{"source":{"branch":"main","path":"/"}}'
if gh api -X POST "repos/${OWNER}/${REPO}/pages" --input - <<<"$PAGES_JSON" >/dev/null 2>&1; then
  echo "  Pages 생성 요청 접수"
elif gh api -X PUT "repos/${OWNER}/${REPO}/pages" --input - <<<"$PAGES_JSON" >/dev/null 2>&1; then
  echo "  Pages 설정 갱신"
else
  echo "  !! Pages API 권한이 없습니다(피클 GitHub 연결에 pages 권한 없음)."
  echo "     저장소 → Settings → Pages → Source: Deploy from a branch, Branch: main / (root) → Save"
fi

echo "· 공개 주소 확인 (최대 3분)"
for i in $(seq 1 36); do
  code=$(curl -s -o /dev/null -w '%{http_code}' "$URL")
  echo "  [$i] $URL -> $code"
  if [ "$code" = "200" ]; then
    echo "✓ 배포 완료: $URL"
    exit 0
  fi
  sleep 5
done

echo "! 아직 200이 아닙니다. 빌드 상태: gh api repos/${OWNER}/${REPO}/pages/builds/latest"
exit 1
