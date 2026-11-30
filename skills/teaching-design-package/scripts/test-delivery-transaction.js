#!/usr/bin/env node
const assert = require('assert');
const crypto = require('crypto');
const childProcess = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const { publishBundle, listZipEntries } = require('./delivery-transaction.js');

const FAULTS = [
  'after_candidate_validation',
  'after_history_reservation',
  'after_archive_snapshot',
  'after_publish_file_1',
  'after_publish_middle_file',
  'before_post_publish_verify',
  'before_work_cleanup',
];

function model(prefix, modules = [
  ['teaching-plan', '授课进度计划表'],
  ['teaching-design', '教学设计方案'],
], supportedModuleSets = [modules]) {
  const modulePdfs = modules.map(([moduleId, suffix]) => ({
    module_id: moduleId,
    public_pdf_suffix: suffix,
    public_pdf_filename: `${prefix}${suffix}.pdf`,
  }));
  return {
    modules: { items: modulePdfs },
    public_delivery: {
      filename_prefix: prefix,
      public_markdown_filename: `${prefix}教学资料.md`,
      public_package_pdf_filename: `${prefix}教学资料.pdf`,
      module_pdfs: modulePdfs,
      supported_module_pdf_suffix_sets: supportedModuleSets.map((suffixSet) => suffixSet.map(([, suffix]) => suffix)),
      expected_public_filenames: [
        `${prefix}教学资料.md`,
        `${prefix}教学资料.pdf`,
        ...modulePdfs.map((item) => item.public_pdf_filename),
      ],
    },
  };
}

function bytesFor(name, version) {
  if (name.endsWith('.md')) return Buffer.from(`# ${version}\n${name}\n`, 'utf8');
  return Buffer.from(`%PDF-1.4\n${version}:${name}\n%%EOF\n`, 'utf8');
}

function makeCandidate(root, runId, packageModel, version) {
  const candidateRoot = path.join(root, '.work', runId, 'candidate');
  fs.mkdirSync(candidateRoot, { recursive: true });
  for (const name of packageModel.public_delivery.expected_public_filenames) {
    fs.writeFileSync(path.join(candidateRoot, name), bytesFor(name, version));
  }
  return candidateRoot;
}

function snapshot(root, ignored = new Set(['.work'])) {
  const result = {};
  if (!fs.existsSync(root)) return result;
  const walk = (directory, relative = '') => {
    for (const entry of fs.readdirSync(directory).sort()) {
      if (!relative && ignored.has(entry)) continue;
      const absolute = path.join(directory, entry);
      const name = relative ? `${relative}/${entry}` : entry;
      const stat = fs.lstatSync(absolute);
      if (stat.isSymbolicLink()) result[name] = `symlink:${fs.readlinkSync(absolute)}`;
      else if (stat.isDirectory()) walk(absolute, name);
      else result[name] = crypto.createHash('sha256').update(fs.readFileSync(absolute)).digest('hex');
    }
  };
  walk(root);
  return result;
}

function publish(root, runId, packageModel, version, options = {}) {
  const candidateRoot = makeCandidate(root, runId, packageModel, version);
  return publishBundle({ root, runId, candidateRoot, packageModel, ...options });
}

function withRoot(callback) {
  const base = fs.mkdtempSync(path.join(os.tmpdir(), 'tdpkg-delivery-'));
  const root = path.join(base, 'delivery');
  fs.mkdirSync(root);
  try {
    callback(root, base);
  } finally {
    fs.rmSync(base, { recursive: true, force: true });
  }
}

