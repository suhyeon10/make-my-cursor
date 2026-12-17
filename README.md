# 나만의 커서를 만들자 🖱️

그림 한 장이면 **움직이는 도트 커서**가 돼요. 우리 집 강아지, 직접 그린 낙서, 이모지까지 뭐든 좋아요.

![꼬마유령 커서](docs/preview.gif)

AI 에이전트에게 이렇게 말하면 끝이에요.

> 이 사진으로 나만의 커서 만들어줘

배경을 지우고, 도트로 찍고, 움직임을 넣고, 크기 조절과 돋보기까지 **49칸을 모두** 채워 줘요.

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
