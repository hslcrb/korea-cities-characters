# Korea Cities Characters

우리 동네의 캐릭터를 관찰하고, 형태를 입체로 읽는 **비공식 팬 프로젝트**입니다. 지방자치단체의 공식 자산 배포처가 아닙니다.

## 도시별 제작기

- 수원시 **수원이**: 공식 정면과 방향별 비례에서 읽히는 특징을 연구했습니다. [자료와 개발기](docs/suwoni-study.ko.md)
- 고양시 **고양고양이**: 공식 3D 이미지의 앉은 포즈, 이마 무늬와 꼬리 리본을 연구했습니다. [자료와 개발기](docs/goyang-goyangi-study.ko.md)

## 웹 3D 뷰어

[krcitychars.rhee.life](https://krcitychars.rhee.life)에서 수원 또는 고양을 고르면 해당 캐릭터 GLB를 `web/models/`에서 자동으로 불러와 렌더링하고, 기본 숨쉬기 모션이 재생됩니다. 화면 아래의 기본·기쁨·인사·수줍·놀람 버튼으로 감정 모션을 바꿀 수 있습니다. 다른 GLB를 보려면 그 도시 화면에서 **GLB 열기**로 기기에서 선택합니다. 배포는 Cloudflare Pages 프로젝트 `krcitychars`가 이 리포의 `main` 브랜치를 바라보고 있어, `main`에 푸시하면 자동으로 빌드·배포됩니다. [정적 배포 및 검증 기록](docs/static-viewer.ko.md)

## 저장소에 있는 것

- `tooling/character_lib.py`·`tooling/build-suwoni.py`·`tooling/build-goyangi.py`: 두 캐릭터를 프리미티브에서부터 재구성하고 리깅·감정 모션까지 만드는 Blender 스크립트. `tooling/check-render.py`: 방향별·모션 중간 프레임 검수 렌더.
- `tooling/demo.py`: 독립 제작한 파란색 링으로 정면·측면·후면과 대표 시점을 검증하는 예제.
- `web/`: 정적 3D 뷰어. `web/src/viewer.js`가 Three.js 장면과 라우팅을 맡고, `web/models/suwon.glb`·`web/models/goyang.glb`를 도시별로 자동 로드합니다.
- `suwon.glb`, `goyang.glb`: 위 뷰어가 쓰는 캐릭터 GLB 원본. `suwoni-private-study.blend`, `goyang-goyangi-private-study.blend`: 해당 모델을 만든 블렌더 원본.
- `docs/suwoni-study.ko.md`: 수원이 조사 출처, 블렌더 작업과 공개 범위. 공식 자료의 사본은 포함하지 않습니다.

## 직접 실행

Blender 4.2 LTS 기준. 별도 패키지나 네트워크 연결 없이 실행합니다.

```sh
blender -b -t 8 --python-exit-code 1 --python tooling/demo.py -- --quick
```

`build/studio-demo/`에 열어서 편집할 수 있는 블렌더 파일과 PNG 4장이 생깁니다. `--quick`을 빼면 720px로 렌더링합니다. `--output` 뒤에 경로를 지정할 수도 있습니다.

## 참여와 라이선스

새 도시를 제안할 때는 지자체 공식 페이지와 이용 조건을 먼저 남겨 주세요. 재현에 쓴 자료는 링크로 관리하고, 공개 허락이 확인된 에셋인지 기술 코드와 별도로 검토합니다.

직접 작성한 코드와 문서는 [MIT](LICENSE)입니다. 지자체 캐릭터, 상표 및 외부 자료에는 이 라이선스가 적용되지 않습니다. 지자체가 배포한 공식 이미지 원본은 이 공개 저장소에 포함하지 않으며, 저장소의 GLB는 공개된 공식 자료를 관찰해 직접 모델링한 결과입니다.