function testFirstSameChangeAndGap() {
  withRoot((root) => {
    const firstModel = model('工业机器人');
    assert.strictEqual(publish(root, 'first', firstModel, 'v1').status, 'published');
    const firstSnapshot = snapshot(root);
    const inodeBefore = fs.statSync(path.join(root, firstModel.public_delivery.public_markdown_filename)).ino;
    assert.strictEqual(publish(root, 'same', firstModel, 'v1').status, 'identical');
    assert.deepStrictEqual(snapshot(root), firstSnapshot);
    assert.strictEqual(fs.statSync(path.join(root, firstModel.public_delivery.public_markdown_filename)).ino, inodeBefore);

    fs.mkdirSync(path.join(root, 'history', '001'), { recursive: true });
    fs.writeFileSync(path.join(root, 'history', '001', 'sentinel'), 'one');
    fs.mkdirSync(path.join(root, 'history', '003'), { recursive: true });
    fs.writeFileSync(path.join(root, 'history', '003', 'sentinel'), 'three');
    const historyBefore = snapshot(path.join(root, 'history'));
    const changedModel = model('智能制造');
    const result = publish(root, 'changed', changedModel, 'v2');
    assert.strictEqual(result.status, 'published');
    assert.strictEqual(result.historySequence, '004');
    for (const name of firstModel.public_delivery.expected_public_filenames) {
      assert.deepStrictEqual(fs.readFileSync(path.join(root, 'history', '004', name)), bytesFor(name, 'v1'));
      assert.strictEqual(fs.existsSync(path.join(root, name)), false);
    }
    for (const name of changedModel.public_delivery.expected_public_filenames) {
      assert.deepStrictEqual(fs.readFileSync(path.join(root, name)), bytesFor(name, 'v2'));
    }
    assert.strictEqual(snapshot(path.join(root, 'history'))['001/sentinel'], historyBefore['001/sentinel']);
    assert.strictEqual(snapshot(path.join(root, 'history'))['003/sentinel'], historyBefore['003/sentinel']);
  });
}

function testDynamicRegistryAuthority() {
  withRoot((root) => {
    const n2Modules = [
      ['teaching-plan', '授课进度计划表'],
      ['teaching-design', '教学设计方案'],
    ];
    const n3Modules = [...n2Modules, ['assessment', '考核方案']];
    const supportedModuleSets = [n2Modules, n3Modules];
    const n2Model = model('动态课程', n2Modules, supportedModuleSets);
    publish(root, 'dynamic-n2', n2Model, 'v1');
    const dynamicModel = model('动态课程', n3Modules, supportedModuleSets);
    const result = publish(root, 'dynamic-n3', dynamicModel, 'v2');
    assert.strictEqual(result.expectedNames.length, 5);
    assert.strictEqual(fs.existsSync(path.join(root, 'history', '001')), true);
    const backToN2 = publish(root, 'dynamic-back-n2', n2Model, 'v3');
    assert.strictEqual(backToN2.historySequence, '002');
    assert.deepStrictEqual(
      Object.keys(snapshot(root)).filter((name) => !name.startsWith('history/')).sort(),
      n2Model.public_delivery.expected_public_filenames.sort(),
    );
    const overlapping = model('重叠课程', [
      ['short', '方案'],
      ['long', '教学方案'],
    ]);
    const before = snapshot(root);
    assert.throws(() => publish(root, 'overlap', overlapping, 'v4'), /overlap/i);
    assert.deepStrictEqual(snapshot(root), before);

    for (const [index, attachment] of ['动态课程私人附件.pdf', '动态课程教学设计方案补充.pdf'].entries()) {
      fs.writeFileSync(path.join(root, attachment), bytesFor(attachment, 'private'));
      const attachmentBefore = snapshot(root);
      assert.throws(() => publish(root, `unknown-${index}`, dynamicModel, 'v4'), /fail.closed|incomplete|registry/i);
      assert.deepStrictEqual(snapshot(root), attachmentBefore);
      fs.unlinkSync(path.join(root, attachment));
    }
  });
}

