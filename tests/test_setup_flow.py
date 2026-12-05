# 첫 설정을 브라우저처럼 눌러 보기: 각 화면의 칸(숨은 draft 포함)을 그대로 다음 요청에 보낸다
import json
import re
from html.parser import HTMLParser

from fastapi.testclient import TestClient

from app.main import app

TODAY = "2026-11-27"


class FormReader(HTMLParser):
    # 화면의 form에서 글자·숨은 칸, 체크된 체크박스, 버튼을 모은다
    def __init__(self):
        super().__init__()
        self.fields = []
        self.buttons = []
        self.in_form = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "form":
            self.in_form = True
        if not self.in_form:
            return
        if tag == "input":
            kind = a.get("type", "text")
            if kind in ("checkbox", "radio"):
                if "checked" in a:
                    self.fields.append((a["name"], a.get("value", "on")))
            elif kind != "submit" and a.get("name"):
                self.fields.append((a["name"], a.get("value", "")))
        if tag == "button" and a.get("name"):
            self.buttons.append((a["name"], a.get("value", "")))

    def handle_endtag(self, tag):
        if tag == "form":
            self.in_form = False


def press(client, page, go, **change):
    # go 버튼을 누른다. change로 바꾼 칸이 있으면 그 값으로 보낸다
    reader = FormReader()
    reader.feed(page)
    assert ("go", go) in reader.buttons, f"{go} 버튼이 없다"
    data = {}
    for name, value in reader.fields:
        data.setdefault(name, []).append(value)
    data.update({k: [v] for k, v in change.items()})
    data["go"] = [go]
    r = client.post("/setup/step", data=data)
    assert r.status_code == 200
    return r.text


def draft_of(page):
    reader = FormReader()
    reader.feed(page)
    return json.loads(dict(reader.fields)["draft"])


def text_of(page):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page))


def to_step4(client):
    # 1/5 잔액 500,000 → 2/5 → 3/5 → 4/5 요약
    page = client.get(f"/setup?today={TODAY}").text
    page = press(client, page, "next", balance="500000")
    page = press(client, page, "next")
    return press(client, page, "next")


def test_고치는_화면을_거쳐도_가는_곳이_남는다():
    client = TestClient(app)
    page = to_step4(client)
    page = press(client, page, "edit")    # 학교 카드를 누른다
    page = press(client, page, "back")    # 아무것도 안 바꾸고 < → 4/5 요약
    assert "이대로 할게요" in text_of(page)
    page = press(client, page, "back")    # 요약의 < → 3/5
    page = press(client, page, "next")    # 3/5 다음 → 4/5 요약
    assert [r["name"] for r in draft_of(page)["routines"]] == ["학교"]
    page = press(client, page, "next")    # 이대로 할게요 → 5/5
    text = text_of(page)
    assert "302,000원" in text            # 최소 생활비: 평일 20일 × 15,100
    assert "14,900원" in text and "빵빵" in text  # 하루 여유
    assert "30,000원" in text             # 오늘 쓸 수 있는 돈


def test_가는_곳_빼기는_한_번_묻고_네를_눌러야_지운다():
    client = TestClient(app)
    page = to_step4(client)
    asked = press(client, page, "ask_del:0")
    assert "학교 지울까요?" in text_of(asked) and "0원이 돼요" in text_of(asked)
    assert [r["name"] for r in draft_of(asked)["routines"]] == ["학교"]  # 아직 그대로
    kept = press(client, asked, "keep_routine")                           # 아니요
    assert "지울까요?" not in text_of(kept) and "이대로 할게요" in text_of(kept)
    assert [r["name"] for r in draft_of(kept)["routines"]] == ["학교"]
    done = press(client, asked, "del_routine:0")                          # 네
    assert draft_of(done)["routines"] == []
    assert "가는 곳이 없어요" in text_of(done) and "장소 추가하기" in text_of(done)


def test_고치는_화면의_뒤로는_고친_내용을_담고_요약으로():
    client = TestClient(app)
    page = to_step4(client)
    page = press(client, page, "edit")
    page = press(client, page, "back", r_name="수업", r_fare="2500")
    text = text_of(page)
    assert "이대로 할게요" in text and "수업" in text and "2,500원" in text
    routines = draft_of(page)["routines"]
    assert [(r["name"], r["fare"]) for r in routines] == [("수업", "2500")]


def test_가는_곳_더하기_버튼은_하나():
    client = TestClient(app)
    page = to_step4(client)
    assert "알바도 있어요" not in text_of(page) and "장소 추가하기" in text_of(page)
    added = press(client, page, "add_routine")
    assert [r["name"] for r in draft_of(added)["routines"]] == ["학교", ""]
    assert 'placeholder="예: 알바, 학원"' in added


