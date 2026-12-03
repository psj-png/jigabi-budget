# 지갑이 (jigabi)

![test](https://github.com/psj-png/jigabi-budget/actions/workflows/test.yml/badge.svg)

**사기 전에 '이거 사면 이번 달 내 생활'을 보여주고, 산 뒤엔 남은 날을 다시 짜주는 대학생 생활비 웹앱**

<table>
<tr>
<th>① 사기 전에 미리보기</th>
<th>② 나눠 살 날 추천</th>
<th>③ 산 뒤 다시 짜기</th>
</tr>
<tr>
<td><img src="docs/screens/gif_cart.gif" width="240" alt="체크할 때마다 하루 여유와 지갑이가 바뀐다"></td>
<td><img src="docs/screens/gif_split.gif" width="240" alt="나눠 사기 추천"></td>
<td><img src="docs/screens/gif_replan.gif" width="240" alt="산 뒤 다시 짜기"></td>
</tr>
</table>

- 장바구니에서 체크하면 남은 날의 **하루 여유**와 지갑이 캐릭터가 바로 바뀐다
- 한 번에 사면 모자랄 때는 **알바비·용돈 들어오는 날에 맞춰 나눠 살 날**을 추천한다
- 그래도 샀다면 **구매 취소 → 약속 줄이기 → 비상금** 순서로 남은 날을 다시 짠다. 밥값·교통비는 먼저 줄이지 않는다

FastAPI · Jinja2 · MySQL 8.4 · Docker Compose 한 줄 실행 · 로그인 없이 바로 사용 · 테스트 135개

---

## 바로 실행하기

```bash
git clone https://github.com/psj-png/jigabi-budget.git
cd jigabi-budget
cp .env.example .env          # Windows cmd: copy .env.example .env
docker compose up --build
```

첫 실행은 DB를 만드느라 1분쯤 걸린다. 그다음 브라우저에서 연다.

- **http://localhost:8000/demo** — 예시 사람 '김대학' 씨의 화면으로 바로 둘러보기 (아무것도 저장하지 않는다). 위쪽 '따라 해 보기' 띠의 ①②③을 차례로 누르면 핵심 화면 세 개를 본다
- **http://localhost:8000** — 처음 화면부터 시작하기

[Docker Desktop](https://www.docker.com/products/docker-desktop/)이 필요하고, 8000번(웹)과 3317번(DB) 포트가 비어 있어야 한다. 막히면 [실행 자세히](#실행-자세히).

---

## 목차

1. [왜 만들었나](#왜-만들었나)
2. [처음 쓰는 순서대로 보기](#처음-쓰는-순서대로-보기)
3. [계산은 이렇게 한다](#계산은-이렇게-한다)
4. [구조](#구조)
5. [DB 설계](#db-설계)
6. [테스트](#테스트)
7. [실행 자세히](#실행-자세히)
8. [만들면서 정한 것과 어려웠던 점](#만들면서-정한-것과-어려웠던-점)
9. [아직 안 한 것과 한계](#아직-안-한-것과-한계)
10. [참고한 코드·자료](#참고한-코드자료)
11. [라이선스](#라이선스)

---

## 왜 만들었나

대학생의 한 달은 **알바비나 용돈이 들어오는 날**로 나뉜다. 돈이 들어오는 날은 정해져 있고, 그 사이에 밥값·교통비·약속은 날마다 나간다.

그런데 보통 가계부는 '쓴 돈'을 적고 나서야 상황을 알려준다. 이미 산 뒤다. 겨울이 되면 롱패딩·니트·목도리·부츠처럼 사고 싶은 게 한꺼번에 생긴다. 하나씩 보면 다 살 만해 보이지만, 같이 사면 남은 날 밥값과 교통비가 모자란다는 걸 결제 문자를 받고서야 안다. 그때 남는 건 "다음 주는 아껴야지" 같은 혼자만의 다짐뿐이다.

지갑이는 이 순서를 바꾸려고 만들었다.

1. **사고 싶은 것과 지금 내 지갑을 나란히 보여준다.** 장바구니에서 체크하는 순간, 이걸 사면 남은 날을 하루 얼마로 살아야 하는지(하루 여유)와 지갑이 캐릭터가 바뀐다. "아껴 써라"는 잔소리 대신, 지금 내 재정 상태에서 이 물건이 얼마나 무거운지를 숫자로 보여준다.
2. **보여주는 데서 그치지 않고 해결 방법을 같이 낸다.** 한 번에 사면 모자랄 때는 알바비 들어오는 날에 맞춰 나눠 살 날을 추천한다. 이미 샀다면 구매 취소 → 약속 줄이기 → 비상금 순서로 남은 날을 다시 짠다.
3. **혼자 고민하지 않고 지갑이와 의논한다.** "술자리는 1차만 갈게", "3만 원은 모아 두고 싶어"처럼 말하면 지갑이가 도시락 날과 줄일 수 있는 약속 안에서 방법을 골라 준다. 어떤 약속이 중요한지는 내가 정하고, 계산은 앱이 정확하게 한다.

사기 전에 보고, 모자라면 나눠 사고, 그래도 샀다면 지갑이와 의논해서 다시 짠다. 이걸 반복하면서 무조건 참는 절약이 아니라 **내 상황에 맞춰 사는 소비 습관**이 생기도록 돕는 것이 목표다. 기록은 하루 한 번 밤에 통장 잔액만 적으면 되고, 나머지는 앱이 계산한다.

지키는 원칙은 하나다. **사고 싶은 것은 '여유 돈'에서만 나가고, 밥값·교통비(최소 생활비)는 앱이 먼저 줄이지 않는다.**

**누구를 위한 앱인가**: 매달 정해진 날 알바비·용돈이 들어오고, 학교·알바처럼 요일마다 가는 곳이 정해져 있어서 밥값·교통비가 날마다 다른 대학생. 체크카드·계좌이체만 다룬다.

### 화면에 나오는 말

| 말 | 뜻 |
|---|---|
| 기간 | 돈 들어오는 날(예: 알바비 25일)부터 다음 그날 전날까지 |
| 최소 생활비 | 밖에서 먹는 끼니 + 그날 가는 곳의 왕복 교통비 (집에서 먹는 끼니는 0원) |
| 여유 돈 | 쓸 수 있는 돈 − 고정지출 − 약속 − 최소 생활비 |
| 하루 여유 | 여유 돈 ÷ 남은 날 (100원 아래 버림) |
| 오늘 쓸 수 있는 돈 | 오늘의 최소 생활비 + 하루 여유 + 오늘 약속 (0 아래면 0원) |

금액은 모두 원 단위 정수이고, 한 칸에 10억 원까지 적을 수 있다.

### 지갑이

<img src="docs/screens/gif_characters.gif" width="880" alt="지갑이 다섯 단계: 빵빵, 든든, 홀쭉, 텅텅, 나방">

지갑이는 이 서비스를 위해 새로 만든 캐릭터다. 지갑 위로 삐져나온 지폐가 머리숱처럼 줄어들어서, 작게 봐도 모양만으로 지금 지갑 상태를 알 수 있다. 하루 여유를 사용자가 정한 '넉넉 기준'(기본 10,000원)과 비교해서 다섯 단계로 바뀌고, 홈·장바구니·약속·채팅 어디서나 같은 계산으로 움직인다.

| 단계 | 하루 여유 (넉넉 기준 10,000원) | 지갑이 | 홈에 나오는 말 |
|---|---|---|---|
| 빵빵 | 10,000원 이상 | 지폐가 가득, 두 팔을 번쩍 든다 | 오늘은 좀 써도 돼요 |
| 든든 | 5,000원 이상 | 지폐 몇 장, 웃으며 통통 튄다 | 이대로면 괜찮아요 |
| 홀쭉 | 1,000원 이상 | 마지막 한 장, 식은땀 | 조금씩 아껴볼까요? |
| 텅텅 | 0원 이상 | 지폐가 없고 "텅 텅" 메아리만 | 최소 생활비만 남았어요 |
| 나방 | 0원 미만 (최소 생활비를 건드린다) | 바닥에 뻗고 나방이 날아든다 | 다시 짜보자… |

---

## 처음 쓰는 순서대로 보기

처음 쓰는 사람이 지나가는 순서대로 화면을 놓았다. 예시는 모두 `db/seed.sql`의 김대학 씨(10월 31일, 토요일)다.
**AI** 표시가 붙은 것은 `.env`에 OpenAI API 키가 있을 때만 보인다. 키가 없어도 나머지는 모두 된다.

### 1. 시작하기

<table><tr>
<td width="270" valign="top"><img src="docs/screens/gif_start.gif" width="250" alt="쓰는 순서대로 소개 세 장"></td>
<td valign="top">
<p>처음 열면 <b>쓰는 순서대로 소개 세 장</b>이 나온다. 한 장에 그림 하나, 할 일 하나다.</p>
<ol>
<li>내 돈부터 알려 주세요 (잔액·돈 들어오는 날·가는 곳)</li>
<li>사고 싶은 걸 담아 보세요 (사면 지갑이가 어떻게 되는지)</li>
<li>밤에 잔액만 적어 주세요 (모자라면 남은 날을 다시 짠다)</li>
</ol>
<p>가입이나 로그인 없이 마지막 장에서 바로 시작한다.</p>
<ul>
<li><b>[예시로 먼저 해 보기]</b>: 예시 사람 화면으로 둘러본다. 위쪽 <b>'따라 해 보기' 띠</b>(① 4개 체크 ② 나눠 사기 ③ 약속 미리보기)가 어디부터 누를지 알려 준다. 저장하려고 하면 '내 걸로 시작할까요?'가 뜬다</li>
<li><b>[내 걸로 시작하기]</b>: 첫 설정으로 간다</li>
</ul>
<p>기록은 이 브라우저의 익명 쿠키 하나에 묶인다. 그래서 한 번 시작한 브라우저는 다음부터 바로 내 홈이 열린다.</p>
</td>
</tr></table>

### 2. 첫 설정 5단계

<table><tr>
<td width="270" valign="top"><img src="docs/screens/gif_setup.gif" width="250" alt="첫 설정 1/5~5/5와 기간 고르기"></td>
<td valign="top">
<ol>
<li>지금 통장 잔액</li>
<li>돈 들어오는 날 (알바비 25일, 용돈 1일 …). 아래에 "알바비 날(25일)마다 한 달을 나눠요 · 11/27 ~ 12/24"처럼 기간이 어떻게 나뉘는지 보여준다</li>
<li>매달 나가는 고정비 (통신비, 구독 …)</li>
<li>매주 가는 곳 (학교 월~금, 끼니 2끼 × 6,000원, 왕복 교통비 3,100원 …)</li>
<li>확인: 첫날 홈과 똑같은 계산으로 여유 돈·하루 여유·지갑이 단계를 미리 보여준다</li>
</ol>
<p>모든 칸에 예시 값이 채워져 있어서 [다음]만 눌러도 끝까지 간다.</p>
<p>한 달을 어디서 나눌지는 앱이 정한다(금액이 가장 큰 수입의 날). 5/5의 기간 줄을 누르면 <b>달력으로 기간을 보면서</b> 다른 수입 날로 바꿀 수 있다.</p>
</td>
</tr></table>

### 3. 홈: 오늘 쓸 수 있는 돈

<table><tr>
<td width="270" valign="top"><img src="docs/screens/02_home.png" width="250" alt="홈"></td>
<td valign="top">
<p>홈에는 <b>오늘 쓸 수 있는 돈</b> 하나만 크게 보여준다. 김대학 씨는 오늘 알바 가는 날이라 교통비 3,100원 + 하루 여유 8,900원 = <b>12,000원</b>, 지갑이는 <b>든든</b>이다.</p>
<p>[자세히 보기]를 누르면 알바비 날까지 남은 돈 534,200원이 고정지출·약속·최소 생활비·여유 돈으로 어떻게 나뉘는지 막대 하나로 보여준다.</p>
<p>하루 여유가 마이너스여서 계산이 0 아래로 내려가면 <b>0원</b>으로 보여주고 "하루 여유가 −○원이라 쓸 수 있는 돈이 없어요"를 붙인다.</p>
<p>오른쪽 아래 지갑이 버튼은 지갑이 채팅이다 (<a href="#8-지갑이에게-물어보기-ai">8번</a>).</p>
<p>첫 설정을 막 끝낸 사람의 홈에는 <b>'처음 할 일' 카드</b>가 하나 더 있다. 내 돈 알려 주기(끝) → 사고 싶은 것 담기 → 약속 넣기 → 오늘 밤 잔액 적기. 담은 물건·약속·밤 잔액 기록이 생기면 저절로 체크되고, 다 하거나 ×로 닫으면 사라진다.</p>
</td>
</tr></table>

### 4. 약속 넣기

<table><tr>
<td width="270" valign="top"><img src="docs/screens/gif_appt.gif" width="250" alt="11/13을 눌러 약속을 넣기 전에 미리보기"></td>
<td valign="top">
<ul>
<li>한 달 달력에서 날을 누르면 그날 아래에서 바로 약속을 넣는다. 파란 띠는 이번 기간 남은 날, 점은 초록이 수입(알바비·용돈), 주황이 약속, 보라 마름모가 구매 예정(나눠 사기로 정한 날)</li>
<li>고른 날 칸에는 그날 들어오는 돈·살 것·약속이 한 줄씩 나온다 (11/25: 알바비 +420,000원 · 기간 시작)</li>
<li>금액을 고르면 넣기 전에 하루 여유가 얼마나 줄어드는지 먼저 보여준다 (11/13 금 50,000원 + 교통비 3,100원 → 8,900 → 6,800원)</li>
<li>학교·알바를 안 가는 날이면 교통비 체크가 켜진 채로 시작한다. 가는 날은 교통비가 이미 최소 생활비에 들어 있다</li>
</ul>
</td>
</tr></table>

### 5. 사고 싶은 것 담기

<table><tr>
<td width="270" valign="top"><img src="docs/screens/gif_capture.gif" width="250" alt="쇼핑 화면 캡처를 올리면 이름과 가격이 채워진다"></td>
<td valign="top">
<p><b>캡처로 담기 (AI)</b>: 쇼핑 앱에서 상품 화면을 캡처해 올리면 상품 이름과 지금 낼 가격(할인 뒤, 배송비 빼고)을 칸에 채워 준다. 맞는지 보고 [추가]를 누른다. 캡처는 저장하지 않는다.</p>
<p>키가 없으면 이름과 가격을 직접 적는다. 필요한 날(예: 12/1까지)을 적어 두면 나눠 사기가 그 날짜를 지킨다.</p>
</td>
</tr><tr>
<td width="270" valign="top"><img src="docs/screens/gif_chat_shop.gif" width="250" alt="무신사에서 찾기"></td>
<td valign="top">
<p><b>무신사에서 찾기 (AI)</b>: "15만 원 아래 겨울 코트"처럼 말하면 musinsa.com 안에서만 웹 검색해서 4개까지 골라 준다.</p>
<ul>
<li>예산은 앱이 계산해서 준다: 사도 든든을 지키는 금액</li>
<li>상품마다 '사면 홀쭉'처럼 산 뒤의 단계가 붙는다</li>
<li>사이트를 직접 긁지 않고, 검색에서 실제로 본 페이지만 카드로 보여준다. 하루 20번까지</li>
</ul>
</td>
</tr></table>

### 6. 사기 전에 미리보기와 나눠 사기

<table><tr>
<td width="270" valign="top"><img src="docs/screens/gif_cart.gif" width="250" alt="체크할 때마다 하루 여유와 지갑이 단계가 바뀐다"></td>
<td valign="top">
<p>장바구니에서 <b>체크한 것만</b> 샀다고 치고 다시 계산한다. 하나씩 체크하면 하루 여유가 8,900 → 1,400 → −600 → −1,800 → <b>−6,500원</b>으로 내려가고 지갑이가 든든 → 홀쭉 → <b>나방</b>이 된다.</p>
<p>최소 생활비를 건드리면 "최소 생활비를 161,900원 건드려요 · 알바 약 37시간"처럼 <b>모자란 돈이 알바 몇 시간 어치인지</b>도 보여준다.</p>
<p>체크카드라 가진 돈보다 많이는 살 수 없다. 고른 것이 지금 통장 잔액보다 많으면 [살게요] 대신 "지금 통장에 약 284,200원 있어요. 386,000원어치는 한 번에 살 수 없어요"가 나오고 나눠 사기를 권한다.</p>
</td>
</tr><tr>
<td width="270" valign="top"><img src="docs/screens/gif_split.gif" width="250" alt="나눠 사기 추천"></td>
<td valign="top">
<p><b>[나눠 사기 추천 보기]</b>: 물건마다 이번 기간·다음 기간·그다음 기간 중 언제 살지, 모든 경우를 따져서 고른다.</p>
<ol>
<li>나방이 나오지 않고, 필요한 날 전에 산다. 지금 살 것은 지금 통장 잔액 안에서</li>
<li>모든 기간이 홀쭉 이상</li>
<li>더 일찍 사는 쪽</li>
<li>가장 빠듯한 기간이 덜 빠듯한 쪽</li>
</ol>
<p>김대학 씨는 니트·목도리·부츠는 지금(이번 기간 홀쭉), 12/1까지 필요한 롱패딩은 11/25 알바비 들어온 뒤(다음 기간 든든)로 나온다.</p>
</td>
</tr></table>

### 7. 그래도 샀다면: 다시 짜기

<table><tr>
<td width="270" valign="top"><img src="docs/screens/gif_replan.gif" width="250" alt="3개를 산 뒤 다시 짜기"></td>
<td valign="top">
<p>[그래도 지금 살게요]로 사서 여유 돈이 0 아래로 내려가면, 모자란 돈을 이 순서로 메운다.</p>
<ol>
<li><b>구매 취소</b>: 산 날 빼고 7일 안이면 사기 전으로</li>
<li><b>약속 줄이기</b>: 앞으로 있을 약속을 1/3씩 줄이자고 제안한다 (칸에서 고칠 수 있다)</li>
<li><b>비상금에서 빌리기</b>: 그래도 남으면 빌리고 다음 기간 첫날 갚는다</li>
</ol>
<p>[이렇게 할게요]를 누르기 전까지는 아무것도 바뀌지 않고, 누른 뒤에도 되돌릴 수 있다.</p>
</td>
</tr><tr>
<td width="270" valign="top"><img src="docs/screens/gif_chat_cut.gif" width="250" alt="술자리는 1차만 → 지갑이가 약속 줄이기와 도시락 날을 골라 모자란 돈을 메운다"></td>
<td valign="top">
<p><b>지갑이랑 이야기해 보기 (AI)</b>: 어떤 약속이 중요한지는 사용자만 안다. 그래서 "술자리는 1차만 갈게"처럼 줄여도 되는 약속을 말하면, 지갑이가 그 약속과 도시락 날(점심을 싸 가는 날) 안에서 메울 방법을 골라 준다.</p>
<p>앱이 다시 확인해서 약속마다 1/3 넘게 줄이지 않는다. 그래도 남는 돈만 다시 짜기에서 비상금으로 메운다.</p>
</td>
</tr></table>

### 8. 지갑이에게 물어보기 (AI)

<table><tr>
<td width="270" valign="top"><img src="docs/screens/gif_stage.gif" width="250" alt="사기 전 든든, 3개 산 뒤 나방"></td>
<td valign="top">
<p>채팅 맨 위의 지갑이는 홈과 같은 계산이라 <b>지갑 상태를 따라 바뀐다</b>. 사기 전에는 든든 지갑이가 "지금 하루 여유 8,900원"을, 옷 3개를 산 뒤에는 나방 지갑이가 "산 것 때문에 이번 기간 42,900원이 모자라요"를 보여준다.</p>
</td>
</tr><tr>
<td width="270" valign="top"><img src="docs/screens/gif_chat_plan.gif" width="250" alt="계획 짜기"></td>
<td valign="top">
<p><b>계획 짜기</b>: "3만 원은 모아 두고 싶어"처럼 말하면 도시락 날과 모아 둘 돈을 골라 계획을 제안한다. 적용하면 홈에 바로 반영되고 되돌릴 수 있다.</p>
<p><b>AI를 쓰는 원칙</b>: 숫자는 앱이 계산하고, AI는 앱이 준 선택지(도시락으로 바꿀 수 있는 날, 모아 둘 수 있는 최대 금액, 줄일 수 있는 약속) 안에서 고르기만 한다. 화면의 하루 여유는 모두 앱이 다시 계산한 값이다. 끼니를 거르라는 제안은 하지 않고, 저장은 사용자가 버튼을 눌러야 한다.</p>
</td>
</tr></table>

### 9. 하루 끝: 밤 잔액 적기

<table><tr>
<td width="270" valign="top"><img src="docs/screens/gif_night.gif" width="250" alt="잔액을 몰라도 쓴 돈만 적으면 계산해 준다"></td>
<td valign="top">
<p>하루 한 번, 밤에 <b>통장 잔액만</b> 적는다. 쓴 돈은 앱이 거꾸로 계산한다.</p>
<ul>
<li>쓴 돈 중 그날 최소 생활비·약속을 넘은 만큼만 여유 돈에서 빠진다</li>
<li>잔액을 모르면 [오늘 쓴 돈]에 쓴 돈만 적는다. 5,000원을 적으면 "그럼 지금 279,200원이겠네요"로 확인받고, "7,000원 남겼어요 · 내일 쓸 수 있는 돈 12,300원"을 보여준다</li>
<li>며칠 빼먹어도 다음에 적을 때 한꺼번에 맞춘다. 어젯밤 것을 깜빡했으면 [어젯밤 것 적기]</li>
<li>체크카드·계좌라 잔액은 0원 이상만 받는다. 적은 쓴 돈이 통장에 있던 돈보다 많으면 "잔액을 직접 적어 주세요"로 잔액을 바로 적게 한다</li>
</ul>
</td>
</tr></table>

### 10. 설정과 지난 기간 돌아보기

<table><tr>
<td width="270" valign="top"><img src="docs/screens/10_history.png" width="250" alt="지난 기간 돌아보기"></td>
<td valign="top">
<ul>
<li><b>지난 기간 돌아보기</b>: 기간마다 쓴 돈, 잔액을 적은 날 수, 날마다 막대, 그 기간에 산 것</li>
<li><b>설정</b>: 돈 들어오는 날·고정비·가는 곳·시급·비상금·넉넉 기준을 고친다. 가는 곳을 고치면 오늘부터 새 줄로 들어가서 지난 날 계산은 바뀌지 않는다</li>
<li><b>데이터 지우기</b>: 내 기록과 쿠키를 모두 지운다</li>
</ul>
</td>
</tr></table>

---

## 계산은 이렇게 한다

화면의 숫자가 어디서 나오는지 김대학 씨로 따라가 본다. 계산 규칙 전체(R1~R23)와 확인용 숫자는 [docs/rules.md](docs/rules.md)에 있고, 아래 숫자는 모두 테스트가 지킨다.

**김대학 씨**
- 학교: 월~목, 학식 2끼 × 6,000원 + 왕복 3,100원 → 학교 가는 날 최소 생활비 15,100원
- 알바: 토·일, 끼니는 집에서, 왕복 3,100원 → 알바 가는 날 3,100원
- 용돈 매달 1일 250,000원, 알바비 매달 25일 420,000원 (알바비 날이 기간 시작)
- 고정지출 43,900원(통신비 5일, 음악 구독 12일), 11/7 동기 술자리 30,000원, 비상금 100,000원
- 10/30(금) 잔액 290,000원으로 시작, 그날 밤 5,800원 씀

**기간**: 10/30 ~ 11/24. 10/31 아침 기준 남은 날 25일

| 항목 | 계산 | 값 |
|---|---|---|
| 쓸 수 있는 돈 | 시작 잔액 290,000 + 11/1 용돈 250,000 | 540,000 |
| 최소 생활비 (10/31~11/24) | 학교 14일 × 15,100 + 알바 8일 × 3,100 + 그 외 3일 × 0 | 236,200 |
| 여유 돈 (10/30) | 540,000 − 고정지출 43,900 − 약속 30,000 − 최소 생활비 236,200 | 229,900 |
| 여유 돈 (10/31) | 229,900 − (10/30 밤 쓴 돈 5,800 − 그날 최소 생활비 0) | 224,100 |
| 하루 여유 | 224,100 ÷ 25 = 8,964 → 100원 아래 버림 | 8,900 (든든) |
| 오늘(토) 쓸 수 있는 돈 | 알바 교통비 3,100 + 하루 여유 8,900 | 12,000 |

**장바구니** (롱패딩 189,000 · 니트 49,000 · 목도리 29,000 · 부츠 119,000)

| 체크한 것 | 계산 | 하루 여유 |
|---|---|---|
| 롱패딩 하나 | (224,100 − 189,000) ÷ 25 = 1,404 | 1,400 (홀쭉), 알바 18시간 |
| 4개 다 (386,000) | (224,100 − 386,000) ÷ 25 = −6,476 → 내림 | −6,500 (나방), 최소 생활비 161,900원 침범, 알바 37시간. 지금 잔액 284,200원보다 많아서 [살게요]는 막힘 |
| 나눠 사기: 지금 3개 (197,000) | (224,100 − 197,000) ÷ 25 = 1,084 | 1,000 (홀쭉) |
| 나눠 사기: 11/25 롱패딩 | 다음 기간 여유 돈 (389,900 − 189,000) ÷ 30 = 6,696 | 6,600 (든든) |

**다시 짜기** (롱패딩·니트·목도리 267,000을 한 번에 산 경우)

| 단계 | 계산 | 모자란 돈 |
|---|---|---|
| 산 뒤 | 224,100 − 267,000 | 42,900 |
| 약속 줄이기 | 11/7 술자리 30,000의 1/3 = 10,000 | 32,900 |
| 비상금 | 32,900 빌리고 11/25에 갚음 | 0 (텅텅) |
| 다음 기간 | (389,900 − 32,900) ÷ 30 | 하루 여유 11,900 |

지갑이랑 이야기해서 메우면 술자리 10,000원에 도시락 날(하루 6,000원)이 더해진다. 도시락 2일이면 22,000원을 메우고 남은 20,900원만 비상금에서 빌린다. 도시락 6일이면 10,000 + 36,000 = 46,000원으로 다 메워서 비상금을 쓰지 않고, 남는 3,100원은 여유 돈으로 돌아간다 (하루 여유 3,100 ÷ 25 → 100원, 텅텅).

---

## 구조

| 부분 | 쓴 것 | 이유 |
|---|---|---|
| 서버 | Python 3.13, FastAPI | 폼 처리와 화면 렌더링이 간단하다 |
| 화면 | Jinja2 서버 렌더링, CSS | 자바스크립트 파일 없이 form과 링크로 움직인다. 휴대폰에서 가볍다 |
| DB | MySQL 8.4, PyMySQL | ORM 없이 SQL을 직접 쓴다 (어떤 쿼리가 나가는지 코드에서 바로 보이게) |
| 실행 | Docker Compose | 한 줄로 DB와 웹이 같이 뜬다 |
| AI (선택) | OpenAI API | 캡처 읽기, 무신사 검색, 계획 고르기 |

```mermaid
flowchart LR
    B[브라우저<br>쿠키 jigabi_id] -->|"GET /cart?item=1&item=2"| M[main.py<br>라우트]
    M --> C[cart.py<br>화면 값 모으기]
    C --> Q[queries.py<br>SQL]
    Q --> D[(MySQL)]
    C --> K[calc.py<br>계산만]
    C --> M
    M -->|Jinja2| T[templates/cart.html]
    T --> B
```

계산(`calc.py`)과 SQL(`queries.py`)을 나눠서, 계산 함수는 DB 없이 테스트하고 화면 숫자는 seed DB로 따로 테스트한다. 저장할 때는 화면 모듈이 여러 쿼리를 **한 트랜잭션**으로 묶는다 (예: 나눠 사기 저장 = 산 것 3개 + 계획 1개를 한 번에 commit, 중간에 실패하면 전부 rollback).

<details>
<summary>폴더 구조</summary>

```
app/
  main.py        주소(라우트)마다 화면을 고르고 폼을 받는다
  calc.py        계산만 한다. DB를 모르고 값만 받아서 계산
  queries.py     SQL을 모아 둔 곳 (commit은 부르는 쪽이 한다)
  home.py        홈 화면 값 (queries로 읽고 calc로 계산)
  balance.py     밤 잔액 적기와 쓴 돈 계산
  cart.py        장바구니 미리보기
  split.py       나눠 사기
  purchase.py    산 것·구매 취소·나눠 사기 저장을 한 트랜잭션으로
  replan.py      다시 짜기
  setup.py       첫 설정 폼 검사, 미리보기, 저장
  settings.py    설정 바꾸기, 지난 기간 돌아보기
  ai.py          OpenAI 호출
  shop.py        무신사 찾기 채팅
  plan.py        계획 짜기·채팅으로 줄이기
  templates/     화면 (Jinja2)
  static/        CSS, 글꼴
db/
  schema.sql     테이블 12개
  seed.sql       예시 사람 김대학 씨
  make_synth.py  인덱스 실험용 합성 데이터 (100명, 학기·4년)
  bench_index.py 인덱스 전후 비교 스크립트
docs/
  rules.md       계산 규칙과 확인용 숫자
  bench.md       인덱스 실험 결과
  screens/       README 화면
tests/           pytest
```

</details>

---

## DB 설계

### 테이블 12개

| 테이블 | 한 줄 | 쌓이는 정도 |
|---|---|---|
| `users` | 사람 하나. 쿠키 익명 ID(`public_id`), 넉넉 기준, 시급, 비상금 | 사람당 1 |
| `routines` · `routine_days` | 매주 가는 곳과 요일. 고치면 새 줄을 넣고 예전 줄은 `end_date`로 끝낸다 | 사람당 몇 줄 |
| `incomes` | 돈 들어오는 날. `is_main`이 기간 시작 | 사람당 몇 줄 |
| `fixed_costs` | 매달 나가는 돈 | 사람당 몇 줄 |
| `appointments` | 약속 (금액 + 교통비) | 한 달 몇 줄 |
| `wish_items` | 장바구니. `status`가 담음 → 계획 → 산 것 → 구매 취소로 바뀐다 | 한 달 몇 줄 |
| `balance_logs` | 밤 잔액. 하루 한 줄 | **가장 많이 쌓인다** (사람당 1년 365줄) |
| `periods` | 기간과 시작 잔액, 갚을 비상금 | 한 달 1줄 |
| `loans` | 비상금에서 빌린 돈 | 가끔 |
| `chat_messages` | 지갑이 채팅. 하루 20번 제한을 여기서 센다 | AI를 쓰면 많이 |
| `plan_changes` | 계획 짜기로 바꾼 것 (도시락 날, 모아 두기) | 가끔 |

```mermaid
erDiagram
    users ||--o{ routines : "가는 곳"
    routines ||--|{ routine_days : "요일"
    users ||--o{ incomes : "들어오는 돈"
    users ||--o{ fixed_costs : "고정비"
    users ||--o{ appointments : "약속"
    users ||--o{ wish_items : "장바구니"
    users ||--o{ balance_logs : "밤 잔액"
    users ||--o{ periods : "기간"
    users ||--o{ loans : "비상금 빌림"
    users ||--o{ chat_messages : "지갑이 채팅"
    users ||--o{ plan_changes : "바꾼 계획"
```

<details>
<summary>칼럼까지 보기 (ERD 전체)</summary>

```mermaid
erDiagram
    users {
        INT user_id PK
        CHAR public_id UK "쿠키 익명 ID"
        INT comfort_daily "넉넉 기준"
        INT hourly_wage
        INT emergency_fund "비상금"
        DATETIME created_at
    }
    routines {
        INT routine_id PK
        INT user_id FK
        VARCHAR name
        INT round_trip_fare
        TINYINT meals_out
        INT meal_price
        DATE start_date "고치면 새 줄"
        DATE end_date "예전 줄은 어제로"
    }
    routine_days {
        INT routine_id PK, FK
        TINYINT weekday PK "0=월"
    }
    incomes {
        INT income_id PK
        INT user_id FK
        VARCHAR name
        TINYINT day_of_month
        INT amount
        BOOLEAN is_main "기간 기준"
        INT main_user UK "VIRTUAL, 주 수입 하나만"
    }
    fixed_costs {
        INT fixed_id PK
        INT user_id FK
        VARCHAR name
        TINYINT day_of_month
        INT amount
    }
    appointments {
        INT appt_id PK
        INT user_id FK
        DATE appt_date
        VARCHAR title
        INT amount
        INT transport_fare
    }
    wish_items {
        INT item_id PK
        INT user_id FK
        VARCHAR name
        INT price
        DATE need_by
        VARCHAR url "무신사 링크"
        ENUM status "wish planned bought returned"
        DATE planned_date
        DATE bought_date
        DATE received_date
        DATE returned_date
    }
    balance_logs {
        INT log_id PK
        INT user_id FK "UK(user_id, log_date)"
        DATE log_date
        INT balance
        INT income_in
        INT spent "계산해 저장"
    }
    periods {
        INT period_id PK
        INT user_id FK "UK(user_id, start_date)"
        DATE start_date
        DATE end_date
        INT opening_balance
        INT repay_amount
    }
    loans {
        INT loan_id PK
        INT user_id FK
        DATE borrowed_on
        INT amount
    }
    chat_messages {
        INT message_id PK
        INT user_id FK "IDX(user_id, chat_day)"
        DATE chat_day
        ENUM role
        ENUM mode "shop plan"
        VARCHAR content
        JSON items_json
        JSON plan_json
        TINYINT applied
        DATETIME created_at
    }
    plan_changes {
        INT change_id PK
        INT user_id FK "UK(user_id, day, kind)"
        DATE day
        ENUM kind "meal save"
        INT amount
        VARCHAR note
        DATETIME created_at
    }
```

</details>

### 제약과 설계 결정

| 무엇 | 어떻게 | 왜 |
|---|---|---|
| 주 수입은 한 사람에 하나 | 생성 칼럼 `main_user INT AS (IF(is_main, user_id, NULL)) VIRTUAL` + `UNIQUE` | 주 수입 줄만 `user_id`를 갖고 나머지는 NULL. UNIQUE는 NULL을 여러 개 허용하므로 '사람마다 is_main=TRUE는 한 줄'이 된다. STORED 생성 칼럼은 `ON DELETE CASCADE` 외래키가 걸린 칼럼을 쓸 수 없어서 VIRTUAL로 했다 |
| 같은 기간이 두 번 생기지 않게 | `periods UNIQUE(user_id, start_date)` + `INSERT IGNORE` | 기간 행은 홈을 열 때 없으면 만든다. 두 요청이 겹쳐도 한 줄만 남는다. 무시됐을 때 비상금 갚기가 두 번 잡히지 않도록 `rowcount`를 보고 뒷일을 한다 |
| 밤 잔액은 하루 한 줄 | `balance_logs UNIQUE(user_id, log_date)` + `INSERT … ON DUPLICATE KEY UPDATE` | 같은 날 다시 적으면 덮어쓴다 |
| 계획은 하루·종류마다 한 줄 | `plan_changes UNIQUE(user_id, day, kind)` | 같은 날 도시락을 두 번 넣지 않게 |
| 쓴 돈을 저장 | `balance_logs.spent` (반정규화) | 다른 칼럼으로 계산할 수 있지만, 지난 기간 돌아보기에서 날마다 다시 계산하지 않으려고 저장할 때 앱이 계산해 넣는다 |
| 가는 곳 이력 | `routines.start_date` / `end_date` | 설정을 바꿔도 지난 날 최소 생활비가 바뀌지 않게 |
| 사람을 지우면 전부 | 모든 외래키 `ON DELETE CASCADE` | 데이터 지우기가 `DELETE FROM users` 한 줄로 끝난다 |
| 실제 카드·계좌 정보는 없음 | 잔액 숫자만 사람이 적는다 | 저장소와 DB에는 예시·합성 데이터만 있다 |

### 인덱스 실험

합성 데이터(`db/make_synth.py`, 100명, `random.seed(42)`)를 한 학기(109일)와 4년(1,461일) 두 크기로 만들고 인덱스 전후를 비교했다. 전체 표는 [docs/bench.md](docs/bench.md).

| 쿼리 | 인덱스 | 4년, 가장 많이 쓴 사람 | 결정 |
|---|---|---|---|
| 채팅 하루 횟수 `count_chat_today` | `(user_id, chat_day)` | 읽은 행 29,186 → **8**, 39.63ms → **1.53ms** (약 26배) | 넣음 |
| 약속 목록 `get_appointments` | `(user_id, appt_date)` | 읽은 행 458 → 458, 정렬(filesort)은 사라지지만 19.14ms → 20.37ms로 그대로 | 안 넣음 (날짜 조건을 같이 붙일 때만 458 → 9행) |

인덱스는 '어떤 조건으로 줄이느냐'가 맞아야 효과가 있다는 걸 확인했다. 약속 목록은 지금 쿼리가 사람의 약속을 전부 읽기 때문에 인덱스로 줄일 행이 없다.

---

## 테스트

```bash
docker compose up -d db                       # DB만 띄워도 된다
pip install -r requirements.txt pytest httpx
DB_HOST=127.0.0.1 DB_PORT=3317 DB_PASSWORD=<.env의 MYSQL_ROOT_PASSWORD> python -m pytest -q
```

- 테스트는 개발 DB가 아니라 `jigabi_test`를 쓰고, 시작할 때마다 `schema.sql` + `seed.sql`로 새로 만든다
- 결과에 **skipped가 0**인지 본다. DB에 못 붙으면 DB 테스트가 실패하지 않고 skipped로 넘어가기 때문이다
- GitHub Actions가 push마다 MySQL 8.4를 띄워 같은 테스트를 돌리고, skipped가 하나라도 있으면 실패로 본다
- AI 테스트는 OpenAI를 부르지 않고 가짜 응답으로 돈다

<details>
<summary>Windows cmd와 파일별 테스트</summary>

```bat
set DB_HOST=127.0.0.1& set DB_PORT=3317& set DB_PASSWORD=change-me& python -m pytest -q
```

| 파일 | 개수 | 확인하는 것 |
|---|---|---|
| `test_calc.py` | 43 | 계산 함수: 기간, 최소 생활비, 하루 여유 버림, 단계, 나눠 사기 순서 |
| `test_queries.py` | 52 | seed DB로 화면 숫자, 밤 잔액, 산 것·구매 취소, 다시 짜기, 설정 바꾸기, 무결성 제약, 달력 표시 |
| `test_setup.py` | 16 | 첫 설정 폼 검사와 5/5 미리보기 숫자 |
| `test_setup_flow.py` | 9 | 화면을 브라우저처럼 눌러 보기 (첫 설정의 장소 지우기 확인·뒤로 가기·기간 고르기, 소개 세 장, 처음 할 일, 따라 해 보기 띠) |
| `test_ai.py` · `test_shop.py` · `test_plan.py` | 15 | AI가 준 답을 앱이 다시 확인하는지 (목록 밖 상품·선택지 버리기, 한도 자르기) |

</details>

---

## 실행 자세히

### 시작 화면이 다시 안 나올 때

로그인이 없어서, 첫 설정을 마친 브라우저에는 익명 ID 쿠키(`jigabi_id`, 1년)가 남고 http://localhost:8000 을 열면 바로 내 홈이 나온다. 버그가 아니다.

| 하고 싶은 것 | 방법 |
|---|---|
| 시작 화면을 다시 보기 | http://localhost:8000/start |
| 처음 사용자처럼 처음부터 | 시크릿 창으로 열기 |
| 내 기록을 지우고 다시 시작 | 설정 → 데이터 지우기 |
| DB를 처음 상태로 | `docker compose down -v` 후 `docker compose up --build` (모든 기록이 지워진다) |

둘러보기(`/demo`)는 따로 쿠키를 써서, 둘러봐도 내 기록은 그대로다.

<details>
<summary>날짜 고정, 휴대폰에서 보기, AI 켜기, 자주 막히는 곳</summary>

**날짜 고정**: 주소에 `?today=YYYY-MM-DD`를 붙이면 그 날짜를 오늘로 보고 계산한다 (예: `http://localhost:8000/?today=2026-11-07`). 예시 사람은 늘 2026-10-31이다.

**휴대폰에서 보기**: PC와 휴대폰을 같은 와이파이에 두고 휴대폰에서 `http://<PC의 IP>:8000` 을 연다. 안 열리면 Windows 네트워크 프로필을 '개인'으로 바꾸고 방화벽에서 Docker Desktop을 허용한다. 카카오톡 안에서 링크를 열면 기록이 따로 놀기 때문에 사파리·크롬으로 연다.

**AI 켜기**: `.env`에 키를 넣고 `docker compose up -d --build web`.

```
OPENAI_API_KEY=키
OPENAI_MODEL=gpt-6.1-terra
```

응답 시간은 캡처 읽기 약 5초, 계획 짜기 4~7초, 무신사 찾기 20초 안팎이다.

| 증상 | 원인과 해결 |
|---|---|
| `port is already allocated` | 8000이나 3317을 다른 프로그램이 쓰고 있다. 그 프로그램을 끄거나 `docker-compose.yml`의 왼쪽 포트 번호를 바꾼다 |
| 코드를 고쳤는데 화면이 그대로 | `docker compose up -d --build web` |
| 테이블을 바꿨는데 반영이 안 된다 | `docker compose down -v` 후 다시 실행 |
| 채팅 버튼·캡처 상자가 안 보인다 | `.env`에 `OPENAI_API_KEY`가 비어 있다. 정상이다 (AI만 꺼짐) |

</details>

---

## 만들면서 정한 것과 어려웠던 점

**서비스 화면을 한눈에 와닿게 만드는 게 가장 어려웠다.** 계산은 규칙을 먼저 정하고 테스트로 확인하면 맞는지 틀린지가 분명했다. 화면은 정답이 없었다. 처음 보는 사람이 '이거 사면 이번 달이 어떻게 되는지'를 한 번에 알아보게 하려고 와이어프레임(색이나 그림 없이 버튼·글·숫자가 놓일 자리만 잡아 그린 화면 설계도)을 계속 고쳤다. 약속 목록은 한 달 달력으로, 밑줄 글자 링크는 버튼으로 바꿨고, 숫자 칸의 단위(원·일)는 칸 안으로 넣었고, 채팅에서는 쇼핑 대화와 계획 대화를 나눴다. 그래도 지금 화면에 다 만족하지는 않는다. 처음 쓰는 사람 입장에서 더 쉽게 바꿀 수 있는 부분이 아직 있다고 생각한다.

**기능을 다 보여주니 무엇부터 할지 몰랐다.** 첫 설정을 마치면 홈에 오늘 쓸 수 있는 돈, 장바구니, 밤 잔액, 채팅, 아래 메뉴 네 개가 한꺼번에 보였다. 그래서 순서를 알려 주는 장치를 세 군데 넣었다. 시작은 쓰는 순서대로 소개 세 장, 첫 설정 뒤 홈은 '처음 할 일' 네 줄, 예시 둘러보기는 위쪽 '따라 해 보기' 세 단계다. 화면을 가리는 말풍선 안내나 순서대로만 움직이게 막는 방식은 쓰지 않았다. 둘러보고 싶은 사람까지 막게 돼서다.

**'기간'을 사용자에게 묻지 않기로 했다.** 처음에는 첫 설정에서 "기간 기준 수입을 고르세요"라고 물었는데, 만든 나도 헷갈렸다. 지금은 금액이 가장 큰 수입의 날로 앱이 정하고, 5/5 확인에서 달력으로 보여준 뒤 바꾸고 싶으면 바꾸게 했다.

**둘러보기가 내 기록을 지워 버리는 버그.** 처음에는 `/demo`가 쿠키를 예시 사람 ID로 덮어써서, 내 기록이 있던 사람이 둘러보기를 누르면 내 ID를 영영 잃었다(로그인이 없으니 되찾을 방법도 없다). 둘러보기용 쿠키를 따로 두고 내 쿠키는 건드리지 않게 고쳤다.

**휴대폰에서 잘못 눌러 최소 생활비가 0원이 된 일.** 첫 설정에 '가는 곳이 없어요' 버튼이 있었는데, 휴대폰에서 스크롤하다 눌러서 학교가 통째로 지워졌다. 장소마다 [−]를 두고 "학교 지울까요? 밥값·교통비가 0원이 돼요"를 한 번 묻게 바꿨고, 이 흐름은 `test_setup_flow.py`로 다시 생기지 않게 막았다.

**제약을 넣으면 부수 효과도 봐야 한다.** 같은 기간이 두 번 생기지 않게 `INSERT IGNORE`를 넣었더니, 무시된 경우에도 뒤따르는 '비상금 갚기' 코드가 돌아서 갚을 돈이 두 번 잡혔다. 실제로 행이 들어갔는지(`rowcount`)를 보고 뒷일을 하게 고쳤다.

**AI는 약속이 얼마나 중요한지 모른다.** 산 뒤 모자랄 때 처음에는 버튼 하나로 AI가 줄일 약속을 고르게 했다. 그런데 친구 생일과 그냥 술자리 중 뭘 줄일지는 사용자만 안다. 그래서 사용자가 "술자리는 1차만"처럼 말하고, AI는 그 안에서만 고르고, 앱이 한도(약속마다 1/3, 모자란 돈까지)를 다시 확인하게 했다.

**숫자는 앱이 계산한다.** AI가 "하루 여유가 9,400원이 돼요"라고 말하게 두면 틀릴 수 있다. AI에게는 앱이 계산한 선택지만 주고, 화면의 숫자는 모두 `calc.py`가 낸다. AI가 목록에 없는 상품이나 선택지를 내면 앱이 버린다.

**규칙을 먼저 쓰고, 확인용 숫자로 지켰다.** 계산 규칙을 [docs/rules.md](docs/rules.md)에 먼저 적고, 예시 사람으로 손으로 계산한 숫자(예: 하루 여유 8,900원)를 테스트에 넣었다. 화면이나 코드를 크게 바꿀 때마다 이 숫자가 그대로인지로 회귀를 잡았다.

---

## 아직 안 한 것과 한계

- **로그인이 없다.** 기록은 브라우저 쿠키 하나에 묶여서, 쿠키를 지우거나 기기를 바꾸면 이어 쓸 수 없다 (일부러 이렇게 했다: 가입 없이 바로 써 보게)
- **날짜별 잔액 확인은 아직 안 만들었다.** 지금 통장 잔액보다 많이 사는 것은 막지만, 산 뒤 돈이 들어오는 날 전에 잔액이 0 아래로 가는 경우를 날짜순으로 따져 "용돈 들어온 뒤에 사기"를 권하는 기능(R12)은 규칙과 확인용 숫자만 있다
- 체크카드·계좌이체만 다룬다. 신용카드 할부, 배송 기간(받은 날 ≠ 산 날)은 따지지 않는다
- 무신사 찾기는 응답이 20초 안팎으로 느리다
- 산 뒤에도 모자라면 '최소 생활비를 줄일지, 알바를 더 할지' 고르는 화면은 없다. 남는 금액과 알바 시간만 보여준다

---

## 참고한 코드·자료

- 글꼴 [Pretendard](https://github.com/orioncactus/pretendard) (SIL Open Font License 1.1). 파일과 라이선스는 `app/static/fonts/`에 그대로 넣었다
- 글꼴 [Jua](https://fonts.google.com/specimen/Jua) (Google Fonts, SIL Open Font License 1.1)
- [FastAPI](https://fastapi.tiangolo.com/), [Jinja2](https://jinja.palletsprojects.com/), [PyMySQL](https://github.com/PyMySQL/PyMySQL) 공식 문서
- [MySQL 8.4 Reference Manual](https://dev.mysql.com/doc/refman/8.4/en/) — 생성 칼럼, `INSERT IGNORE`, `EXPLAIN ANALYZE`
- [OpenAI API 문서](https://platform.openai.com/docs) — structured outputs, Responses API 웹 검색
- 최저시급 10,320원(2026년)을 시급 기본값으로 썼다

---

## 라이선스

[MIT](LICENSE)
