# 나만의 커서를 만들자 🖱️

그림 한 장이면 **움직이는 도트 커서**가 돼요. 우리 집 강아지, 직접 그린 낙서, 이모지까지 뭐든 좋아요.

[![커서공방](docs/og.png)](https://suhyeon10.github.io/make-my-cursor/)

## 사이트에서 바로 만들기

**https://suhyeon10.github.io/make-my-cursor/**

설치도 가입도 필요 없어요. 커서 아홉 종을 골라 받거나, 내 그림으로 만들어 **맥용·윈도우용** 파일로 받을 수 있어요. 그림은 브라우저 안에서만 처리하고 서버로 보내지 않아요.

## 이런 커서도 만들어 봤어요

혼자 쓰려고 만든 팬 커서 9종이에요. 평소, 글자, 링크마다 서로 다른 그림이 나와요.

[![보기용 팬 커서 9종](docs/examples/all.gif)](https://suhyeon10.github.io/make-my-cursor/#demo-mew)

[사이트에서 마우스로 써 보기](https://suhyeon10.github.io/make-my-cursor/#demo-mew)

**보기용이라 커서 파일은 나눠 주지 않아요.** 캐릭터의 권리는 각 원작자에게 있고, 이 레포는 원작사와 관계가 없어요. 내려야 할 그림이 있으면 [알려 주세요](https://github.com/suhyeon10/make-my-cursor/issues).

| 커서 | 원작 | 바탕이 된 팬 그림 |
|---|---|---|
| 뮤 앉기, 에몽가, 치라치노, 토게피 | 포켓몬스터 | |
| 수호알 | 수호캐릭터! | |
| 케로체리 | 카드캡터 체리 | [케로](https://petdex.dev/pets/kero) |
| 시나모롤 | 산리오 | [시나모롤](https://petdex.dev/pets/cinnamonroll) |
| 잠옷 짱구, 흰둥이 짱구 | 짱구는 못말려 | [잠옷 짱구](https://petdex.dev/pets/crayon-shin-chan), [짱구와 흰둥이](https://petdex.dev/pets/shinchanshiro) |

## AI 에이전트에게 시키기

이렇게 말하면 끝이에요. 에이전트 스킬은 맥용 커서를 만들어요.

> 이 사진으로 나만의 커서 만들어줘

배경을 지우고, 도트로 찍고, 움직임을 넣고, 크기 조절과 돋보기까지 **49칸을 모두** 채워 줘요.

![꼬마유령 커서](docs/preview.gif)

## 준비물

- 맥 (macOS 13 이상)
- [MaCursor](https://github.com/writronic/MaCursor/releases/latest): 커서를 바꿔 주는 무료 앱. 설치하고 한 번 켜 주세요.
- 파이썬 3과 Pillow: `python3 -m pip install Pillow`

## 에이전트 스킬로 쓰기

레포를 받은 뒤 스킬 폴더를 복사해요.

```bash
git clone https://github.com/suhyeon10/make-my-cursor.git
mkdir -p ~/.claude/skills
cp -R make-my-cursor/skills/make-my-cursor ~/.claude/skills/
```

Claude Code를 새로 열고 그림을 주면서 "이걸로 커서 만들어줘"라고 하면 돼요. `SKILL.md`를 읽는 다른 에이전트라면 그 에이전트의 스킬 폴더에 복사하세요.

## 직접 만들기

```bash
cd make-my-cursor
python3 skills/make-my-cursor/scripts/cursor.py new 내커서 강아지.png emoji:🦴 emoji:🎾
python3 skills/make-my-cursor/scripts/cursor.py build 내커서/recipe.json
open 내커서/out/preview.gif
python3 skills/make-my-cursor/scripts/cursor.py install 내커서/out/내커서.cursor
```

MaCursor를 껐다 켠 다음, 목록에서 고르고 **Apply**를 누르면 바뀌어요. 원래대로 돌아가려면 MaCursor 메뉴에서 **File > Restore**를 고르세요.

## 커서를 바꾸고 싶다면

`recipe.json`에 어떤 그림을 어느 칸에 쓸지 적혀 있어요. 주인공은 천천히 둥실, 소품은 갸웃이나 반짝이로 골라 보세요. 적는 법은 [SKILL.md](skills/make-my-cursor/SKILL.md)에 있어요.

예시가 궁금하면 [꼬마유령](examples/꼬마유령)을 만들어 보세요.

```bash
python3 skills/make-my-cursor/scripts/cursor.py build examples/꼬마유령/recipe.json
```

## 알아 두기

- 자기만의 커서를 쓰는 앱(포토샵 등)이나 화면 캡처에서는 원래 커서가 나와요.
- MaCursor 3.0.0에서 만들었어요. 이 레포는 MaCursor와 관계없는 개인 프로젝트예요.
- 유명 캐릭터 그림은 권리자가 따로 있어요. 혼자 쓰는 건 몰라도, 만든 커서를 공개로 나누려면 직접 그린 그림을 써 주세요.

## 폴더

| 경로 | 내용 |
|---|---|
| `docs/` | 사이트. 파일만 있어서 어디에나 올릴 수 있어요 |
| `docs/js/engine.js` | 그림을 도트로 찍고 맥·윈도우 커서 파일을 만드는 코드 |
| `skills/make-my-cursor/` | 에이전트 스킬 |
| `tools/` | 캐릭터 그리기와 파일 검사 |
| `광고-붙이기.md` | 사이트에 광고를 켜는 방법 |
