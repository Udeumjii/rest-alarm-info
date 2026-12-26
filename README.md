# 쉬는날 알람 정보

아이폰 알람 앱 "쉬는날 알람"이 읽는 공휴일 변경 목록과 안내 페이지입니다.

- `holidays.json`: 앱을 만든 뒤에 새로 정해진 공휴일(임시공휴일 등). 하루 세 번 저절로 확인합니다.
- `index.html`, `privacy.html`: 문의와 개인정보 안내

## 채우는 방법

공개 자료 세 곳 가운데 두 곳 이상이 같은 날을 공휴일이라고 할 때만 더합니다. 자료를 받지 못하면 지난 내용을 그대로 둡니다.

- [dev-minjudy/public-holidays](https://github.com/dev-minjudy/public-holidays) (한국천문연구원 특일정보)
- [hegelty/holidays-kr](https://github.com/hegelty/holidays-kr) (한국천문연구원 특일정보)
- [hyunbinseo/holidays-kr](https://github.com/hyunbinseo/holidays-kr) (월력요항)

급할 때는 `manual.json`에 날짜를 적으면 바로 반영됩니다. `base.json`은 앱에 이미 들어 있는 공휴일입니다.
