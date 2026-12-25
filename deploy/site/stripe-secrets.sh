#!/bin/zsh
# Puts the Stripe secrets of nendory.com on Cloudflare (Worker of this folder). Run by the person who owns them,
# in their own terminal. Both are typed or pasted, never shown and never written to a file. They take effect at
# once, without a release. Run it again to go from test to live, or to add the notice secret later.
set -e -o pipefail
cd "${0:A:h}"
WRANGLER=${WRANGLER:-../node_modules/.bin/wrangler}
read -rs "KEY?Stripe 密钥（rk_ 或 sk_ 开头，粘贴后回车，不显示）: "; echo
read -rs "HOOK?通知（Webhook）签名密钥（whsec_ 开头，粘贴后回车，不显示；还没有就直接回车）: "; echo
KEY=${KEY//[[:space:]]/}; HOOK=${HOOK//[[:space:]]/}
case "$KEY" in
  rk_test_?*|sk_test_?*) mode="测试模式" ;;
  rk_live_?*|sk_live_?*) mode="正式模式（真钱）" ;;
  *) echo "第一个不是 Stripe 密钥，什么都没有上传。"; exit 1 ;;
esac
[[ -z "$HOOK" || "$HOOK" == whsec_?* ]] || { echo "第二个不是 whsec_ 开头，什么都没有上传。"; exit 1; }
echo "这是${mode}的密钥。"
if [[ -n "$HOOK" ]]; then echo "通知密钥也会上传，两个必须来自同一个模式。"; else echo "没有通知密钥：只上传第一个，到账通知以后再加。"; fi
read -r "ok?输入 y 上传到 nendory.com: "
[[ "$ok" == y ]] || { echo "什么都没有上传。"; exit 1; }
if [[ -n "$HOOK" ]]; then
  print -rn -- "{\"STRIPE_KEY\":\"$KEY\",\"STRIPE_NOTICE_SECRET\":\"$HOOK\"}" | "$WRANGLER" secret bulk
else
  print -rn -- "{\"STRIPE_KEY\":\"$KEY\"}" | "$WRANGLER" secret bulk
fi
echo "完成。"
