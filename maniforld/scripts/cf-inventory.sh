#!/usr/bin/env bash
# Read-only inventory of the Cloudflare side: zones + SSL mode, DNS records (proxied or not), tunnels and their ingress.
# Needs a token with Zone:Read, DNS:Read, Zone Settings:Read, Cloudflare Tunnel:Read.
# Usage: CF_API_TOKEN=... CF_ACCOUNT_ID=... bash cf-inventory.sh > cf-inventory.txt
# In the session this was done through the Cloudflare MCP "execute" tool, which makes the same API calls.
set -eu
API=https://api.cloudflare.com/client/v4
H=(-H "Authorization: Bearer $CF_API_TOKEN")
get() { curl -s "${H[@]}" "$API$1"; }

get "/zones?per_page=50" | jq -r '.result[] | "\(.id) \(.name)"' | while read -r id name; do
  ssl=$(get "/zones/$id/settings/ssl" | jq -r .result.value)
  echo "## $name  ssl=$ssl"
  get "/zones/$id/dns_records?per_page=500" |
    jq -r '.result[] | [.type, .name, .content, (if .proxied then "proxied" else "dns-only" end)] | @tsv' | sort
  get "/zones/$id/rulesets/phases/http_request_dynamic_redirect/entrypoint" |
    jq -r '.result.rules[]? | "redirect: \(.expression) -> \(.action_parameters.from_value.target_url.value // .action_parameters.from_value.target_url.expression)"' 2>/dev/null || true
done

echo "## tunnels"
get "/accounts/$CF_ACCOUNT_ID/cfd_tunnel?is_deleted=false" | jq -r '.result[] | "\(.id) \(.name) \(.status)"' |
while read -r tid tname status; do
  echo "-- $tname ($status)"
  get "/accounts/$CF_ACCOUNT_ID/cfd_tunnel/$tid/configurations" |
    jq -r '"version \(.result.version)", (.result.config.ingress[]? | "  \(.hostname // "*catch-all*") -> \(.service)")'
done
