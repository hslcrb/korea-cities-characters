# 수원이 Blender 기본형 복원과 데이터 보존 기록

> 이 문서는 **일시 정지 당시 복원 스냅샷**이다. 이어진 표정 작업과 현재 장면은 [표정 개발기](20261123-suwoni-face.ko.md)에서 확인한다.

## 요청을 다시 해석한 부분

양팔을 내리고 서는 것과 표정 변화는 **새로 추가하는 응용형**이었다. 손을 든 2016 수원이 기본형을 교체하라는 뜻이 아니었다. 그래서 표정 연구를 멈춘 상태에서 먼저 별도 브랜치에 저장했고, 이번 `main` 변경은 요청받은 Blender 작업 파일의 복원과 데이터 통합에 한정했다. 기존 웹 코드와 게시용 GLB, 고양고양이에는 손대지 않았다.

## 복원할 버전을 고른 근거

사용자가 보여 준 이미지는 턱 사선, 얼굴 정면, 손가락, 뒤쪽 목의 4행 × 이전·수정·점토 3열 확대판이다. 이를 GitHub에 이미 보관된 [수원이 확대 비교판](https://github.com/hslcrb/korea-cities-characters/blob/cded5a9a2b7e6425617fa535ccefe749fcc4ed2f/docs/renders/suwoni-macro-audit.jpg)과 RGB 픽셀 단위로 비교해 동일함을 확인했다. 첨부 원본은 공개 저장소에 복사하지 않았다. 가운데 **CURRENT** 컷이 담긴 [`cded5a9`](https://github.com/hslcrb/korea-cities-characters/commit/cded5a9a2b7e6425617fa535ccefe749fcc4ed2f)에서 Blender 원본을 꺼냈다.

- [복원한 원본 `.blend`](../archive/suwoni-2016-base-cded5a9.blend): Git에 있던 바이트 그대로. SHA-256 `c74c35517d4f2b05b27f09e5a6d9badfdc376e281c892a4a845c2225c2a79e6e`.
- [당시 세 장면을 담은 통합 `.blend`](https://github.com/hslcrb/korea-cities-characters/blob/0b92954cbea9c8216e05ff89148ebe9095b64682/suwoni-private-study.blend): 10,638,729 B, SHA-256 `386ca51ac5f1d20ea945687c3638695644a0884d4bf94f3be0153728d96dcca8`.
- [표정 작업 중단 체크포인트](https://github.com/hslcrb/korea-cities-characters/tree/archive/suwoni-facial-wip-20261123): `122fbf5`에 원래 프로젝트, 대응 GLB, 코드, 검증, 8컷 스틸을 저장했다. 표정 연구는 이 브랜치로 재개할 수 있으며 운영 버전으로 승격하지 않았다.

## 한 파일에 넣되 데이터를 덮어쓰지 않은 방법

텍스처나 리깅을 강제로 한 캐릭터 객체에 절충해 섞으면, 다른 기본 자세나 애니메이션의 본 참조를 망가뜨릴 수 있다. 대신 원본 파일을 열고 나머지 두 Blender 장면을 **Append(가져와 로컬 복사)** 했다. 그러므로 하나의 파일 안에서 장면을 골라 변경할 수 있으며 다른 버전의 메시, 본, 재질은 대체하지 않는다. 현재 장면과 무관하게 보관되던 동작도 Blender 저장 시 버리지 않도록 원본 액션 목록을 함께 가져와 보존했다.

| 장면 | 내용 | 본 | 동작 데이터 | 얼굴 키 |
| --- | --- | ---: | --- | --- |
| **01 · 기본형 (원본)** | 파일을 열면 나오는 장면. 첨부에서 본 손 든 모습 | 11 | 몸 5개 | 없음 |
| 02 · 전신 동작 10종 | 양팔을 내린 서기, 걷기·달리기 등 응용형 | 15 | 몸 10개 | 없음 |
| 03 · 표정 연구 (일시 정지) | 표정을 몸짓에 연결한 미완성 후보 | 15 | 몸 10개와 얼굴 10개 | 기준 1개와 표정 5개 |

Blender 상단의 **Scene** 목록에서 장면을 바꿀 수 있다. 세 번째 장면에서는 NLA 편집기에서 몸과 얼굴의 같은 이름 트랙을 함께 선택해야 맞물린 결과를 볼 수 있다. 통합 파일의 텍스트 블록 `START HERE · 수원이 장면 안내`에도 이 내용을 적었다. 기본형만 편집할 때는 별도 원본을 기준으로 삼을 수 있다.

## 검증

Blender 4.3.2에서 각 소스와 통합 파일을 다시 열었다. 세 원본 파일을 임시로 다른 이름으로 옮겨 둔 상태에서도 통합 파일이 열렸고, 파일을 처음 열 때 활성 장면이 **01 · 기본형 (원본)** 인 것을 확인했다. 세 장면의 메시 정점·면·UV·스킨, 본 행렬, 내부 텍스처, 카메라·조명의 원래 값, 얼굴 키 좌표, 액션 키와 핸들, NLA 연결을 각각 비교해 원본과 일치했다. 이는 통합 작업에서 기록값을 잃지 않았다는 검증이고, 미완성인 표정의 시각 품질을 최종 승인했다는 뜻은 아니다.

처음 Append 후 비활성 장면의 `matrix_world`만 비교하자 카메라가 항등행렬로 나왔다. 비활성 장면에서 계산되지 않은 화면 상태와 저장된 저작 데이터를 분리해야 했다. 각 장면의 프레임을 갱신하고, 카메라·조명은 저작 위치·회전·스케일 기준으로 비교해 의도와 실제 파일을 확인했다.

## 다시 조립하는 명령

서로 다른 경로에 세 파일을 두고 실행한다. 아카이브 저장 경로와 소스 경로는 반드시 다르게 지정한다.

```sh
git show cded5a9:suwoni-private-study.blend > /tmp/suwoni-original.blend
git show 33d7206:suwoni-private-study.blend > /tmp/suwoni-poses.blend
git fetch origin archive/suwoni-facial-wip-20261123
git show FETCH_HEAD:suwoni-private-study.blend > /tmp/suwoni-face-wip.blend
blender -b /tmp/suwoni-original.blend --python-exit-code 1 \
  --python tooling/assemble-suwoni-archive.py -- \
  /tmp/suwoni-poses.blend /tmp/suwoni-face-wip.blend /tmp/suwoni-combined.blend
blender -b /tmp/suwoni-combined.blend --python-exit-code 1 \
  --python tooling/check-suwoni-archive.py -- /tmp/suwoni-combined.json
```

Git에 넣은 통합본은 Blender가 쓴 Zstandard 스트림을 무손실로 한 번 더 압축해 용량만 줄였다. 기본형 원본은 재압축하지 않았다. `tooling/build-suwoni.py`는 이후 응용형 웹 모델을 다시 만들 때 쓰는 도구이므로, 통합본을 덮지 않도록 출력 경로를 반드시 별도로 지정한다.