function testCleanupAndCandidateExchangeFailClosed() {
  withRoot((root, base) => {
    const outside = path.join(base, 'outside');
    fs.mkdirSync(path.join(outside, 'victim'), { recursive: true });
    fs.writeFileSync(path.join(outside, 'victim', 'sentinel'), 'keep');
    fs.symlinkSync(outside, path.join(root, '.work'));
    const result = childProcess.spawnSync(
      process.execPath,
      [require.resolve('./delivery-transaction.js'), 'cleanup', root, 'victim'],
      { encoding: 'utf8' },
    );
    assert.notStrictEqual(result.status, 0);
    assert.strictEqual(fs.readFileSync(path.join(outside, 'victim', 'sentinel'), 'utf8'), 'keep');
  });
  withRoot((root, base) => {
    const packageModel = model('交换课程');
    const runId = 'candidate-exchange';
    const candidateRoot = makeCandidate(root, runId, packageModel, 'candidate');
    const outside = path.join(base, 'outside-candidate');
    fs.mkdirSync(outside);
    for (const name of packageModel.public_delivery.expected_public_filenames) {
      fs.writeFileSync(path.join(outside, name), bytesFor(name, 'outside'));
    }
    const outsideBefore = snapshot(outside, new Set());
    const originalExec = childProcess.execFileSync;
    let exchanged = false;
    childProcess.execFileSync = function patched(command, args, options) {
      if (!exchanged && args[1] === 'held' && args[2] === 'move') {
        exchanged = true;
        fs.renameSync(candidateRoot, `${candidateRoot}-original`);
        fs.symlinkSync(outside, candidateRoot);
      }
      return originalExec.call(this, command, args, options);
    };
    try {
      assert.throws(() => publishBundle({ root, runId, candidateRoot, packageModel }), /safe.fs|symlink/i);
    } finally {
      childProcess.execFileSync = originalExec;
    }
    assert.deepStrictEqual(snapshot(outside, new Set()), outsideBefore);
    assert.deepStrictEqual(snapshot(root), {});
  });
  testRealRootReplacementLeavesReplacementUntouched();
}

function testRealRootReplacementLeavesReplacementUntouched() {
  withRoot((root, base) => {
    const oldModel = model('原课程');
    publish(root, 'root-swap-seed', oldModel, 'old');
    const originalBefore = snapshot(root);
    const replacement = path.join(base, 'replacement');
    fs.mkdirSync(replacement);
    for (const name of [...oldModel.public_delivery.expected_public_filenames, ...model('新课程').public_delivery.expected_public_filenames]) {
      fs.writeFileSync(path.join(replacement, name), bytesFor(name, 'replacement-user'));
    }
    fs.mkdirSync(path.join(replacement, 'history', '777'), { recursive: true });
    fs.writeFileSync(path.join(replacement, 'history', '777', 'sentinel'), 'replacement-history');
    const replacementBefore = snapshot(replacement, new Set());
    const originalExec = childProcess.execFileSync;
    let exchanged = false;
    childProcess.execFileSync = function patched(command, args, options) {
      if (!exchanged && args[1] === 'held' && args[2] === 'move') {
        exchanged = true;
        fs.renameSync(root, `${root}-held`);
        fs.renameSync(replacement, root);
      }
      return originalExec.call(this, command, args, options);
    };
    try {
      assert.throws(() => publish(root, 'root-swap', model('新课程'), 'new'), /identity|safe.fs/i);
    } finally {
      childProcess.execFileSync = originalExec;
    }
    assert.deepStrictEqual(snapshot(root, new Set()), replacementBefore);
    assert.deepStrictEqual(snapshot(`${root}-held`), originalBefore);
  });
}

function testFaultRollbackMatrix() {
  for (const fault of FAULTS) {
    withRoot((root) => {
      const oldModel = model('旧课程');
      publish(root, 'seed', oldModel, 'old');
      fs.mkdirSync(path.join(root, 'sources'));
      fs.writeFileSync(path.join(root, 'sources', 'user.txt'), 'source');
      fs.mkdirSync(path.join(root, 'history', '001'), { recursive: true });
      fs.writeFileSync(path.join(root, 'history', '001', 'sentinel'), 'history');
      const before = snapshot(root);
      assert.throws(
        () => publish(root, `fault-${fault}`, model('新课程'), 'new', { fault }),
        new RegExp(fault),
      );
      assert.deepStrictEqual(snapshot(root), before, fault);
      assert.strictEqual(fs.existsSync(path.join(root, '.work', `fault-${fault}`)), false);
    });
  }
}

