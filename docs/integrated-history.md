# Korea Cities Characters — integrated development history

Source: https://github.com/hslcrb/korea-cities-characters/tree/442757bbae1f4bce49f3842f0abe25eb8a62b3c1
Status: PARTIAL — code and history metadata review, not a new render or licensing certification.

## ko
도시 마스코트를 3D로 관찰하는 비공식 팬 프로젝트다. 초기 독립 Blender 스튜디오와 프리미티브 예제에서 도시별 정적 웹 뷰어로 확장했다. 게시 철회와 복구 이력이 있으며, 현재 문서는 공식 자산 배포처가 아니라고 명시한다. [E1] [E10] [E11]
수원이의 손을 든 2016 기본형과 양팔을 내린 응용형을 구분한다. 과거 복원 기록은 기존 장면을 덮지 않고 Blender Append로 보존했으며, 기본형 11본과 응용형 15본을 별도 관리했다고 설명한다. 현재 해시 라우트도 기본형과 표정형을 분리한다. [E2] [E7]
수원이 표면 코드에는 1536 픽셀 색상 아틀라스와 타원 마스크, 턱 색의 연속 전이가 있다. 과거 확대 검수에서는 점토 렌더와 색상 렌더를 비교하여 형상과 UV 문제를 구별하고, 턱 UV 수정 중 목에 생긴 색 번짐을 재수정했다고 기록했다. 이번 조사에서는 코드와 문서를 읽었으며 렌더를 다시 보거나 실행하지 않았다. [E8] [E9]
고양고양이의 현재 제작 코드는 서 있는 몸의 머리·귀·팔다리·꼬리를 합치고 복셀 리메시와 감면을 적용하며, 눈과 무늬를 1024 픽셀 아틀라스에 그린다. 초기 관찰 노트의 앉은 자세와 현재 코드의 서 있는 자세를 혼동하지 않는다. 리본과 패드 개선도 기록되어 있다. [E4] [E12] [E9]
웹 뷰어는 Three.js AnimationMixer의 0.28초 전환과 경과 시간 기반 프레임 루프를 사용한다. 허용 경로만 모델을 요청하고 GLB 헤더·길이·외부 URI를 확인한다. WebGL 실패 시 도시 탐색을 남기며 이전 요청의 모델은 epoch로 무효화한다. [E3] [E6] [E7]
원본 main과 표정 연구 보관 브랜치의 조사 목록에는 중복 제거 후 44개 커밋과 43개 부모 관계가 있다. 현재 tree의 추적 파일은 69개이며 GLB 3쌍의 원본과 웹 복사본은 Git blob ID가 같다. 이는 객체 식별 근거이지 Blender 형상, 애니메이션 또는 실제 렌더 검증이 아니다. 태그와 부모별 전체 diff 검토도 미완료다. [E5] [E2]
기존 검증 스크립트는 GLTFLoader로 모델·본·동작을 확인하도록 구성되어 있다. 과거 기록의 검증과 이번 재현을 구분한다. 공식 자료의 변경 금지 조건과 직접 모델링한 자산의 배포 허가는 별개이며, 코드 MIT 라이선스는 캐릭터 권리까지 보장하지 않는다. 공개 자산의 권리 범위는 추가 확인이 필요하다. [E1] [E4] [E13]

## en
This unofficial fan project studies municipal mascots in 3D. It expanded from an independent Blender studio and primitive example to a city-specific static web viewer. Publication was withdrawn and restored in the history; the current documentation states that this is not an official asset distributor. [E1] [E10] [E11]
Suwoni's hand-raised 2016 original and arms-down variant are distinct. Earlier restoration notes describe using Blender Append rather than overwriting scenes, preserving the 11-bone original and 15-bone variant separately. Current hash routes also distinguish the original and expression variant. [E2] [E7]
Suwoni's surface code uses a 1536-pixel color atlas, oval masks and continuous jaw-color transitions. Earlier close-up audits describe comparing clay and colored renders to distinguish geometry from UV problems and correcting a color leak on the neck introduced by a jaw UV revision. This review read code and documents but did not view or rerun the renders. [E8] [E9]
Goyangi's current construction code joins the head, ears, limbs and tail of an upright body, applies voxel remeshing and decimation, and paints eyes and markings onto a 1024-pixel atlas. The seated pose in the early study is distinct from the upright pose in current code. Ribbon and paw-pad revisions are also documented. [E4] [E12] [E9]
The web viewer uses a 0.28-second Three.js AnimationMixer transition and an elapsed-time frame loop. It requests only allowlisted model routes and checks the GLB header, length and external URIs. City navigation remains available if WebGL fails, while an epoch invalidates superseded model requests. [E3] [E6] [E7]
The inventory of original main and the archived expression-study branch contains 44 unique commits and 43 parent edges. The current tree contains 69 tracked files, and 3 pairs of root and web GLBs share Git blob IDs. These identify objects rather than verifying Blender geometry, animation or actual renders. Tag coverage and complete parent-by-parent diff review also remain incomplete. [E5] [E2]
The existing verification script is designed to check models, bones and motions with GLTFLoader. Historical verification is distinct from this run. No-derivatives conditions on official references and permission to distribute independently modeled assets are separate matters; the code's MIT license does not establish character rights. Public asset rights require further review. [E1] [E4] [E13]

