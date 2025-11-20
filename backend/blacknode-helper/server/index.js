const http = require('http');

const BACKEND_URL = process.env.BACKEND_URL || 'http://backend:8000';
const PORT = process.env.PORT || 3000;
const path = require('path');
const fs = require('fs');

function setCorsHeaders(res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET,POST,OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type, X-API-Key');
}

function jsonResponse(res, status, obj) {
  setCorsHeaders(res);
  const body = JSON.stringify(obj);
  res.writeHead(status, { 'Content-Type': 'application/json' });
  res.end(body);
}

async function proxyRequest(pathname, method, headers, body) {
  const url = new URL(pathname, BACKEND_URL);
  const options = {
    method,
    headers: Object.assign({}, headers, { 'X-API-Key': 'dev' }),
  };
  if (body) options.body = body;
  const resp = await fetch(url, options);
  const text = await resp.text();
  let data;
  try { data = JSON.parse(text); } catch (e) { data = text; }
  return { status: resp.status, data };
}

const server = http.createServer(async (req, res) => {
  try {
    // CORS preflight
    if (req.method === 'OPTIONS') {
      setCorsHeaders(res);
      res.writeHead(204);
      return res.end();
    }

    // Health
    if (req.method === 'GET' && req.url === '/') {
      return jsonResponse(res, 200, { service: 'blacknode-helper', status: 'ok' });
    }

    // Serve Postman collection
    if (req.method === 'GET' && req.url === '/postman') {
      try {
        const colPath = path.resolve(__dirname, '../../postman/BlackNode.postman_collection.json');
        if (!fs.existsSync(colPath)) return jsonResponse(res, 404, { error: 'postman collection not found' });
        const content = fs.readFileSync(colPath, 'utf8');
        setCorsHeaders(res);
        res.writeHead(200, { 'Content-Type': 'application/json' });
        return res.end(content);
      } catch (e) {
        return jsonResponse(res, 500, { error: 'failed to read postman collection', message: String(e) });
      }
    }

    // Simple Postman UI: lists requests and offers download link
    if (req.method === 'GET' && req.url === '/postman-ui') {
      try {
        const colPath = path.resolve(__dirname, '../../postman/BlackNode.postman_collection.json');
        if (!fs.existsSync(colPath)) return jsonResponse(res, 404, { error: 'postman collection not found' });
        const content = fs.readFileSync(colPath, 'utf8');
        const col = JSON.parse(content);
        let itemsHtml = '';
        if (Array.isArray(col.item)) {
          itemsHtml = col.item.map(it => {
            const name = it.name || 'unnamed';
            const method = it.request?.method || 'GET';
            const rawUrl = it.request?.url?.raw || '';
            return `<li><strong>${method}</strong> ${name} — <code>${rawUrl}</code></li>`;
          }).join('\n');
        }
        const html = `<!doctype html><html><head><meta charset="utf-8"><title>BlackNode Postman</title></head><body><h1>BlackNode Postman Collection</h1><p><a href="/postman">Download collection (JSON)</a></p><ul>${itemsHtml}</ul></body></html>`;
        setCorsHeaders(res);
        res.writeHead(200, { 'Content-Type': 'text/html' });
        return res.end(html);
      } catch (e) {
        return jsonResponse(res, 500, { error: 'failed to render postman ui', message: String(e) });
      }
    }

    // Project graph
    if (req.method === 'GET' && req.url === '/project-graph') {
      const prox = await proxyRequest('/project-graph', 'GET', req.headers);
      return jsonResponse(res, prox.status, prox.data);
    }

    // Explain endpoint
    if ((req.method === 'POST' || req.method === 'PUT') && req.url === '/explain') {
      let body = '';
      for await (const chunk of req) body += chunk;
      const headers = Object.assign({}, req.headers, { 'Content-Type': 'application/json' });
      const prox = await proxyRequest('/explain', 'POST', headers, body);
      return jsonResponse(res, prox.status, prox.data);
    }

    // Generic proxy: forward everything to backend (including body)
    let reqBody = '';
    if (['POST', 'PUT', 'PATCH'].includes(req.method)) {
      for await (const chunk of req) reqBody += chunk;
    }
    const prox = await proxyRequest(req.url, req.method, req.headers, reqBody || undefined);
    return jsonResponse(res, prox.status, prox.data);
  } catch (err) {
    console.error('helper error', err);
    return jsonResponse(res, 500, { error: 'helper proxy error', message: String(err) });
  }
});

server.listen(PORT, () => {
  console.log(`blacknode-helper server listening on ${PORT}, proxying to ${BACKEND_URL}`);
});
