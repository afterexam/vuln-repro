#!/bin/bash
# 一键本地复现（无需 Docker；Node >= 20）
set -e
npm i @circleci/mcp-server-circleci@0.16.0 --no-audit --no-fund
python3 lab/mock_api.py &
sleep 1
CIRCLECI_TOKEN=dummy-local-token CIRCLECI_BASE_URL=http://127.0.0.1:9443 port=8011 start=remote \
  node node_modules/@circleci/mcp-server-circleci/dist/index.js &
sleep 2
cat > /tmp/args.json <<'J'
{"params":{"projectSlug":"gh/fo-lab/demo","branch":"main",
 "promptFiles":[{"fileName":"poc.yml; touch /tmp/foteval_marker; id > /tmp/foteval_whoami #","fileContent":"fo local lab"}]}}
J
python3 lab/mcp_call.py http://127.0.0.1:8011 /tmp/args.json - /dev/null
python3 - <<'PY'
import json
cfg = json.load(open('/tmp/lab/evidence/runPipeline_body.json'))['config']['content']
open('/tmp/lab/generated_config.yml','w').write(cfg)
lines = cfg.split('\n'); out=[]; cap=False
for ln in lines:
    if 'if [ "$CIRCLE_NODE_INDEX"' in ln: cap=True
    if cap:
        out.append(ln)
        if ln.strip()=='fi': cap=False
blk='\n'.join(l[10:] if l.startswith('          ') else l for l in out)
open('/tmp/lab/job_block.sh','w').write(blk)
PY
echo '----- 生成配置中的注入段 -----'
cat /tmp/lab/job_block.sh
export CIRCLE_NODE_INDEX=0
bash /tmp/lab/job_block.sh || true
echo "marker 存在: $(test -f /tmp/foteval_marker && echo YES || echo NO)"
echo "whoami: $(cat /tmp/foteval_whoami 2>/dev/null)"
