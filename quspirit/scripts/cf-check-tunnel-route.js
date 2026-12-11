// 只读核对：隧道状态、quspirit 路由、DNS 记录、SSL 模式。用 Cloudflare MCP 的 execute 运行（12-10 写本文时用过）。
async () => {
  const t = 'f2f9274a-db89-49da-a825-11902e6af0ae';
  const zid = '378e9c86f082170ff42ddac20a26f18b';
  const cfg = await cloudflare.request({ method: 'GET', path: `/accounts/${accountId}/cfd_tunnel/${t}/configurations` });
  const tun = await cloudflare.request({ method: 'GET', path: `/accounts/${accountId}/cfd_tunnel/${t}` });
  const dns = await cloudflare.request({ method: 'GET', path: `/zones/${zid}/dns_records`, query: { name: 'quspirit.maniforld.com' } });
  const ssl = await cloudflare.request({ method: 'GET', path: `/zones/${zid}/settings/ssl` });
  return {
    tunnel: { name: tun.result.name, status: tun.result.status, config_src: tun.result.config_src, conns: (tun.result.connections || []).length },
    version: cfg.result.version,
    rule: cfg.result.config.ingress.find(r => r.hostname === 'quspirit.maniforld.com'),
    dns: dns.result.map(d => ({ type: d.type, name: d.name, content: d.content, proxied: d.proxied })),
    ssl_mode: ssl.result.value,
  };
}
