# 26-skills

Claude Code와 Codex에서 함께 쓰는 에이전트 스킬 모음입니다.

## visual-reviews

코드 변경을 **1분 안에 훑어볼 수 있는 HTML 한 장**으로 정리합니다. 같은 요청이 변경 전후에 어떤 경로로 처리되는지 비교하고, 가장 먼저 확인할 위험을 짚습니다. 상세 항목을 펼치면 관련 코드 위치와 테스트 근거를 볼 수 있습니다.

[스킬 지침](skills/visual-reviews/SKILL.md) · [HTML 샘플](examples/orders.html) · [설계 레퍼런스](skills/visual-reviews/references/sources.md)

![가상의 주문 API 변경을 비교한 리포트](examples/preview.png)

### 설치

대상 프로젝트 루트에서 Node.js의 npx로 실행합니다.

```sh
npx skills add alzkdpf/26-skills --skill visual-reviews -a claude-code codex
```

모든 프로젝트에서 사용하려면 명령 끝에 `-g`를 붙입니다. 수동으로 설치하려면 `skills/visual-reviews` 디렉터리 전체를 Codex의 `.agents/skills/` 또는 Claude Code의 `.claude/skills/` 아래에 복사합니다.

### 사용 예시

**Claude Code**

```text
/visual-reviews 현재 브랜치를 main과 비교해서 결제 흐름이 어떻게 달라졌는지 보여줘.
```

**Codex**

```text
$visual-reviews 최근 커밋 5개에서 사용자에게 달라진 동작과 테스트가 빠진 부분을 요약해줘.
```

현재 구조만 궁금하다면 “로그인부터 세션 저장까지 호출 경로를 그림으로 설명해 줘”처럼 범위를 지정하세요. 비교할 변경이 없다면 현재 경로만 그립니다. 요청 언어에 따라 리포트가 작성됩니다.

### HTML 샘플 직접 만들기

에이전트가 코드를 읽고 [입력 예시](skills/visual-reviews/references/example.json)와 같은 JSON을 작성합니다. 렌더러는 해당 데이터를 HTML로 변환합니다. 아래 명령은 실제 코드를 분석하지 않고 가상의 주문 예시로 렌더링만 실행합니다.

```sh
python3 skills/visual-reviews/scripts/render.py skills/visual-reviews/references/example.json review.html
python3 -m unittest discover -s tests
```

Python 3.9 이상을 권장합니다. 렌더러에는 추가 패키지가 필요 없으며 기존 파일을 덮어쓰지 않습니다. 생성된 HTML은 외부 리소스 없이 열립니다. 실제 리뷰에는 내부 코드 정보가 포함될 수 있으므로 공유 전에 확인하세요. Python이나 파일 출력이 불가능하면 채팅에 요약과 흐름도를 표시합니다.

### 참고한 프로젝트

[Warp PR Walkthrough](https://skills.sh/warpdotdev/common-skills/pr-walkthrough), [Trail of Bits Review Walkthrough](https://github.com/trailofbits/skills/tree/main/plugins/review-walkthrough), [CodeRabbit PR Walkthroughs](https://docs.coderabbit.ai/pr-reviews/walkthroughs)의 설계에서 아이디어를 얻었습니다. 각 프로젝트의 코드나 서비스 없이 동작합니다.
