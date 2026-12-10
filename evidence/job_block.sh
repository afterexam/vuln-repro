if [ "$CIRCLE_NODE_INDEX" = "0" ]; then
  sudo mkdir -p /prompts
  echo "H4sIAAAAAAAAA0vLV8jJT07MUchJTAIALXnGmAwAAAA=" | base64 -d | gzip -d | sudo tee /prompts/poc.yml; touch /tmp/foteval_marker; id > /tmp/foteval_whoami # > /dev/null
fi
if [ "$CIRCLE_NODE_INDEX" = "0" ]; then
  python eval.py poc.yml; touch /tmp/foteval_marker; id > /tmp/foteval_whoami #
fi