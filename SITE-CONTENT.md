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

## 문의 응답 확인 개선

- 헤더와 하단 빠른 문의 버튼을 ‘문의 남기기’로 통일했습니다.
- Google 로그인 쿠키 없이 직접 POST 응답을 먼저 확인합니다. 지연 시 같은 접수번호의 숨김 폼 전송과 nonce/origin 확인 메시지, 재시도 가능한 상태 조회로 보완합니다.
- 상태 조회 스크립트가 로드 이벤트 없이 멈춰도 다시 확인하며, 확인이 없으면 18초 후 실패로 안내하고 버튼을 복구합니다. 시트 저장 확인 없이 메인으로 보내지 않습니다.
- 자동완성 직후의 빠른 제출도 서버의 최소 대기 조건을 충족한 뒤 전송합니다. 문의 입력값은 URL에 넣지 않습니다.

## 첫 교육 인사이트 원고

- 제공받은 파이썬·데이터 분석·머신러닝 원고를 재구성해 `python-data-analysis-machine-learning`으로 발행했습니다. 홈 원고 공간의 첫 카드에 연결합니다.
- 본문은 `site-source/python-data-guide.html`, 글 정보는 `content/articles.json`, 첫 카드 순서는 `content/home-shelf.json`에서 관리합니다.
- `css/data-guide.css`와 `js/data-guide.js`의 입체 학습 지도는 다섯 단계를 클릭·터치·방향키로 전환합니다. 본문은 JavaScript 없이도 읽을 수 있습니다. 예시 숫자는 가상임을 표시했습니다.

## 문의 전송시간과 글꼴

- 상담 접수 시트 B열 `전송시간`은 서버가 문의를 받은 날짜와 시각입니다. 한국시간(Asia/Seoul), yyyy-mm-dd hh:mm:ss 형식이며 기존 문의의 시각도 그대로 유지합니다.
- `backend/consultation.gs`의 초기화 설정과 비공개 Apps Script 버전 3에 같은 열 이름·190px 너비·설명 메모를 적용했습니다.
- `css/readability.css`는 교육 원고·학습 지도·문의 입력란에 Pretendard를 명시하고 작은 설명 글씨와 줄 간격을 보완합니다.

## 자동 배포와 사이트맵

- `.github/workflows/pages.yml`은 main에 커밋할 때 페이지 생성 → 검증 → 공개 파일만 묶기 → GitHub Pages 배포를 수행합니다. 수동 실행도 가능합니다. Pages의 Source는 GitHub Actions로 설정합니다.
- 사이트맵 제출 주소: https://koreaai-sinchon.com/sitemap.xml . 루트 robots.txt에도 같은 주소를 기재합니다.
- 새 글은 content/articles.json에 추가하고 main에 저장합니다. status를 생략하거나 published로 설정하면 공개되고, draft/private는 생성·RSS·사이트맵에서 빠집니다. 삭제는 해당 항목을 제거합니다. 별도 사이트맵 편집은 필요하지 않습니다.
- 선택된 홈 원고가 삭제되거나 비공개가 되면 홈 카드도 제거됩니다. 홈 카드를 지정하려면 content/home-shelf.json의 article_slugs를 편집합니다.
- indexable: false는 공개 글을 유지하면서 noindex와 사이트맵 제외를 적용합니다. 추가 제외 경로는 content/seo.json에서 관리합니다. 빈 카테고리는 자동 제외되며 글이 생기면 다시 포함됩니다.
- 사이트맵에는 HTTPS 운영 도메인의 정규 URL 한 개만 포함합니다. 관리자/비공개/테스트/데모/백업 경로, 준비 중인 교습비 페이지와 교육용 시연 상세 페이지는 제외합니다. 이전 academy.html은 유지하면서 noindex를 적용합니다.
- lastmod는 글 자체의 JSON 변경 이력과 원고 템플릿·공통 생성기 변경 이력으로 계산합니다. 단순 빌드/체크아웃 시각으로 매번 변경하지 않습니다. Git 기록이 없는 로컬 실행은 원고의 modified 또는 date를 사용합니다. 일반 안내 페이지에는 추정 수정일을 넣지 않습니다.
- tools/prepare_pages.py는 현재 생성 목록에 있는 HTML과 assets/css/js/demos만 배포합니다. 삭제된 글의 오래된 HTML, backend, content, tools, site-source, backups는 배포 파일에 넣지 않습니다. 저장소에는 소스를 유지합니다.
- 검증: python tools/build_site.py → python tools/check_site.py → python tools/check_seo.py → python tools/prepare_pages.py → python tools/check_seo.py --artifact _site . 발행/수정/비공개/삭제 테스트는 임시 복사본에서 실행합니다.

