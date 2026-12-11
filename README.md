# 한입 사진 압축기 (photo-press)

사진을 찍으면 **글씨가 읽히는 선에서 최소 용량**으로 줄여 보관하고, 여러 장을 **한 번에 카톡으로 보내는** 웹앱입니다.
안드로이드 Chrome에서 주소를 열고 **"📲 홈 화면에 앱 설치"** 를 누르면 일반 앱처럼 아이콘이 생기고, 오프라인에서도 열립니다(PWA).

- 실제 페이지: <https://youn0080-sudo.github.io/-/>  
  (저장소 이름이 `-` 로 만들어져 주소가 이렇게 나옵니다. Settings → General에서 `photo-press`로 이름을 바꾸면 <https://youn0080-sudo.github.io/photo-press/> 가 됩니다.)

## 기능

| 기능 | 설명 |
| --- | --- |
| 바로 찍기 | 카메라로 찍는 즉시 자동 압축 (긴 변 1,350px, 보통 60~120KB) |
| 보관함에서 넣기 | 수십 장을 한꺼번에 선택해서 압축 |
| 압축 모드 | 글자 선명 최소 / 초경량 흑백문서 / 깨알글씨 문서 |
| 보관함 | IndexedDB에 저장. 기기 안에서만 보관되고 서버로 올라가지 않습니다 |
| 한 번에 보내기 | 선택한 사진들을 Web Share로 카톡 등 다른 앱에 전달 |
| 오프라인 | 서비스 워커가 앱 껍데기(index/manifest/icon)를 캐시 |

## 파일 구성

```
index.html      앱 화면 (PWA 메타태그 · 설치 버튼 · 서비스 워커 등록 포함)
manifest.json   웹 앱 매니페스트 (이름, 색, 아이콘, standalone)
sw.js           서비스 워커 (네트워크 우선 + 캐시 폴백)
icon-192.png    192x192 아이콘
icon-512.png    512x512 아이콘
tools/          아이콘 생성/HTML 빌드 스크립트 (배포에는 영향 없음)
```

## 안드로이드에서 앱처럼 설치하기

1. 안드로이드 Chrome에서 <https://youn0080-sudo.github.io/-/> 열기
2. 페이지 위쪽의 **📲 홈 화면에 앱 설치** 버튼을 누르거나, 주소창 오른쪽 ⋮ 메뉴 → **앱 설치 / 홈 화면에 추가**
3. 바탕화면에 아이콘이 생기고, 앱처럼 전체 화면으로 열립니다 (오프라인에서도 실행)

## 로컬에서 확인

```bash
python3 -m http.server 8080
# http://localhost:8080/  (서비스 워커는 https 또는 localhost에서만 동작)
```

## 만든 방식

`mini-apps/photo-press/index.html`(피클 미니앱 원본)에 PWA 요소를 더해 만들었습니다.
원본이 바뀌면 `python3 tools/build_index.py`로 이 폴더의 `index.html`을 다시 만들 수 있습니다.
