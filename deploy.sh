#!/usr/bin/env bash
# 한입 사진 압축기 — GitHub Pages 배포 스크립트
# 사용법: 저장소(빈 repo)가 이미 있고 피클의 GitHub 연결이 그 저장소에 접근할 수 있을 때
#   bash repos/photo-press/deploy.sh
set -euo pipefail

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
  commit -m "한입 사진 압축기: 안드로이드 PWA (GitHub Pages)" || echo "커밋할 변경 없음"

if ! git remote get-url origin >/dev/null 2>&1; then
  git remote add origin "https://github.com/${OWNER}/${REPO}.git"
fi

git push -u origin main

# GitHub Pages 활성화 (main 브랜치 루트)
gh api -X POST "repos/${OWNER}/${REPO}/pages" \
  -f 'source[branch]=main' -f 'source[path]=/' || \
  echo "Pages API 실패 → 저장소 Settings > Pages 에서 Source: Deploy from a branch / main / (root) 선택"

# 공개 주소가 살아날 때까지 확인 (최대 3분)
for i in $(seq 1 36); do
  code=$(curl -s -o /dev/null -w '%{http_code}' "$URL")
  echo "[$i] $URL -> $code"
  [ "$code" = "200" ] && { echo "배포 완료: $URL"; exit 0; }
  sleep 5
done

echo "아직 200이 아닙니다. Pages 빌드 로그를 확인하세요: gh api repos/${OWNER}/${REPO}/pages/builds/latest"
exit 1
