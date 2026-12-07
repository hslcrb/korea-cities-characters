# Korea Cities Characters

우리 동네의 캐릭터를 관찰하고, 형태를 입체로 읽는 **비공식 팬 프로젝트**입니다. 지방자치단체의 공식 자산 배포처가 아닙니다. 공식 이미지는 텍스처로 넣지 않았고, 공개된 정면과 측면, 매뉴얼의 비례를 보고 Blender에서 프리미티브로 다시 만들었습니다.

- 라이브 3D 뷰어: [krcitychars.rhee.life](https://krcitychars.rhee.life)
- 수원이: [자료와 제작기](docs/suwoni-study.ko.md) · [10개 전신 자세와 렌더](docs/20261123-suwoni-poses.ko.md) · [얼굴 표정·동작 데모와 개발기](docs/20261123-suwoni-face.ko.md)
- 고양고양이: [자료와 제작기](docs/goyang-goyangi-study.ko.md)
- 정적 뷰어와 배포: [docs/static-viewer.ko.md](docs/static-viewer.ko.md)
- 전체 개발기: [docs/DEVLOG.md](docs/DEVLOG.md) · [보낸 렌더의 시간순 기록](docs/DEVLOG.md#2026-11-23--채팅으로-공유한-렌더-보관)
- [한국어·English·日本語 통합 개발기](docs/integrated-history.md): 구현 근거와 과거 검증 기록, 추가 확인이 필요한 범위
- 형상 검수: [ZIP 기준 재작업](docs/20261123-archive-model-review.ko.md) · [2차 디테일 검수](docs/20261123-detail-pass.ko.md) · [3차 확대 렌더·UV 개발기](docs/20261123-macro-inspection.ko.md) · [수원이 렌더](docs/renders/suwoni-turnaround.jpg) · [고양고양이 렌더](docs/renders/goyangi-turnaround.jpg)

## 무엇을 볼 수 있나

목록에서 수원 또는 고양을 고르면 해당 도시의 GLB를 `web/models/`에서 자동으로 불러와 받침대 위에 세우고, 기본 숨쉬기 모션을 재생합니다. 화면 아래 버튼으로 전신 동작을 바꿉니다. 수원을 열면 손을 든 2016 기본형이 나타납니다. ‘동작·표정’을 고르면 두 팔을 내린 서기와 새 얼굴 모션이 들어 있는 응용형을 별도로 엽니다.

| 버튼 | 클립 | 동작 |
| --- | --- | --- |
| 기본 | `Idle` | 수원이 응용형: 팔을 내리고 서기 / 2016 기본형: 손을 든 자세 / 고양고양이: 숨쉬기 |
| 기쁨 | `Happy` | 폴짝 뛰며 팔이나 꼬리를 흔듦 |
| 인사 | `Wave` | 한 팔 또는 앞발을 들어 흔듦 |
| 수줍 | `Shy` | 움츠리며 고개를 숙임 |
| 놀람 | `Surprised` | 반짝 뜨며 뒤로 젖힘 |
| 걷기 · 달리기 | `Walk`, `Run` | 수원이 전용 전신 보행과 제자리 달리기 |
| 점프 · 웅크리기 | `Jump`, `Crouch` | 수원이 전용 체공·착지와 무릎을 낮춘 자세 |
| 고개 숙이기 | `Bow` | 수원이 전용 상체 인사 |

모션은 `THREE.AnimationMixer`로 재생되고, 버튼을 누르면 0.28초 `fadeIn`/`fadeOut`으로 전환됩니다. GLB 안에 같은 이름의 클립이 없으면 해당 버튼은 나타나지 않고, 모델에 모션이 없으면 버튼 줄 전체가 숨겨집니다.

### 조작

- 마우스 드래그와 터치로 회전, 휠과 핀치로 확대와 축소
- 캔버스에 포커스를 주면 방향키, `+`, `-`, `Home`
- `초기 시점` 버튼으로 카메라 복귀
- `#suwon`, `#goyang` 해시로 바로 진입, 브라우저 뒤로 가기 지원
- 운영체제의 라이트·다크 설정에 배경과 조명 색이 자동으로 맞춰짐

## 두 캐릭터

| | 수원이 | 고양고양이 |
| --- | --- | --- |
| 도시 | 수원시 | 고양특례시 |
| 기준 자료 | 첨부 ZIP의 한 손을 들고 다리를 뻗은 수원이 그림 | 첨부 ZIP의 서 있는 전신 기본형 |
| 공식 자료 이용 조건 | 공공누리 제4유형 (출처 표시, 상업적 이용 금지, 변경 금지) | 공공누리 제3유형 (출처 표시, 상업적 이용 가능, 변경 금지) |
| 형태 | 눈두덩이 볼록하고 노란 턱이 옆으로 이어지는 머리, 긴 팔다리 | 둥근 얼굴, 흰색 점광택, 작은 W자 입, 바로 선 팔다리 |
| 리깅 | 기본형 11본 / 응용형 15본 | 11본 (양쪽 발 관절 추가) |
| 동작 | 기본형 5클립 / 응용형 몸·표정 10클립 | 5클립, 30fps, 베지어 키 |
| GLB | 기본형 6,099,896 B / 응용형 9,630,136 B | 3,987,868 B, 메시 2, 노드 14, 애니메이션 5 |

두 모델은 Blender 4.3.2 헤드리스에서 `tooling/`의 스크립트로 다시 만들었습니다. 공식 이미지 파일이나 공식 배포 GLB를 포함하지 않으며, 관찰로 읽은 비례와 색을 코드로 재구성했습니다.

## 저장소에 있는 것

```text
tooling/character_lib.py     메시 합치기, 리깅, UV 및 GLB 내보내기 공용 라이브러리
tooling/suwoni_surface.py      수원이 곡면에 적용할 원본 색상 생성
tooling/build-suwoni.py      수원이 재구성과 리깅, 감정 모션 5종
tooling/build-goyangi.py     고양고양이 재구성과 리깅, 감정 모션 5종
tooling/check-render.py      정면, 사선, 측면, 후면과 모션 중간 프레임 검수 렌더
tooling/check-macro.py       GLB 확대 검수: 원래 색·점토 비교와 메시 연결 검사
tooling/studio.py            카메라와 조명이 있는 검수 스튜디오
tooling/demo.py              프리미티브만 쓰는 독립 예제 (파란 토러스 매듭)
web/src/viewer.js            Three.js 장면, 라우팅, 모션 UI, GLB 검증
web/models/suwon.glb         뷰어가 자동으로 불러오는 수원이
web/models/goyang.glb        뷰어가 자동으로 불러오는 고양고양이
suwon.glb, goyang.glb        같은 모델의 루트 원본
suwoni-private-study.blend   수원이 Blender 원본
goyang-goyangi-private-study.blend  고양고양이 Blender 원본
docs/                        캐릭터별 제작기와 뷰어 문서, 개발기
```

`private-output/`은 검수용 렌더와 라이브 스크린샷을 두는 로컬 폴더이며 저장소에 포함하지 않습니다.

## 수원이 Blender 아카이브

[통합 Blender 파일](suwoni-private-study.blend)을 열면 **손을 든 2016 기본형**이 먼저 열린다. 양팔을 내린 전신 동작과 표정 연구는 별도 장면이다. [기본형 그대로의 원본](archive/suwoni-2016-base-cded5a9.blend)과 [복원 개발기](docs/20261123-suwoni-restore.ko.md)도 보관했다. 웹에서도 기본형과 응용형을 다른 주소와 파일로 분리한다.

## 모델 다시 만들기

Blender 4.3.2 기준입니다. 네트워크 연결이나 추가 애드온 없이 실행합니다.

```sh
blender -b --python tooling/build-suwoni.py -- /tmp/suwoni-expressions.blend /tmp/suwoni-expressions.glb
blender -b --python tooling/build-goyangi.py -- goyang-goyangi-private-study.blend goyang.glb
```

검수 렌더:

```sh
blender -b --python tooling/check-render.py -- <출력 폴더>
```

`check-render.py`는 정면, 사선, 측면, 후면과 각 모션의 중간 프레임을 렌더합니다. 팔이 머리로 들어가거나 표면이 찢어지는 문제는 이 렌더를 눈으로 보면서 잡았습니다.

프리미티브 예제:

```sh
blender -b -t 8 --python-exit-code 1 --python tooling/demo.py -- --quick
```

`build/studio-demo/`에 열어서 편집할 수 있는 블렌더 파일과 PNG 4장이 생깁니다. `--quick`을 빼면 720px로 렌더링합니다.

## 웹 뷰어 빌드

```sh
cd web
npm install
npm run build
```

`npm run build`는 먼저 `build:history`로 통합 개발기를 생성해 `web/index.html`의 이력 영역에 넣고, esbuild로 `web/src/viewer.js`를 `web/app.js`로 묶습니다. 결과물은 `index.html`, `style.css`, `app.js`, `models/`이며 이 네 가지를 정적 호스팅합니다. 문서 원문은 `docs/integrated-history.md`이고, `web/history/history.generated.*` 생성물을 직접 편집하지 않습니다.

배포에서는 잠금 파일의 의존성으로 현재 소스에서 번들을 다시 만듭니다.

## 배포

Cloudflare Pages 프로젝트 `krcitychars`가 이 저장소의 `main` 브랜치를 바라보고 있습니다. GitHub Actions는 쓰지 않고 Cloudflare의 Git 연동이 직접 빌드합니다.

| 항목 | 값 |
| --- | --- |
| 프로젝트 | `krcitychars` (`https://krcitychars.pages.dev`) |
| 저장소와 분기 | `hslcrb/korea-cities-characters`, `main` |
| 프레임워크 | 없음 |
| 빌드 명령 | `cd web && npm install && npm run build && rm -rf dist && mkdir dist && cp index.html style.css app.js dist && cp -r models dist` |
| 출력 디렉터리 | `web/dist` |
| 사용자 도메인 | `krcitychars.rhee.life`, DNS `CNAME`이 `krcitychars.pages.dev`를 가리킴 |

`main`에 푸시하면 새 배포가 만들어집니다. 저장소 루트의 `README.md`는 빌드 출력에 포함되지 않습니다. 통합 개발기 원문은 빌드 때 `index.html`의 이력 영역에 반영되므로, 이 문서를 바꾸면 생성된 본문도 함께 확인해야 합니다. `index.html`의 스크립트 주소에는 캐시 갱신용 `?v=8`가 붙어 있습니다.

## 검증

의존성을 설치한 뒤 저장소 루트에서 `node tooling/verify-models.mjs`로 웹 복사본의 일치 여부와 GLB의 리그·모션을 다시 검사할 수 있습니다.

- 두 GLB를 Three.js `GLTFLoader`로 파싱해 메시·노드·스킨과 수원이 기본형 5개 / 응용형 10개 / 고양고양이 5개 동작을 확인했습니다. 외부 URI를 참조하는 버퍼나 이미지는 없습니다.
- 라이브 `/`는 200, `/app.js`는 200, `/models/suwon.glb`와 `/models/goyang.glb`는 `model/gltf-binary`로 200입니다.
- 라이브 화면에서 `#suwon`과 `#goyang`이 각각 모델을 불러오고, 인사와 기쁨 버튼으로 모션이 전환되는 것을 스크린샷으로 확인했습니다.
- GLB SHA-256: 수원이 `b1c2f2ba927d19a25cf992a437df6db4193382638b5591f010b13d6744f081d1`, 고양고양이 `95676ba6fb55ce550508b57538ad7c3a0f47c36869b812cab7e16597b5296f5b`

## 알려진 한계

- 팔꿈치와 무릎 중간 본이 없어, 팔을 크게 올리면 표면이 조금 구겨지거나 머리 뒤로 가려집니다. 그래서 인사 모션의 각도를 낮춰 잡았습니다.
- 모델은 공개된 2D 자료와 3D 이미지를 관찰해 만든 근사입니다. 실제 3D 깊이, 재질 광택, 공식 색의 렌더 값을 정확히 재현하지 않습니다.
- WebGL2가 없는 브라우저에서는 3D 캔버스와 조작 버튼을 숨깁니다. 도시 목록과 공식 자료 링크는 그대로 사용할 수 있습니다.
- Pages가 없는 경로에도 `index.html`을 200으로 돌려주기 때문에, 모델 파일이 없을 때 HTML이 대신 오더라도 GLB 검사에서 거르고, 다른 물체를 표시하지 않고 재시도 안내를 보여줍니다.

## 참여와 라이선스

새 도시를 제안할 때는 지자체 공식 페이지와 이용 조건을 먼저 남겨 주세요. 재현에 쓴 자료는 링크로 관리하고, 공개 허락이 확인된 에셋인지 기술 코드와 별도로 검토합니다.

직접 작성한 코드와 문서는 [MIT](LICENSE)입니다. 지자체 캐릭터, 상표 및 외부 자료에는 이 라이선스가 적용되지 않습니다. 지자체가 배포한 공식 이미지 원본은 이 공개 저장소에 포함하지 않으며, 저장소의 GLB는 공개된 공식 자료를 관찰해 직접 모델링한 결과입니다.

수원시 자료는 공공누리 제4유형, 고양시 자료는 공공누리 제3유형 표기를 따릅니다. 두 조건 모두 변경 금지를 포함하므로, 공식 제공 원본의 이용에는 해당 조건을 따릅니다. 이 저장소의 별도 제작 모델은 공식 원본이나 공식 인증 자산이 아니며, 캐릭터 관련 권리는 코드의 MIT 라이선스에 포함되지 않습니다. [공공누리 4유형](https://www.kogl.or.kr/info/licenseType4.do), [공공누리 3유형](https://www.kogl.or.kr/info/licenseType3.do)
