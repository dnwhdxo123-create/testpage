# STACKON. 스택온 홈페이지

정적 HTML 웹사이트입니다. 관리자 페이지와 회원 인증 기능은 없습니다.

## 보존한 기존 사이트

- `academy.html`: 개편 전 첫 페이지 원본입니다. 기존 `css/style.css`, `js/main.js`, `js/content.js`, 인트로, 로드맵 효과, 데모와 연결됩니다.
- GitHub 백업 브랜치: `backup/site-before-home-2026-12-14`.
- 기존 홈페이지는 새 헤더의 `이동` 버튼으로 열립니다.

## 콘텐츠 추가

첫 배너 바로 아래의 교육 인사이트 원고 공간은 `content/home-shelf.json`에서 관리합니다. `article_slugs`가 비어 있으면 원고 없이 10개의 빈 자리를 표시합니다. 원고를 추가한 뒤 해당 글의 `slug`를 이 목록에 넣으면 홈페이지에서 표시됩니다. 이미지는 게시물에 `thumbnail`과 `thumbnail_alt`를 함께 넣어 지정할 수 있습니다. 지점별 안내는 특정 지역으로 한정하지 않으며, 현재 연결된 도메인과 별도로 관리합니다.

1. `content/articles.json`에 원고를 추가합니다. 기존 글의 `slug`, `category`, `title`, `description`, `course`, `visual`, `date`, `answer`, `sections`, `faq`, `sources` 형식을 사용합니다.
2. `python tools/build_site.py`를 실행합니다. Python 표준 라이브러리만 사용합니다.
3. `python tools/check_site.py`와 `node --check js/platform.js`, `node --check js/home.js`를 실행합니다.
4. 생성된 HTML, `sitemap.xml`, `rss.xml`, `build-manifest.json`을 함께 커밋합니다.

새 원고를 기준으로 독립 URL과 목록·분류 페이지·관련 글·사이트맵·RSS가 함께 생성됩니다. 기존 글 URL을 바꿀 때는 링크 변경과 이전 주소 보존을 별도로 검토합니다. 날짜는 실제 발행·수정 일자를 넣습니다.

## 문의 기능

- 양식은 이름·연락처·관심 분야·교육 목적을 입력받고 ‘문의 남기기’로 비공개 상담 시트 수신처에 제출합니다.
- 미리보기, 메시지 복사, 카카오톡 전달 단계와 브라우저 임시 저장을 제거했습니다. 이전 브라우저 임시 내용은 새 양식 방문 시 제거합니다.
- 전송에는 공개 웹 앱 주소를 사용하지만 수신처는 시트의 행이나 개인정보를 공개하지 않습니다. 무작위 접수번호에 대한 저장 확인 응답만 제공합니다.
- 실제 시트 기록이 확인되어야 접수 완료를 표시합니다. 전송 중 중복 클릭을 막고, 실패 후 같은 정보로 재시도하면 같은 접수번호를 사용합니다. 예약 일정 확정과 구분합니다.
- 필수 동의가 있어야 전송하며 광고 유입 정보는 별도 선택 동의 시에만 포함합니다. 개인정보를 GA4 이벤트, URL 또는 공개 저장소에 보내지 않습니다.
- 전화 문의: `tel:023138040`. 다른 페이지의 카카오톡 상담 링크는 별도 직접 문의 수단입니다.

## 실제 자료가 필요한 항목

- 과정별 확정 교습비·시간·정원·개설 일정 및 실제 등록 정보. 임의 수치를 작성하지 않았습니다.
- 수강생 이야기와 프로젝트 원본·사진의 공개 동의. 현재 프로젝트 페이지는 교육용 샘플입니다.
- 교육 운영에 관한 구체적인 보장(기술 반영 주기, 질문 응답 시간, 취업 지원 범위)은 확인 전 작성하지 않습니다.

## 검색/분석 연동

- 본문 정적 HTML, 페이지별 제목/설명/Canonical, Open Graph, Article/BreadcrumbList/Organization JSON-LD 적용.
- `sitemap.xml`, `robots.txt`, `rss.xml` 포함.
- Search Console 및 네이버 서치어드바이저 소유 확인 토큰은 제공받은 실제 값만 `<head>` 또는 인증 파일로 넣어야 합니다.
- GA4 속성: `STACKON | koreaai-sinchon.com` (569669535), 스트림 16547952068, 측정 ID `G-CCSS8VHRVR`.
- `js/analytics.js`는 통계 허용 뒤에만 Google 태그를 로드합니다. 모든 새 페이지와 보존한 기존 페이지에 적용합니다. 기본은 미수집이며, 광고 동의는 항상 거부합니다. 조회수는 허용 방문자 기준으로 측정됩니다.
- 향상된 측정은 GA4 관리 화면에서 껐습니다. `send_page_view:false`와 수동 이벤트 1회로 중복을 피하며, 페이지 주소/유입 도메인은 검색어·쿼리·해시를 제외합니다. 상담 양식/보관함을 읽거나 전송하지 않습니다.
- 분석 쿠키 30일, 통계 선택 최대 180일. 하단 ‘방문 통계 설정’에서 철회하면 향후 측정을 막고 분석 쿠키를 삭제합니다. 상담 양식의 선택 광고 유입 동의와 별개입니다.
- Google Ads 계정/캠페인/과금은 설정하지 않았습니다. 기본 동작 검사: `node tools/check_analytics.cjs`.
- 검색 순위나 색인은 보장하지 않습니다.

필수 수집 동의와 선택 광고 유입 동의는 분리되어 있습니다. 광고 동의가 없으면 UTM/광고 ID/유입 URL을 함께 보관하지 않습니다. 저장은 담당자 접수와 구분하며 실제 전달은 사용자가 카카오톡으로 진행해야 합니다. 저장 위치·제공자 이름은 요청에 따라 동의 UI에서 생략했습니다. 저장 테스트: `node tools/check_consultation.cjs`.

## 상담 시트 연동

- 방문 희망일·자유 문의 입력란과 시트의 해당 열을 제거했습니다. 서버는 15개 열로 기록합니다.
- `backend/consultation.gs`를 개인 Google Apps Script 프로젝트에 배포했습니다. 대상 시트 ID는 비공개 프로젝트 속성에만 둡니다.
- `initializeIntake` 실행을 확인했고, 보관 기한 30일이 지난 행을 정리하는 시간 단위 트리거를 설치했습니다.
- 실제 웹 앱 주소는 `content/intake.json`에 있습니다. `js/consultation-submit.js`가 전송과 저장 응답을 확인하고 `js/consultation-form.js`가 양식을 제어합니다.
- `backend/README.md`와 `tools/check_intake*.cjs`, `tools/check_inquiry_form.cjs`로 유지보수합니다.
