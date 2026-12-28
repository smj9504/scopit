# Scopit Repair 운영 요약 (한국어)

집주인·상가/건물 주인을 위한 수리 가이드 + 작업 사진과 가격을 공개하는 업체 디렉토리. 지역은 버지니아·메릴랜드·DC. 주소 예정: https://repair.scopit.work (claims.scopit.work와 같은 디자인, 브랜드 구슬 색만 초록).

## 무엇이 있나

| 기능 | 주소 | 비고 |
| --- | --- | --- |
| 칼럼(가이드) | `/guides/`, `/topics/<분야>/` | `src/content/articles/`의 마크다운. `date` 날짜 아침에 자동 공개 |
| 업체 디렉토리 | `/contractors/`, `/contractors/roofing/` 등 | DB에서 바로 그려서, 업체가 올리면 즉시 반영 |
| 업체 프로필 | `/contractors/<업체>/` | 작업 목록, 서비스 지역, 라이선스(+주정부 조회 링크), 문의 버튼 |
| 작업(포트폴리오) 페이지 | `/contractors/<업체>/work/<id>-<제목>/` | 사진 여러 장, 도시, 가격. 현금 작업=대략 금액(범위 가능), 보험 작업=디덕터블만 |
| 최근 작업과 가격 | `/work/`, `/work/<분야>/` | 모든 업체의 최신 작업 |
| 문의 보내기 | `/message/?to=<업체>` | 문제 분야를 그림 타일로 선택(선택사항)+직접 입력, 사진 최대 5장, 이름, 이메일·전화 중 1개 이상 필수, 선호 연락 방법(이메일/전화/문자), 연락 가능 시간 |
| 업체 가입 | `/for-contractors/join/` | 무료. 이메일 확인 링크로 로그인(비밀번호 없음) |
| 업체 계정 | `/account/` | 상태 확인, 프로젝트 추가·수정·삭제, 프로필 수정 |
| 관리자 | `/admin` | 업체 승인/거절/삭제, 라이선스 확인 날짜 기록, 프로젝트 숨기기 |

문의는 선택한 업체 1곳에만 이메일로 갑니다(사진 첨부, 답장하면 고객에게 바로 감). 고객 사진은 서버에 저장하지 않고, 문의 기록은 180일 후 자동 삭제.

## 배포 전에 해야 할 일 (2026-12-02: 1~4번 완료, Turnstile secret key는 6번에서 등록)

자세한 순서는 [DEPLOY.md](DEPLOY.md). 요약:

1. `npx wrangler login`
2. D1 데이터베이스 2개를 `--location enam`(미 동부)으로 만들고 id를 `wrangler.toml`에 넣기 → `npm run db:migrate:remote`, `npm run db:migrate:preview`
3. R2 켜고 버킷 2개 만들기(사진 저장용)
4. Turnstile 위젯 만들고 사이트 키를 `wrangler.toml`에 넣기 (이게 없으면 운영 빌드가 일부러 실패함)
5. Cloudflare Pages 프로젝트 `scopit-repair` 만들기: 루트 `repair`, 빌드 `npm run build`, 출력 `dist`, 빌드 감시 경로 `repair/*`
6. 시크릿 등록: `TURNSTILE_SECRET_KEY`, `RESEND_API_KEY`, `EMAIL_FROM`, `ADMIN_NOTIFY_EMAIL`, `ADMIN_USER`, `ADMIN_PASSWORD`, `IP_HASH_SALT`
7. Namecheap에서 `repair` CNAME 추가, `repair@scopit.work` 이메일 포워딩 추가
8. Pages Deploy hook 만들어서 GitHub 시크릿 `REPAIR_PAGES_DEPLOY_HOOK_URL`에 넣기 (매일 아침 칼럼 자동 공개용)
9. Google Search Console(이미 scopit.work 도메인 인증됨)과 Bing Webmaster Tools에 사이트맵 2개 제출

## 평소 운영

- **새 업체 가입**: 알림 메일이 오면 `/admin` → 업체 클릭 → (라이선스 번호가 있으면 주정부 조회 링크로 확인 후 "Mark license checked") → Approve. 승인 즉시 공개되고 업체에 "listing is live" 메일이 감.
- **문제 있는 작업**: `/admin/projects`에서 Hide. 즉시 사라지고, 업체는 다시 공개할 수 없음.
- **업체 삭제**: 업체 페이지에서 Remove from directory. 로그인도 끊김.
- **문의 현황**: `/admin/inquiries`는 발송 성공/실패만 보여줌(고객 개인정보는 관리자도 안 봄).

