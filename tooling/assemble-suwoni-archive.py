# SPDX-License-Identifier: MIT
"""Collect three artist-owned snapshots as independent, local Blender scenes.

blender -b -t 6 original.blend --python-exit-code 1 \
  --python tooling/assemble-suwoni-archive.py -- poses.blend face.blend combined.blend
"""
import hashlib
import sys
from pathlib import Path

import bpy

poses, face, output = (Path(p).resolve() for p in sys.argv[sys.argv.index("--")+1:])
original = Path(bpy.data.filepath).resolve()
assert len({original,poses,face,output}) == 4, "Use separate source and output files"
assert len(bpy.data.scenes) == 1
old = bpy.context.scene
old.name = "01 · 기본형 (원본)"
names = ("01 · 기본형 (원본)", "02 · 전신 동작 10종", "03 · 동작·표정 (응용형)")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mark(scene, source, pairs):
    scene["archive_source_sha256"] = sha(source)
    for name, action in pairs:
        assert action is not None, name
        action["archive_source_action"] = name
        action["archive_source_sha256"] = scene["archive_source_sha256"]
        action.use_fake_user = True


mark(old,original,[(action.name,action) for action in bpy.data.actions])
for path,name in zip((poses,face),names[1:]):
    # Appending a scene alone can omit fake-user-only body actions. Load the
    # whole action list from that same library as well.
    with bpy.data.libraries.load(str(path),link=False) as (source,target):
        assert len(source.scenes) == 1, path.name
        action_names = list(source.actions)
        target.scenes = list(source.scenes)
        target.actions = action_names.copy()
    scene, = target.scenes
    assert scene is not None, path.name
    scene.name = name
    mark(scene,path,zip(action_names,target.actions))

bpy.context.window.scene = old
assert bpy.context.scene == old
# Blender may retain transient Library bookkeeping for Append. No ID
# used by the archive may be linked; packed images remain internal.
assert all(x.library is None for category in (
    bpy.data.scenes,bpy.data.objects,bpy.data.meshes,bpy.data.armatures,
    bpy.data.actions,bpy.data.materials,bpy.data.images,
) for x in category), "Archive must not reference linked IDs"
notes = bpy.data.texts.new("START HERE · 수원이 장면 안내")
notes.write(
    "01 · 기본형 (원본): 첨부에 나온 손 든 기본형. 파일을 열면 이 장면으로 시작합니다.\n"
    "02 · 전신 동작 10종: 양팔을 내린 중립형은 응용 장면으로만 보관합니다.\n"
    "03 · 동작·표정 (응용형): 새 표정이 몸 동작과 함께 들어 있습니다. 01은 그대로 둡니다.\n"
    "작업할 장면은 상단 Scene 목록에서 고릅니다.\n"
    "NLA가 있는 표정 장면에서는 몸과 얼굴의 같은 이름 트랙을 함께 켭니다.\n"
    "세 장면을 각각 보존했으므로 메시, 리그, 카메라, 텍스처를 공유하도록 치환하지 않았습니다.\n"
)
output.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
print("Saved",output,output.stat().st_size,"B; active scene:",old.name)
