// SPDX-License-Identifier: MIT
// 동작: npm --prefix web ci && node tooling/verify-models.mjs
// Usage: npm --prefix web ci && node tooling/verify-models.mjs
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {AnimationMixer, Box3, Vector3} from '../web/node_modules/three/build/three.module.js';
import {GLTFLoader} from '../web/node_modules/three/examples/jsm/loaders/GLTFLoader.js';

// Node has no browser image decoder. Validate the embedded authored PNG header and
// supply its size to Three.js so the same loader can exercise the meshes and rig.
// The actual texture appearance is checked separately in Blender/WebGL.
globalThis.self = globalThis;
const png = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);
globalThis.createImageBitmap = async blob => {
    const bytes = Buffer.from(await blob.arrayBuffer());
    assert.ok(bytes.length >= 45 && bytes.subarray(0, 8).equals(png));
    assert.equal(bytes.readUInt32BE(8), 13);
    assert.equal(bytes.toString('ascii', 12, 16), 'IHDR');
    const width = bytes.readUInt32BE(16), height = bytes.readUInt32BE(20);
    assert.ok(width > 0 && width <= 4096 && height > 0 && height <= 4096);
    return {width, height, close() {}};
};

const sharedClips = ['Happy', 'Idle', 'Shy', 'Surprised', 'Wave'];
const suwonClips = ['Bow', 'Crouch', 'Jump', 'Run', 'Walk'];
for (const id of ['suwon', 'suwon-expressions', 'goyang']) {
    const clips = [...sharedClips, ...(id === 'suwon-expressions' ? suwonClips : [])].sort();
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
    let skins = 0, mappedSkins = 0;
    gltf.scene.traverse(object => {
        if (!object.isSkinnedMesh) return;
        skins++;
        if (object.material.map?.image?.width > 0) mappedSkins++;
        assert.equal(object.skeleton.bones.length, id === 'suwon-expressions' ? 15 : 11);
    });
    assert.ok(skins > 0);
    if (json.images?.length) assert.ok(mappedSkins > 0, `${id}: embedded map not loaded on a skinned mesh`);
    const mixer = new AnimationMixer(gltf.scene);
    const positions = new Map();
    for (const clip of gltf.animations) {
        const action = mixer.clipAction(clip).reset().play();
        mixer.update(clip.duration * 0.45);
        // 포즈 변경 후 변형된 메시의 크기를 검사한다. / Check deformed bounds after sampling.
        gltf.scene.updateMatrixWorld(true);
        const size = new Box3().setFromObject(gltf.scene, true).getSize(new Vector3());
        assert.ok(size.toArray().every(value => Number.isFinite(value) && value > 0), clip.name);
        const sample = Object.fromEntries(['handR','handL','head','footR','footL'].map(name => {
            const joint = gltf.scene.getObjectByName(name);
            return [name, joint?.getWorldPosition(new Vector3())];
        }));
        positions.set(clip.name, {sample, size});
        action.stop();
    }
    if (id === 'suwon') {
        assert.equal(createHash('sha256').update(bytes).digest('hex'),
                     'b1c2f2ba927d19a25cf992a437df6db4193382638b5591f010b13d6744f081d1',
                     'the original hand-raised asset must remain byte-exact');
        assert.ok(json.meshes.every(m=>m.primitives.every(p=>!p.targets)),
                  'the restored default must not contain expression morphs');
    }
    if (id === 'suwon-expressions') {
        const idle = positions.get('Idle').sample;
        const raised = positions.get('Wave').sample;
        assert.ok(idle.handR && idle.handL && idle.head, 'Suwoni hand/head nodes');
        assert.ok(idle.head.y - Math.max(idle.handR.y, idle.handL.y) > 0.7, 'Idle must visibly lower both hands');
        let face;
        gltf.scene.traverse(object => { if (object.isSkinnedMesh) face = object; });
        assert.deepEqual(Object.keys(face.morphTargetDictionary), ['Smile','Gasp','Bashful','Focus','Blink']);
        const offsets = face.geometry.morphAttributes.position;
        const rest = face.geometry.getAttribute('position');
        for (const attr of offsets) {
            let changed = 0;
            for (let k=0;k<attr.count;k++) {
                if (Math.hypot(attr.getX(k),attr.getY(k),attr.getZ(k)) < 1e-6) continue;
                changed++;
                assert.ok(rest.getY(k) > 1.42, 'Facial weights must not move the limbs or belly');
            }
            assert.ok(changed > 1000 && changed < rest.count*.28, 'Face target must be local and nonempty');
        }
        assert.ok(json.meshes[0].primitives[0].targets.every(t=>json.accessors[t.POSITION].sparse),
                  'Facial displacement uses sparse GLB accessors');
        const expressionAt = (name,where) => {
            const clip = gltf.animations.find(c => c.name === name);
            assert.equal(clip.tracks.filter(t=>t.name.endsWith('.morphTargetInfluences')).length,1);
            const action = mixer.clipAction(clip).reset().play();
            mixer.update(clip.duration * where);
            const value = [...face.morphTargetInfluences];
            action.stop();
            return value;
        };
        for (const [motion,phase,key,threshold] of [
            ['Idle',.455,'Blink',.90],['Wave',.25,'Smile',.73],['Happy',.25,'Smile',.92],
            ['Surprised',.26,'Gasp',.92],['Shy',.30,'Bashful',.89],['Run',.28,'Focus',.78],
            ['Jump',.41,'Gasp',.59],
        ]) {
            const w=expressionAt(motion,phase)[face.morphTargetDictionary[key]];
            assert.ok(w>=threshold, `${motion} must reach ${key}: ${w}`);
        }
        assert.ok(expressionAt('Idle',.18).every(w=>w<1e-5),'Idle must return to neutral after/before blink');
        for(const name of clips) {
            const first=expressionAt(name,0), last=expressionAt(name,1-1e-5);
            assert.ok(first.every((v,i)=>Math.abs(v-last[i])<.035), name+' face loop must close');
            for(const phase of [.125,.25,.375,.5,.625,.75,.875]) {
                const w=expressionAt(name,phase);
                assert.ok(w.every(v=>v>=-1e-5&&v<=1.00001)&&w.reduce((a,b)=>a+b,0)<=1.03,
                          name+' facial blend must not exceed the authored bounds');
            }
        }

        assert.ok(raised.handR.y - idle.handR.y > 1.0, 'Wave must raise the greeting hand');
        const crouch = positions.get('Crouch');
        assert.ok(crouch.size.y < positions.get('Idle').size.y - 0.12, 'Crouch must have a lower body silhouette');
        const airborne = positions.get('Jump').sample;
        assert.ok(Math.min(airborne.footL.y, airborne.footR.y) - Math.max(idle.footL.y, idle.footR.y) > 0.16, 'Jump must lift both feet');
        const trajectory = (name, phase) => {
            const clip = gltf.animations.find(c => c.name === name);
            const action = mixer.clipAction(clip).reset().play();
            mixer.update(clip.duration * phase);
            gltf.scene.updateMatrixWorld(true);
            const foot = side => gltf.scene.getObjectByName('foot'+side).getWorldPosition(new Vector3());
            const a = foot('L'), b = foot('R');
            const bottom = new Box3().setFromObject(gltf.scene, true).min.y;
            action.stop();
            return { stride: a.z - b.z, bottom };
        };
        for (const name of ['Walk', 'Run']) {
            const a = trajectory(name, 0), b = trajectory(name, 0.50);
            assert.ok(Math.abs(a.stride - b.stride) > .4 && a.stride * b.stride < 0, name + ' must alternate the feet');
        }
        const floor = trajectory('Idle', 0).bottom;
        for(const name of ['Idle','Wave','Walk','Run','Jump','Crouch','Bow','Happy','Shy','Surprised']){
            const min = Math.min(...Array.from({length:9}, (_,i)=>trajectory(name,i/9).bottom))-floor;
            console.log(name, "minimum floor offset at 9 samples:", min.toFixed(4));
            assert.ok(min > -.08, name + ' must not visibly sink into the plinth');
        }
    }
    console.log(`${id}: ${bytes.length} B; ${json.meshes.length} meshes; ${clips.length} clips; sha256 ${createHash('sha256').update(bytes).digest('hex')}`);
}