## 칼럼 하루 하나

[WRITING.md](WRITING.md) 참고. 핵심:

1. `_template.md`를 복사해서 새 파일 만들기
2. `date`를 공개할 날짜로, `status: published`
3. main에 푸시

매일 아침 6시경(미 동부) 자동 빌드가 돌아서 그날 날짜 칼럼이 공개되고, Bing(IndexNow)에 알림이 갑니다. 미리 일주일치를 써서 날짜만 다르게 넣어두면 하루에 하나씩 나갑니다. Claude에게 "repair/docs/WRITING.md 보고 다음 주 칼럼 5개 써줘"처럼 요청해도 됩니다.

**자동 작성 (2026-12-04부터):** 클라우드 예약 작업 "Scopit Repair daily guides with pictures"(https://claude.ai/code/routines/trig_01T3P6fWTf96CmNetuPBqqrU)가 매일 미 동부 새벽 1:43에 돌면서 앞으로 3일 동안 하루 2개씩 칼럼이 잡혀 있도록 모자란 만큼 써서 main에 푸시합니다. 주제는 [TOPICS.md](TOPICS.md) 순서대로(이번 계절 → 연중), 출처는 [SOURCES.md](SOURCES.md)에 기록. 글은 보통 공개 3일 전(밀린 날은 1~2일 전)에 올라오므로 `Repair guides: schedule …` 커밋에서 미리 읽어볼 수 있고, 빼고 싶으면 날짜 전에 파일을 지우거나 `status: draft`로 바꿔 푸시하면 됩니다(다음 실행이 빈자리를 채움). 주제를 바꾸려면 TOPICS.md를 고치세요.

**그림:** 모든 칼럼에 그림이 최소 1장 들어갑니다(없으면 `npm run verify` 실패). 그림은 Blender로 직접 만든 3D 그림이고, 재질·가구·조명은 상업적 사용이 무료이고 출처 표기도 필요 없는 CC0 자료(Poly Haven, ambientCG)라 저작권 문제가 없고, 목록은 `figures/library.json`, 만드는 법은 `figures/README.md`에 있습니다. 매일 자동 작성도 이 규칙을 따릅니다. 직접 찍은 현장 사진이 있으면 `public/images/guides/`에 넣고 본문에 `![사진 설명](/images/guides/파일이름.jpg "짧은 캡션")`처럼 한 줄로 넣으세요(가로 1200px 정도, 400KB 이하, 얼굴·집 번호·번호판·서류가 안 보이게). 스톡 사진과 AI 생성 이미지는 쓰지 않습니다.

카테고리: 지붕(roofing), 사이딩(siding), 거터(gutters), 누수 피해(water-damage), 배관(plumbing), 전기(electrical), 냉난방(hvac), 곰팡이(mold), 화재(fire-smoke), 벽·페인트(drywall-paint), 바닥(flooring), 창문·문(windows-doors), 주방·욕실(kitchen-bath), 데크·펜스(deck-fence), 핸디맨(handyman), 종합(general), 보험청구(insurance-claims), 유지관리(maintenance). 분야 칼럼에는 자동으로 "그 분야 업체 찾기" 박스가 붙습니다.

## ChatGPT·구글·페이스북 노출을 위해 들어간 것

- 모든 페이지: 제목/설명/canonical, Open Graph(페이스북 미리보기), 구조화 데이터(JSON-LD: Article, FAQ, Breadcrumb, 업체는 RoofingContractor/Plumber 등 LocalBusiness 타입)
- 사이트맵 2개(정적 + 업체/작업), robots.txt에서 ChatGPT·Claude·Perplexity·Google·Bing·Facebook 크롤러 명시적 허용
- `/llms.txt`, `/llms-full.txt` (AI 어시스턴트용 사이트 요약/전문), `/rss.xml`
- 칼럼마다 공유 이미지 자동 생성(분야 그림), 작업 페이지는 업체의 첫 사진이 공유 이미지
- 작업·칼럼 페이지에 페이스북 공유 버튼
- IndexNow로 새 페이지를 Bing에 바로 알림 (ChatGPT 검색이 Bing 인덱스를 씀)

## 로컬에서 보기

```bash
cd repair
cp .dev.vars.example .dev.vars
npm run db:migrate:local
npm run build
npm run preview        # http://localhost:8789, 메일(로그인 링크 포함)은 터미널에 출력
```
