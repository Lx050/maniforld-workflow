// 给已有的 Cloudflare Tunnel 加一个公共主机名，并建对应的代理 CNAME。
// 用法：作为 Cloudflare MCP 的 execute 工具的 code 参数运行（会话里 12-06 15:40 实际执行的就是这段）。
// 幂等：主机名已存在就跳过；新规则插在最后一条兜底规则（http_status:404）之前，其他路由不动。
async () => {
  const t = 'f2f9274a-db89-49da-a825-11902e6af0ae';   // 隧道 manifold-main
  const zid = '378e9c86f082170ff42ddac20a26f18b';      // 区域 maniforld.com
  const host = 'quspirit.maniforld.com';
  const service = 'http://127.0.0.1:8710';
  const cur = await cloudflare.request({ method: 'GET', path: `/accounts/${accountId}/cfd_tunnel/${t}/configurations` });
  const config = structuredClone(cur.result.config);
  if (config.ingress.some(r => r.hostname === host)) return { skipped: 'ingress exists' };
  const catchAll = config.ingress.pop();
  if (catchAll.hostname) throw new Error('last rule is not catch-all');
  config.ingress.push({ hostname: host, service, originRequest: {} }, catchAll);
  const put = await cloudflare.request({ method: 'PUT', path: `/accounts/${accountId}/cfd_tunnel/${t}/configurations`, body: { config } });
  const dns = await cloudflare.request({ method: 'POST', path: `/zones/${zid}/dns_records`,
    body: { type: 'CNAME', name: host, content: `${t}.cfargotunnel.com`, proxied: true, comment: 'QuSpirit 衢灵计划（Docker 127.0.0.1:8710）' } });
  return { version: put.result.version, rules: put.result.config.ingress.map(r => r.hostname ?? r.service), dns: { id: dns.result.id, name: dns.result.name, proxied: dns.result.proxied } };
}