## ja
都市のマスコットを3Dで観察する非公式ファンプロジェクトである。独立した Blender スタジオとプリミティブの例から都市別の静的ウェブビューアーへ拡張した。公開の撤回と復旧の履歴があり、現行文書は公式アセット配布元ではないと明記する。 [E1] [E10] [E11]
スウォニの手を上げた2016年の基本形と両腕を下ろした応用形を区別する。以前の復元記録では、シーンを上書きせず Blender Append を使い、11本の基本形と15本の応用形を別々に保存したと説明する。現在のハッシュ経路も基本形と表情応用形を分離する。 [E2] [E7]
スウォニの表面コードには1536ピクセルのカラーアトラス、楕円マスク、顎の色の連続的な遷移がある。過去の拡大検査ではクレイとカラーのレンダーを比較して形状とUVの問題を区別し、顎のUV修正で首に生じた色漏れを再修正したと記録されている。今回はコードと文書を読み、レンダーの実物確認と再実行はしていない。 [E8] [E9]
コヤンイの現行制作コードは立ち姿の頭、耳、四肢、尾を結合し、ボクセルリメッシュとポリゴン削減を適用し、目と模様を1024ピクセルのアトラスに描く。初期観察記録の座り姿と現在のコードの立ち姿は区別する。リボンと肉球の改良も記録されている。 [E4] [E12] [E9]
ウェブビューアーは Three.js AnimationMixer の0.28秒の遷移と経過時間に基づくフレームループを使う。許可された経路のみでモデルを取得し、GLBのヘッダー、長さ、外部URIを検査する。WebGLが失敗しても都市選択を残し、epochで古いモデル要求を無効にする。 [E3] [E6] [E7]
元のmainと表情研究の保管ブランチの一覧は重複除外後44コミット、43親関係を含む。現行ツリーの追跡ファイルは69個で、GLBの3組のルートとウェブのコピーはGit blob IDが一致する。これはオブジェクトの識別根拠であり、Blenderの形状、動作、実際のレンダーの検証ではない。タグと親ごとの全差分の確認も未完了である。 [E5] [E2]
既存の検証スクリプトは GLTFLoader でモデル、ボーン、動作を確認する構成である。過去の検証と今回の再現は区別する。公式参考資料の改変禁止条件と独自制作モデルの配布許可は別の問題であり、コードのMITライセンスはキャラクターの権利を保証しない。公開アセットの権利範囲は追加確認が必要である。 [E1] [E4] [E13]

## Evidence
E1 https://github.com/hslcrb/korea-cities-characters/blob/442757bbae1f4bce49f3842f0abe25eb8a62b3c1/README.md
E2 https://github.com/hslcrb/korea-cities-characters/blob/442757bbae1f4bce49f3842f0abe25eb8a62b3c1/docs/20261123-suwoni-restore.ko.md
E3 https://github.com/hslcrb/korea-cities-characters/blob/442757bbae1f4bce49f3842f0abe25eb8a62b3c1/web/src/viewer.js
E4 https://github.com/hslcrb/korea-cities-characters/blob/442757bbae1f4bce49f3842f0abe25eb8a62b3c1/docs/goyang-goyangi-study.ko.md
E5 https://github.com/hslcrb/korea-cities-characters/tree/442757bbae1f4bce49f3842f0abe25eb8a62b3c1
E6 https://github.com/hslcrb/korea-cities-characters/blob/442757bbae1f4bce49f3842f0abe25eb8a62b3c1/web/src/motion-clock.js
E7 https://github.com/hslcrb/korea-cities-characters/blob/442757bbae1f4bce49f3842f0abe25eb8a62b3c1/web/src/route-state.js
E8 https://github.com/hslcrb/korea-cities-characters/blob/442757bbae1f4bce49f3842f0abe25eb8a62b3c1/tooling/suwoni_surface.py
E9 https://github.com/hslcrb/korea-cities-characters/blob/442757bbae1f4bce49f3842f0abe25eb8a62b3c1/docs/20261123-macro-inspection.ko.md
E10 https://github.com/hslcrb/korea-cities-characters/commit/d863b852c4300da74c5fd830d9e5cc562b3a4c0b
E11 https://github.com/hslcrb/korea-cities-characters/commit/26b38c3f8a590931fa59554accc773f44709a09b
E12 https://github.com/hslcrb/korea-cities-characters/blob/442757bbae1f4bce49f3842f0abe25eb8a62b3c1/tooling/build-goyangi.py
E13 https://github.com/hslcrb/korea-cities-characters/blob/442757bbae1f4bce49f3842f0abe25eb8a62b3c1/tooling/verify-models.mjs
