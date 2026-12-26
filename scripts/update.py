"""새로 정해진 공휴일을 찾아 holidays.json에 적는다.

세 곳의 공개 자료 가운데 두 곳 이상이 같은 날을 공휴일이라고 할 때만 더한다.
한 곳이 틀렸다고 사용자의 알람이 쉬면 안 되기 때문이다.
manual.json에 적은 날은 자료와 상관없이 그대로 쓴다.
"""
import datetime as dt
import json
import pathlib
import re
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCES = {
    "public-holidays": "https://dev-minjudy.github.io/public-holidays/kr/{year}.json",
    "hyunbinseo": "https://holidays.hyunbin.page/{year}.json",
    "hegelty": "https://holidays.hegelty.me/{year}.json",
}
NEEDED = 2
KST = dt.timezone(dt.timedelta(hours=9))


def parse(data, year):
    """자료마다 다른 모양을 {날짜: 이름}으로 맞춘다. 한 해치로 보기 어려우면 오류를 낸다."""
    if isinstance(data.get("holidays"), list):
        pairs = [(item["date"], item["name"]) for item in data["holidays"]]
    else:
        pairs = [(day, names[0] if isinstance(names, list) else names) for day, names in data.items()]
    result = {}
    for day, name in pairs:
        if dt.date.fromisoformat(day).year != year or not isinstance(name, str):
            raise ValueError(f"이상한 항목: {day}")
        result.setdefault(day, name)
    if not 15 <= len(result) <= 40 or f"{year}-01-01" not in result:
        raise ValueError(f"한 해 공휴일로 보기 어려움: {len(result)}일")
    return result


def fetch(url, year):
    request = urllib.request.Request(url, headers={"User-Agent": "rest-alarm-info"})
    with urllib.request.urlopen(request, timeout=20) as response:
        return parse(json.load(response), year)


def tidy(name):
    """앱에서 짧게 보이도록 이름을 다듬는다."""
    if "임시공휴일" in name:
        return "임시공휴일"
    if "선거" in name:
        return "선거일"
    substitute = re.fullmatch(r"대체공휴일\s*\((.+)\)", name)
    return (f"{substitute[1]} 대체공휴일" if substitute else name).strip()[:20]


def agreed(lists):
    """두 곳 이상이 공휴일이라고 한 날"""
    names = {}
    for days in lists:
        for day, name in days.items():
            names.setdefault(day, []).append(name)
    return {day: tidy(found[0]) for day, found in names.items() if len(found) >= NEEDED}


def build(by_year, base, previous, manual, today):
    """앱에 이미 들어 있지 않은 날만 남긴다. 확인하지 못한 해는 지난번 내용을 그대로 둔다."""
    added = {day: name for day, name in previous.items() if int(day[:4]) not in by_year}
    for days in by_year.values():
        added.update({day: name for day, name in days.items() if day not in base})
    added.update(manual.get("added", {}))
    removed = sorted(manual.get("removed", []))
    limit = (today - dt.timedelta(days=7)).isoformat()
    return {
        "added": {day: added[day] for day in sorted(added) if day >= limit and day not in removed},
        "removed": removed,
    }


def main():
    today = dt.datetime.now(KST).date()
    read = lambda name: json.loads((ROOT / name).read_text())
    by_year = {}
    for year in (today.year, today.year + 1):
        lists = []
        for name, url in SOURCES.items():
            try:
                lists.append(fetch(url.format(year=year), year))
                print(f"{year} {name}: {len(lists[-1])}일")
            except Exception as error:
                print(f"{year} {name}: 받지 못함 ({error})")
        if len(lists) >= NEEDED:
            by_year[year] = agreed(lists)
            missing = [day for day in read("base.json")["days"] if day.startswith(str(year)) and day not in by_year[year]]
            if missing:
                print(f"::warning::앱에는 있지만 자료에는 없는 날: {missing}")

    old = read("holidays.json")
    new = build(by_year, read("base.json")["days"], old["added"], read("manual.json"), today)
    if new != old:
        (ROOT / "holidays.json").write_text(json.dumps(new, ensure_ascii=False, indent=1) + "\n")
        print("바뀐 내용:", json.dumps(new, ensure_ascii=False))

    # GitHub는 60일 동안 바뀐 것이 없으면 자동 실행을 꺼 버린다. 스무 날마다 확인한 날을 적어 막는다.
    checked = dt.date.fromisoformat(read("status.json")["checked"])
    if today.year in by_year:
        if (today - checked).days >= 20 or new != old:
            (ROOT / "status.json").write_text(json.dumps({"checked": today.isoformat()}) + "\n")
    elif (today - checked).days >= 27:
        # 일주일 넘게 확인하지 못하면 실패로 끝내서 저장소 주인에게 메일이 가게 한다.
        sys.exit("자료를 두 곳 이상 받지 못한 날이 오래됐습니다.")


if __name__ == "__main__":
    main()