def test_기간은_2단계에_한_줄로_보이고_5단계에서_칩으로_미리_본_뒤_정한다():
    client = TestClient(app)
    page = client.get(f"/setup?today={TODAY}").text
    step2 = press(client, page, "next", balance="500000")
    assert "알바비 날(25일) 마다 한 달을 나눠요 · 11/27 ~ 12/24" in text_of(step2)
    page = press(client, press(client, press(client, step2, "next"), "next"), "next")  # 3/5 → 4/5 → 5/5
    picking = press(client, page, "pick_main")
    assert "11/27 (금) ~ 12/24 (목) 28일" in text_of(picking)
    # 용돈(1일) 칩: 미리 보기만 하고 아직 정하지 않는다
    reader = FormReader()
    reader.feed(picking)
    data = {}
    for name, value in reader.fields:
        data.setdefault(name, []).append(value)
    data["try"] = ["1"]
    tried = client.post("/setup/step", data=data).text
    assert "11/27 (금) ~ 11/30 (월) 4일" in text_of(tried)
    assert draft_of(tried)["main"] == ""
    done = press(client, tried, "next")  # 이걸로 할게요
    assert draft_of(done)["main"] == "1"
    assert "용돈 날(1일)마다 새로 시작" in text_of(done) and "11/27~11/30 · 4일" in text_of(done)


def test_시작은_쓰는_순서대로_소개_세_장():
    client = TestClient(app)
    # 1·2장은 [다음]과 건너뛰기만, 시작 버튼 두 개는 3장에만
    p1 = client.get("/start").text
    assert "내 돈부터" in p1 and 'href="/start?step=2"' in p1 and "건너뛰기" in p1
    assert 'href="/demo"' not in p1 and 'href="/setup"' not in p1
    p2 = client.get("/start?step=2").text
    assert "담아 보세요" in p2 and 'href="/start?step=3"' in p2
    p3 = client.get("/start?step=3").text
    assert "적어 주세요" in p3 and 'href="/demo"' in p3 and 'href="/setup"' in p3
    assert "건너뛰기" not in p3 and "로그인 없이 시작해요" in p3
    # 범위 밖 숫자는 1~3 안으로
    assert "내 돈부터" in client.get("/start?step=0").text
    assert "적어 주세요" in client.get("/start?step=9").text


def finish_setup(client):
    # 1/5 ~ 5/5를 [다음]으로 넘기고 [완료]. 새 사람 홈(11/27)을 돌려준다
    page = press(client, to_step4(client), "next")
    reader = FormReader()
    reader.feed(page)
    r = client.post("/setup/done", data={"draft": dict(reader.fields)["draft"], "today": TODAY})
    assert r.status_code == 200
    return r.text


def test_새_사람_홈에_처음_할_일():
    client = TestClient(app)
    home = text_of(finish_setup(client))
    # 첫 설정은 이미 한 것 (1/4). 이 카드가 있는 동안 장바구니 한 줄 카드는 안 보인다
    assert "처음 할 일 1/4" in home and "사고 싶은 게 있나요?" not in home
    # 물건을 하나 담으면 저절로 2/4
    client.post("/cart/items", data={"name": "겨울 패딩", "price": "159000", "today": TODAY})
    assert "처음 할 일 2/4" in text_of(client.get(f"/?today={TODAY}").text)
    # 닫으면 다시 안 보이고 장바구니 카드가 돌아온다
    home = text_of(client.post("/guide/close", data={"today": TODAY}).text)
    assert "처음 할 일" not in home and "장바구니에 1개 있어요" in home
    client.post("/settings/delete", data={"today": TODAY})  # 테스트로 만든 사람 지우기


def test_예시_사람_홈에는_처음_할_일이_없다():
    client = TestClient(app)
    client.get("/demo")
    assert "처음 할 일" not in client.get("/").text


def test_예시_둘러보기_따라_해_보기_띠():
    client = TestClient(app)
    client.get("/demo")
    # 홈에서는 ①에 테두리(next), 그 단계 화면에 가면 흰 칸(on)
    home = client.get("/").text
    assert "따라 해 보기" in home and '<li class="next"><a href="/cart">① 4개 체크</a>' in home
    assert '<li class="on"><a href="/cart">' in client.get("/cart").text
    split = client.get("/split?item=1&item=2&item=3&item=4").text
    assert '<li class="on"><a href="/split?item=1&amp;item=2&amp;item=3&amp;item=4">' in split
    assert all(n in split for n in ("롱패딩", "니트", "목도리", "부츠"))  # ② 링크 번호 = 예시 사람 물건 4개
    assert '<li class="on"><a href="/appointments?day=2026-11-13#new">' in client.get("/appointments?day=2026-11-13").text
    # 둘러보기를 나가면 띠도 없다
    client.get("/demo/exit")
    assert "따라 해 보기" not in client.get("/start").text



