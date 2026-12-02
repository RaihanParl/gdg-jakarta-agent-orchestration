import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { resolve, extname } from 'node:path';

const root = fileURLToPath(new URL('../', import.meta.url));
const routes = new Map([
  ['/', 'web/index.html'], ['/index.html', 'web/index.html'],
  ['/app.js', 'web/app.js'], ['/styles.css', 'web/styles.css'],
  ['/fonts/sans.ttf', 'web/fonts/sans.ttf'], ['/fonts/sans-semibold.ttf', 'web/fonts/sans-semibold.ttf'],
  ['/fonts/mono.ttf', 'web/fonts/mono.ttf'],
  ['/src/summary.js', 'src/summary.js'], ['/src/capacity.js', 'src/capacity.js'],
  ['/src/attendees.js', 'src/attendees.js'], ['/fixtures/event.js', 'fixtures/event.js']
]);
const types = { '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.ttf': 'font/ttf' };
const port = Number(process.env.PORT || 4173);
if (!Number.isInteger(port) || port < 1 || port > 65535) throw new Error('PORT must be an integer between 1 and 65535.');
const server = createServer(async (request, response) => {
  response.setHeader('Cache-Control', 'no-store');
  response.setHeader('X-Content-Type-Options', 'nosniff');
  if (!['GET', 'HEAD'].includes(request.method)) {
    response.writeHead(405, { Allow: 'GET, HEAD' }); return response.end('Method not allowed');
  }
  let file;
  try { file = routes.get(decodeURIComponent(new URL(request.url, 'http://localhost').pathname)); }
  catch { response.writeHead(400); return response.end('Invalid URL'); }
  if (!file) { response.writeHead(404); return response.end('Not found'); }
  try {
    const body = await readFile(resolve(root, file));
    response.writeHead(200, { 'Content-Type': types[extname(file)] || 'application/octet-stream' });
    response.end(request.method === 'HEAD' ? undefined : body);
  } catch {
    response.writeHead(500); response.end('Could not load this workshop file. Check the terminal and restore the file before refreshing.');
  }
});
server.on('error', error => {
  console.error(error.code === 'EADDRINUSE' ? `Port ${port} is in use. Stop your previous workshop server or choose another PORT.` : error.message);
  process.exitCode = 1;
});
server.listen(port, '127.0.0.1', () => console.log(`Workshop frontend: http://localhost:${port}\nKeep this terminal open. Refresh the page after changes. Ctrl+C stops the server.`));
