# Korea Cities Characters — integrated development history

Source: https://github.com/hslcrb/korea-cities-characters/tree/442757bbae1f4bce49f3842f0abe25eb8a62b3c1
Status: PARTIAL — source review, not a new render or licensing certification.

## ko
도시 마스코트를 입체로 관찰하는 비공식 팬 프로젝트다. 수원이의 기본형과 응용형을 분리하고 고양고양이의 리본·발 패드·표면 무늬를 반복 수정했다. [E1] [E2]
수원이 복원 기록은 기존 장면을 덮어쓰지 않고 Blender Append로 별도 장면을 보존했다고 설명한다. 현재 뷰어는 기본형과 표정형을 서로 다른 해시 경로로 제공한다. [E2] [E3]
뷰어는 Three.js의 AnimationMixer와 0.28초 전환을 사용한다. 경로 허용 목록과 GLB 헤더·길이·외부 URI 검사가 있으며, WebGL 실패 시 도시 탐색을 남긴다. [E3]
원본 tree에서 GLB 3쌍의 blob 일치를 확인했다. Blender 실물·렌더·전체 역사 검증은 미완료다. 공식 자료의 변경 금지 조건 때문에 별도 제작 모델의 배포 권한도 자동으로 성립하지 않는다. [E4]

## en
This unofficial fan project studies municipal mascots in three dimensions. It separates Suwoni's original and expression variants and iterates on Goyangi's ribbon, paw pads and surface markings. [E1] [E2]
The restoration notes describe preserving separate Blender scenes using Append rather than overwriting the original. The current viewer exposes the original and expression variants through separate hash routes. [E2] [E3]
The viewer uses Three.js AnimationMixer with a 0.28-second transition. It checks an allowlisted route, GLB header and length, and external URIs; city navigation remains available when WebGL fails. [E3]
The original tree shows matching blobs for 3 GLB pairs. Actual Blender assets, renders and complete history remain unverified. No distribution permission for reconstructed models follows automatically from official references with no-derivatives conditions. [E4]

## ja
都市のマスコットを立体的に観察する非公式ファンプロジェクトである。スウォニの基本形と表情応用形を分離し、コヤンイのリボン、肉球、表面模様を繰り返し修正した。 [E1] [E2]
復元記録では、元の場面を上書きせず Blender の Append で別々のシーンを保存したと説明している。現在のビューアーは基本形と表情応用形を別々のハッシュ経路で提供する。 [E2] [E3]
ビューアーは Three.js の AnimationMixer と 0.28 秒の遷移を使用する。許可された経路、GLB のヘッダー・長さ・外部 URI を検査し、WebGL が失敗しても都市の選択を残す。 [E3]
元のツリーでは GLB 3 組の blob の一致を確認した。Blender の実物、レンダリング、全履歴の検証は未完了である。改変禁止条件付きの公式資料から再制作モデルの配布許可が自動的に得られるわけではない。 [E4]

## Evidence
E1 https://github.com/hslcrb/korea-cities-characters/blob/442757bbae1f4bce49f3842f0abe25eb8a62b3c1/README.md
E2 https://github.com/hslcrb/korea-cities-characters/blob/442757bbae1f4bce49f3842f0abe25eb8a62b3c1/docs/20261123-suwoni-restore.ko.md
E3 https://github.com/hslcrb/korea-cities-characters/blob/442757bbae1f4bce49f3842f0abe25eb8a62b3c1/web/src/viewer.js
E4 https://github.com/hslcrb/korea-cities-characters/blob/442757bbae1f4bce49f3842f0abe25eb8a62b3c1/docs/goyang-goyangi-study.ko.md