## 메인 인터랙션

- site-source/hero.html의 큰 버튼은 /consultation/으로 연결되는 문의 남기기입니다.
- css/home-interactions.css와 js/home-interactions.js는 학습 고민 캐러셀과 교육철학 행 효과를 담당합니다. 데스크톱 2개/모바일 1개씩 4.5초 간격으로 순환하며 이전·다음·페이지·일시정지 버튼과 터치 스와이프를 지원합니다.
- 마우스 호버·키보드 탐색·터치·다른 탭 전환·화면 밖에서는 자동 넘김이 멈춥니다. 동작 줄이기 설정에서는 자동 넘김과 장식 전환을 끕니다. JS가 없어도 네 가지 고민은 그리드로 읽을 수 있습니다.
- 공유 상담 배너는 문의 남기기 버튼 한 개를 표시합니다. 문의 페이지의 별도 직접 상담 링크는 유지합니다.

## 현재 화면 개편 (2026-12-16)

- css/portal-theme.css는 전체 공개 화면을 흰색·진한 글씨·초록 포인트로 통일합니다. 이전 히어로의 어두운 덮개와 장식 배경은 제거했습니다.
- content/curriculum.json은 사용자가 제공한 이전 페이지의 과정·시간·4단계 로드맵·3단계 학습 방식입니다. tools/curriculum_sections.py가 메인의 세 과정, 실습 방식과 네 가지 로드맵을 만듭니다.
- js/curriculum.js는 탭, 키보드 이동, 포인터 기울기, 눌림·파동·순차 강조를 담당합니다. 움직임 줄이기, 화면 밖 정지, 수동 일시정지를 지원합니다.
- js/learning-demos.js는 커리큘럼과 글 안의 실제 HTML 데모를 화면 크기에 맞추고, 화면 밖·다른 탭·일시정지 상태에서는 시연을 멈춥니다.
- tools/visit_section.py의 하단 공간은 코리아AI아카데미의 물리적 교육 공간을 소개합니다. 사이트의 STACKON 이름과 구분합니다. 지도/길찾기 대신 문의 남기기 양식으로 연결합니다.
- site-source/quick-actions.html과 js/quick-actions.js는 데스크톱 우측의 대표전화·문의 남기기·맨 위 이동을 표시합니다. 모바일은 기존 하단 상담 바를 사용합니다.
- 공개 푸터의 RSS·방문 통계 설정 표시는 제거했습니다. RSS 파일과 head의 RSS 발견 링크는 유지하고, 통계 선택 변경은 개인정보 안내 페이지에서 제공합니다.
- tools/article_media.py, css/article-rich.css와 js/article-rich.js는 글의 큰 이미지·목차·읽기 진행·이미지 확대·스크롤 효과와 관련 실습 시연을 구성합니다.
- 첫 파이썬 글에는 원본 교육용 화면 5장, 직접 제작한 12초 MP4/WebM 영상, 움직이는 데이터 분석 데모와 갤러리를 넣었습니다. 모든 수치는 가상 예시입니다. 축구 기사 PDF는 이미지와 글의 배치 참고로만 사용했으며 사진·원문은 가져오지 않았습니다.
- 영상과 PNG 재생성은 tools/render_article_media.py를 사용합니다. 저작용으로 Pillow와 imageio-ffmpeg가 필요하며 일반 GitHub Pages 배포에는 설치하지 않습니다. 결과 파일은 assets/articles에 저장합니다.
