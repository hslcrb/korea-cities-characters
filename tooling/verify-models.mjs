// SPDX-License-Identifier: MIT
// 동작: npm --prefix web ci && node tooling/verify-models.mjs
// Usage: npm --prefix web ci && node tooling/verify-models.mjs
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {AnimationMixer, Box3, Vector3} from '../web/node_modules/three/build/three.module.js';
import {GLTFLoader} from '../web/node_modules/three/examples/jsm/loaders/GLTFLoader.js';

const clips = ['Happy', 'Idle', 'Shy', 'Surprised', 'Wave'];
for (const id of ['suwon', 'goyang']) {
    const bytes = readFileSync(new URL(`../${id}.glb`, import.meta.url));
    const liveCopy = readFileSync(new URL(`../web/models/${id}.glb`, import.meta.url));
    assert.ok(bytes.equals(liveCopy), `${id}: root and static copy differ`);
    assert.equal(bytes.toString('ascii', 0, 4), 'glTF');
    assert.equal(bytes.readUInt32LE(4), 2);
    assert.equal(bytes.readUInt32LE(8), bytes.length);
    assert.ok(bytes.length < 12 * 1024 ** 2, `${id}: above the viewer limit`);
    const jsonEnd = 20 + bytes.readUInt32LE(12);
    assert.equal(bytes.readUInt32LE(16), 0x4e4f534a);
    assert.ok(jsonEnd <= bytes.length);
    const json = JSON.parse(bytes.toString('utf8', 20, jsonEnd));
    assert.ok([...(json.buffers ?? []), ...(json.images ?? [])].every(item => !item.uri));
    const gltf = await new GLTFLoader().parseAsync(
        bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.length), '');
    assert.deepEqual(gltf.animations.map(clip => clip.name).sort(), clips);
    let skins = 0;
    gltf.scene.traverse(object => {
        if (!object.isSkinnedMesh) return;
        skins++;
        assert.equal(object.skeleton.bones.length, 9);
    });
    assert.ok(skins > 0);
    const mixer = new AnimationMixer(gltf.scene);
    for (const clip of gltf.animations) {
        const action = mixer.clipAction(clip).reset().play();
        mixer.update(clip.duration * 0.45);
        // 포즈 변경 후 변형된 메시의 크기를 검사한다. / Check deformed bounds after sampling.
        gltf.scene.updateMatrixWorld(true);
        const size = new Box3().setFromObject(gltf.scene, true).getSize(new Vector3());
        assert.ok(size.toArray().every(value => Number.isFinite(value) && value > 0), clip.name);
        action.stop();
    }
    console.log(`${id}: ${bytes.length} B; ${json.meshes.length} meshes; ${clips.length} clips; sha256 ${createHash('sha256').update(bytes).digest('hex')}`);
}