def test_약속_금액_칩은_먼저_적은_이름을_들고_간다():
    # 1만·3만·5만은 폼을 GET으로 다시 보내는 버튼이라, 이름·교통비 칸이 같이 간다 (예전엔 링크라 이름이 지워졌다)
    client = TestClient(app)
    client.get("/demo")
    page = client.get("/appointments?day=2026-11-13").text
    assert 'formaction="/appointments#new" formnovalidate name="quick" value="50000"' in page
    # 브라우저가 [5만]을 누르면 보내는 값: 폼 칸 전부 + quick
    page = client.get("/appointments", params={"day": "2026-11-13", "preview": "1", "title": "동아리 회식", "quick": "50000",
                                               "amount": "", "transport": "on", "transport_fare": "3100"}).text
    assert 'value="동아리 회식"' in page and 'name="amount" min="0" max="1000000000" value="50000"' in page
    assert "넣으면 하루 여유 8,900원 → 6,800원" in text_of(page)  # 11/13(금) 50,000 + 교통비 3,100
    client.get("/demo/exit")


def test_예시_둘러보기_말풍선():
    # R16: /demo로 들어오면 말풍선 1/13부터. [다음]은 다음 단계 화면으로, [건너뛰기]는 tour를 뺀 지금 화면
    client = TestClient(app)
    first = client.get("/demo").text
    assert "1 / 13" in first and "예시로 둘러보는 중이에요" in first and 'href="/?tour=2#tour"' in first
    assert 'class="demo-guide tour-on" id="tour"' in first
    step4 = client.get("/?tour=4").text
    assert 'class="row-card tour-on" id="tour"' in step4
    assert 'href="/cart?item=1&amp;item=2&amp;item=3&amp;item=4&amp;tour=5#tour">장바구니로</a>' in step4
    step6 = client.get("/cart?item=1&item=2&item=3&item=4&tour=6").text
    assert "4개 다 사면 나방" in step6 and 'href="/cart?item=1&amp;item=2&amp;item=3&amp;item=4">건너뛰기</a>' in step6
    last = client.get("/replan/preview?item=1&item=2&item=3&tour=13").text
    assert "13 / 13" in last and 'href="/demo/exit">내 걸로 시작하기</a>' in last
    # 그 단계 화면이 아니면, 그리고 예시를 나가면 안 뜬다
    assert "tour-on" not in client.get("/split?item=1&tour=3").text
    client.get("/demo/exit")
    assert "tour-on" not in client.get("/start?tour=1").text


def test_약속_달력에서_이번_기간_바꾸기():
    # R15: 달력 아래 [바꾸기] → 돈 들어오는 날마다 이번 기간이 언제 끝나는지 보고 고르면 끝날만 바뀐다
    client = TestClient(app)
    finish_setup(client)  # 11/27, 알바비 25일 500,000(기간 기준) · 용돈 1일 250,000
    assert "이번 기간 11/27 ~ 12/24 · 남은 28일" in text_of(client.get(f"/appointments?today={TODAY}").text)
    sheet = client.get(f"/appointments?today={TODAY}&pick=period").text
    assert "알바비 지금 매달 25일 · 500,000원 11/27 ~ 12/24 남은 28일" in text_of(sheet)
    assert "용돈 매달 1일 · 250,000원 11/27 ~ 11/30 남은 4일" in text_of(sheet)
    alba, pocket = re.findall(r'name="income_id" value="(\d+)"', sheet)  # 기간 기준이 먼저
    page = client.post("/appointments/period", data={"income_id": pocket, "today": TODAY}).text
    assert "이번 기간 11/27 ~ 11/30 · 남은 4일" in text_of(page)
    # 홈도 바로: 여유 돈 500,000 − 최소 생활비 30,200(11/27·11/30) = 469,800 ÷ 4일 → 하루 여유 117,400
    home = text_of(client.get(f"/?today={TODAY}").text)
    assert "남은 4일 · 기간 끝 11/30" in home and "하루 여유 117,400원" in home
    page = client.post("/appointments/period", data={"income_id": alba, "today": TODAY}).text
    assert "이번 기간 11/27 ~ 12/24 · 남은 28일" in text_of(page)
    client.post("/settings/delete", data={"today": TODAY})  # 테스트로 만든 사람 지우기


def test_예시_둘러보기에서는_기간을_안_바꾼다():
    client = TestClient(app)
    client.get("/demo")
    assert "용돈 매달 1일 · 250,000원 10/30 ~ 10/31 남은 1일" in text_of(client.get("/appointments?pick=period").text)
    r = client.post("/appointments/period", data={"income_id": "2"}, follow_redirects=False,
                    headers={"referer": "http://testserver/appointments?pick=period"})
    assert (r.status_code, r.headers["location"]) == (303, "/appointments?sheet=demo")
    assert "이번 기간 10/30 ~ 11/24 · 남은 25일" in text_of(client.get("/appointments").text)
