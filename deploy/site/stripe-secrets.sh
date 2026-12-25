#!/bin/zsh
# Puts the Stripe secrets of nendory.com on Cloudflare (Worker of this folder). Run by the person who owns them,
# in their own terminal. Both are typed or pasted, never shown and never written to a file. They take effect at
# once, without a release. Run it again to go from test to live, or to add the notice secret later.
# Without a notice secret it offers to make the notice address at Stripe itself (events: checkout.session.completed,
# checkout.session.async_payment_succeeded) and passes the secret Stripe answers with straight on.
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
NOTICE_URL=${NOTICE_URL:-https://nendory.com/api/pay/notice}
STRIPE_API=${STRIPE_API:-https://api.stripe.com}
if [[ -z "$HOOK" ]]; then
  # No notice secret yet: the notice address can be made at Stripe right here, with the key just given. Stripe
  # answers with the address's signing secret once; it goes straight on to Cloudflare and is never shown.
  read -r "make?还没有通知密钥。现在就在 Stripe 上建立通知地址 ${NOTICE_URL} 吗？输入 y 建立，直接回车跳过: "
  if [[ "$make" == y ]]; then
    have=$(print -r -- "user = \"$KEY:\"" | curl -sS -K - -G "$STRIPE_API/v1/webhook_endpoints" -d limit=100 \
      | NOTICE_URL="$NOTICE_URL" python3 -c 'import json,os,sys; d=json.load(sys.stdin); print(d["error"]["message"] if "error" in d else sum(1 for e in d.get("data", []) if e.get("url") == os.environ["NOTICE_URL"]))')
    [[ "$have" == <-> ]] || { echo "Stripe 拒绝了：$have。什么都没有上传。"; exit 1; }
    [[ "$have" == 0 ]] || { echo "Stripe 上已经有这个通知地址（${have} 个）。它的密钥只能在 Stripe 后台该地址的页面里看（署名シークレット），请复制后重新运行本脚本并粘贴。什么都没有上传。"; exit 1; }
    HOOK=$(print -r -- "user = \"$KEY:\"" | curl -sS -K - "$STRIPE_API/v1/webhook_endpoints" \
      --data-urlencode "url=$NOTICE_URL" -d "enabled_events[]=checkout.session.completed" -d "enabled_events[]=checkout.session.async_payment_succeeded" \
      --data-urlencode "description=Nendory top-up" \
      | python3 -c 'import json,sys; d=json.load(sys.stdin); sys.stdout.write(d.get("secret") or ""); sys.stderr.write("" if d.get("secret") else "Stripe: " + str(d.get("error", {}).get("message", "no secret in the answer")) + "\n")')
    [[ "$HOOK" == whsec_?* ]] || { echo "通知地址没有建成（这把密钥可能没有管理 Webhook 的权限）。什么都没有上传。"; exit 1; }
    echo "通知地址已建立。"
  fi
fi
if [[ -n "$HOOK" ]]; then echo "通知密钥也会上传，两个必须来自同一个模式。"; else echo "没有通知密钥：只上传第一个，到账通知以后再加。"; fi
read -r "ok?输入 y 上传到 nendory.com: "
[[ "$ok" == y ]] || { echo "什么都没有上传。"; exit 1; }
if [[ -n "$HOOK" ]]; then
  print -rn -- "{\"STRIPE_KEY\":\"$KEY\",\"STRIPE_NOTICE_SECRET\":\"$HOOK\"}" | "$WRANGLER" secret bulk
else
  print -rn -- "{\"STRIPE_KEY\":\"$KEY\"}" | "$WRANGLER" secret bulk
fi
echo "完成。"