function testUnknownAmbiguousPartialSymlinkAndTraversal() {
  const cases = [
    ['unknown', (root) => fs.writeFileSync(path.join(root, 'notes.txt'), 'user')],
    ['hidden', (root) => fs.mkdirSync(path.join(root, '.teaching-design-package'))],
    ['media', (root) => fs.mkdirSync(path.join(root, 'media'))],
    ['symlink', (root, base) => fs.symlinkSync(path.join(base, 'outside'), path.join(root, 'mystery'))],
    ['partial', (root) => fs.writeFileSync(path.join(root, '残缺课程教学资料.md'), '# partial')],
    ['multiple', (root) => {
      for (const prefix of ['甲课程', '乙课程']) {
        for (const name of model(prefix).public_delivery.expected_public_filenames) {
          fs.writeFileSync(path.join(root, name), bytesFor(name, prefix));
        }
      }
    }],
  ];
  for (const [label, prepare] of cases) {
    withRoot((root, base) => {
      fs.writeFileSync(path.join(base, 'outside'), 'outside');
      prepare(root, base);
      const before = snapshot(root);
      assert.throws(() => publish(root, `reject-${label}`, model('候选课程'), 'new'), /fail.closed|ambiguous|unknown|partial|symlink/i);
      assert.deepStrictEqual(snapshot(root), before, label);
    });
  }
  withRoot((root) => {
    const unsafe = model('安全课程');
    unsafe.public_delivery.expected_public_filenames[0] = '../escape.md';
    assert.throws(() => publish(root, 'traversal', unsafe, 'new'), /relative|component|traversal/i);
  });
}

function testLockAndUnrelatedWorkPreserved() {
  withRoot((root) => {
    fs.mkdirSync(path.join(root, '.work', '.delivery-lock'), { recursive: true });
    fs.mkdirSync(path.join(root, '.work', 'stale-run'), { recursive: true });
    fs.writeFileSync(path.join(root, '.work', 'stale-run', 'evidence.txt'), 'keep');
    const before = snapshot(path.join(root, '.work'), new Set());
    assert.throws(() => publish(root, 'locked', model('课程'), 'new'), /lock/i);
    const after = snapshot(path.join(root, '.work'), new Set());
    assert.strictEqual(after['stale-run/evidence.txt'], before['stale-run/evidence.txt']);
  });
  withRoot((root) => {
    fs.mkdirSync(path.join(root, '.work', 'stale-run'), { recursive: true });
    fs.writeFileSync(path.join(root, '.work', 'stale-run', 'evidence.txt'), 'keep');
    const before = snapshot(path.join(root, '.work'), new Set());
    assert.throws(() => publish(root, 'new-run', model('课程'), 'new'), /stale work/i);
    assert.deepStrictEqual(snapshot(path.join(root, '.work'), new Set()), before);
  });
}

function testHandledSignalsRestoreCurrent() {
  for (const signal of ['SIGINT', 'SIGTERM']) {
    withRoot((root) => {
      const oldModel = model('信号旧课程');
      publish(root, `seed-${signal}`, oldModel, 'old');
      const before = snapshot(root);
      const nextModel = model('信号新课程');
      const runId = `signal-${signal.toLowerCase()}`;
      const candidateRoot = makeCandidate(root, runId, nextModel, 'new');
      const modelPath = path.join(root, '.work', runId, 'evidence-model.json');
      fs.writeFileSync(modelPath, JSON.stringify(nextModel));
      const readyFile = path.join(root, `${runId}.ready`);
      const result = childProcess.spawnSync('bash', ['-c', `
        set +e
        "$NODE" "$SCRIPT" publish "$ROOT" "$RUN_ID" "$CANDIDATE" "$MODEL" &
        pid=$!
        i=0
        while [[ ! -f "$READY" && $i -lt 200 ]]; do sleep 0.01; i=$((i + 1)); done
        [[ -f "$READY" ]] || { kill "$pid" 2>/dev/null; wait "$pid"; exit 99; }
        kill -s "$SIGNAL" "$pid"
        wait "$pid"
        exit $?
      `], {
        encoding: 'utf8',
        env: {
          ...process.env,
          NODE: process.execPath,
          SCRIPT: require.resolve('./delivery-transaction.js'),
          ROOT: root,
          RUN_ID: runId,
          CANDIDATE: candidateRoot,
          MODEL: modelPath,
          READY: readyFile,
          SIGNAL: signal,
          TDPKG_DELIVERY_PAUSE_AT: 'after_publish_file_1',
          TDPKG_DELIVERY_READY_FILE: readyFile,
          TDPKG_DELIVERY_PAUSE_MS: '1000',
        },
      });
      assert.notStrictEqual(result.status, 0, signal);
      assert.strictEqual(result.status, signal === 'SIGINT' ? 130 : 143, `${signal}: ${result.stderr}`);
      fs.unlinkSync(readyFile);
      assert.deepStrictEqual(snapshot(root), before, signal);
      assert.strictEqual(fs.existsSync(path.join(root, '.work', runId)), false);
    });
  }
}

function testMutationGuards() {
  const source = fs.readFileSync(require.resolve('./delivery-transaction.js'), 'utf8');
  const shell = fs.readFileSync(path.join(__dirname, 'teaching-design-package.sh'), 'utf8');
  const packageModel = fs.readFileSync(path.join(__dirname, 'package-model.js'), 'utf8');
  assert.match(source, /expected_public_filenames/);
  assert.match(source, /pathSetEqual/);
  assert.match(source, /nextHistorySequence/);
  assert.doesNotMatch(source, /Markdown-only|current group\s*=\s*\[/i);
  assert.doesNotMatch(source, /find\s+-delete|rmSync\(root\s*,\s*\{\s*recursive:\s*true/);
  assert.match(shell, /delivery-transaction[.]js" publish/);
  assert.match(shell, /\.work\/\$\{run_id\}/);
  assert.doesNotMatch(shell, /cleanup_public_root|\.teaching-design-package|find\s+"\$OUT_DIR"[^\n]*-exec\s+rm/);
  assert.doesNotMatch(shell, /copyFileSync\([^\n]*`\$\{outDir\}/);
  assert.match(packageModel, /expected_public_filenames/);
  assert.match(packageModel, /work_layout/);
  assert.doesNotMatch(packageModel, /hidden_root|\.teaching-design-package/);
}

function testRealRenderPackageCandidateIsolation() {
  withRoot((root, base) => {
    const bin = path.join(base, 'bin');
    fs.mkdirSync(bin);
    const typst = path.join(bin, 'typst');
    fs.writeFileSync(typst, `#!/usr/bin/env bash\nset -euo pipefail\ninput="$2"\noutput="$3"\nprintf '%%PDF-1.4\\n' >"$output"\nshasum -a 256 "$input" | awk '{print $1}' >>"$output"\nprintf '%%%%EOF\\n' >>"$output"\n`);
    fs.chmodSync(typst, 0o755);
    const pdfunite = path.join(bin, 'pdfunite');
    fs.writeFileSync(pdfunite, `#!/usr/bin/env bash\nset -euo pipefail\n[[ "$1" == *teaching-plan.pdf ]]\n[[ "$2" == *teaching-design.pdf ]]\noutput="${'${!#}'}"\nprintf '%%PDF-1.4\\nmerged\\n%%%%EOF\\n' >"$output"\n`);
    fs.chmodSync(pdfunite, 0o755);
    const input = path.join(base, 'package.md');
    fs.copyFileSync(path.join(__dirname, '..', 'templates', 'teaching-design-package-full.md'), input);
    const cli = path.join(__dirname, 'teaching-design-package.sh');
    const env = { ...process.env, PATH: `${bin}:${process.env.PATH}` };
    const run = (extraEnv = {}) => childProcess.spawnSync('bash', [cli, 'render-package', '--pdf', '--input', input, '--out-dir', root], {
      encoding: 'utf8', env: { ...env, ...extraEnv },
    });
    const first = run();
    assert.strictEqual(first.status, 0, first.stderr);
    assert.strictEqual(fs.existsSync(path.join(root, '.teaching-design-package')), false);
    assert.strictEqual(fs.existsSync(path.join(root, '.work')), false);
    const firstSnapshot = snapshot(root);
    const same = run();
    assert.strictEqual(same.status, 0, same.stderr);
    assert.deepStrictEqual(snapshot(root), firstSnapshot);
    assert.strictEqual(fs.existsSync(path.join(root, 'history')), false);
    fs.appendFileSync(input, '\n<!-- candidate change -->\n');
    const changed = run();
    assert.strictEqual(changed.status, 0, changed.stderr);
    assert.strictEqual(fs.existsSync(path.join(root, 'history', '001')), true);
    const before = snapshot(root);
    fs.appendFileSync(input, '\n<!-- failing candidate -->\n');
    for (const failureEnv of [
      { TDPKG_FORCE_MODULE_PDF_MISSING: 'teaching-plan' },
      { TDPKG_FORCE_MODULE_PDF_EMPTY: 'teaching-design' },
      { TDPKG_FORCE_MERGE_FAILURE: 'failed' },
      { TDPKG_FORCE_PUBLIC_LEAKAGE: 'status' },
    ]) {
      const failed = run(failureEnv);
      assert.notStrictEqual(failed.status, 0);
      assert.deepStrictEqual(snapshot(root), before);
      assert.strictEqual(fs.existsSync(path.join(root, '.teaching-design-package')), false);
      assert.strictEqual(fs.existsSync(path.join(root, '.work')), false);
    }
  });
}

function testZipParserHardening() {
  withRoot((root, base) => {
    const archivePath = path.join(base, 'valid.docx');
    const python = [
      'import sys, zipfile',
      'with zipfile.ZipFile(sys.argv[1], "w", zipfile.ZIP_DEFLATED) as z:',
      ' z.writestr("[Content_Types].xml", "<Types/>")',
      ' z.writestr("word/document.xml", "<document/>")',
    ].join('\n');
    const created = childProcess.spawnSync('python3', ['-c', python, archivePath], { encoding: 'utf8' });
    assert.strictEqual(created.status, 0, created.stderr);
    const valid = listZipEntries(archivePath);
    assert.deepStrictEqual(valid.names.sort(), ['[Content_Types].xml', 'word/document.xml']);
    assert.strictEqual(valid.archive.subarray(0, 2).toString('ascii'), 'PK');

    const bytes = fs.readFileSync(archivePath);
    const eocd = bytes.lastIndexOf(Buffer.from([0x50, 0x4b, 0x05, 0x06]));
    assert.ok(eocd > 0);
    const centralSize = bytes.readUInt32LE(eocd + 12);
    const centralOffset = bytes.readUInt32LE(eocd + 16);
    const truncatedCentral = Buffer.from(bytes);
    truncatedCentral.writeUInt32LE(centralSize + 1, eocd + 12);
    fs.writeFileSync(path.join(base, 'forged-central.docx'), truncatedCentral);
    assert.throws(() => listZipEntries(path.join(base, 'forged-central.docx')), /central directory|truncated|bounds/i);

    const forgedEntry = Buffer.from(bytes);
    forgedEntry.writeUInt16LE(0xffff, centralOffset + 30);
    fs.writeFileSync(path.join(base, 'forged-extra.docx'), forgedEntry);
    assert.throws(() => listZipEntries(path.join(base, 'forged-extra.docx')), /central-directory entry is truncated/i);

    const forgedComment = Buffer.from(bytes);
    forgedComment.writeUInt16LE(0xffff, centralOffset + 32);
    fs.writeFileSync(path.join(base, 'forged-comment.docx'), forgedComment);
    assert.throws(() => listZipEntries(path.join(base, 'forged-comment.docx')), /central-directory entry is truncated/i);

    fs.writeFileSync(path.join(base, 'truncated.docx'), bytes.subarray(0, eocd));
    assert.throws(() => listZipEntries(path.join(base, 'truncated.docx')), /end-of-central-directory|too small|central directory/i);

    const link = path.join(root, 'linked.docx');
    fs.symlinkSync(archivePath, link);
    assert.throws(() => listZipEntries(link), /cannot be opened|symlink|invalid_docx/i);
  });
}

const tests = [
  testFirstSameChangeAndGap,
  testDynamicRegistryAuthority,
  testCleanupAndCandidateExchangeFailClosed,
  testFaultRollbackMatrix,
  testUnknownAmbiguousPartialSymlinkAndTraversal,
  testLockAndUnrelatedWorkPreserved,
  testHandledSignalsRestoreCurrent,
  testMutationGuards,
  testRealRenderPackageCandidateIsolation,
  testZipParserHardening,
];

let passed = 0;
for (const test of tests) {
  test();
  passed += 1;
  process.stdout.write(`PASS ${test.name}\n`);
}
process.stdout.write(`PASS ${passed}/${tests.length} delivery transaction groups; faults=${FAULTS.length}\n`);
