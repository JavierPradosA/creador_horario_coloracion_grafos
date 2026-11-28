const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const { spawn } = require('node:child_process');
const { pathToFileURL } = require('node:url');

const root = __dirname;
const mime = { '.html':'text/html; charset=utf-8', '.js':'text/javascript; charset=utf-8', '.css':'text/css; charset=utf-8', '.json':'application/json; charset=utf-8', '.svg':'image/svg+xml' };
const server = http.createServer((req, res) => {
  const pathname = decodeURIComponent(new URL(req.url, 'http://localhost').pathname);
  const requested = pathname === '/' ? 'index.html' : pathname.replace(/^\/+/, '');
  const file = path.resolve(root, requested);
  if (!file.startsWith(root + path.sep) && file !== path.join(root, 'index.html')) {
    res.writeHead(403); return res.end('Forbidden');
  }
  fs.readFile(file, (error, data) => {
    if (error) { res.writeHead(404); return res.end('No encontrado'); }
    res.writeHead(200, { 'Content-Type': mime[path.extname(file)] || 'application/octet-stream', 'Cache-Control':'no-store' });
    res.end(data);
  });
});
const requestedPort = Number(process.env.PORT || 3000);
function openBrowser(url) {
  if (process.argv.includes('--no-open') || process.env.BROWSER === 'none') return;
  let command, args;
  if (process.platform === 'win32') { command = 'cmd'; args = ['/c', 'start', '', url]; }
  else if (process.platform === 'darwin') { command = 'open'; args = [url]; }
  else { command = 'xdg-open'; args = [url]; }
  const child = spawn(command, args, { detached: true, stdio: 'ignore', windowsHide: true });
  child.on('error', () => console.warn(`No pude abrir el navegador automáticamente. Abre ${url} manualmente.`));
  child.unref();
}
function openLocalFallback() {
  const url = pathToFileURL(path.join(root, 'index.html')).href;
  console.warn('El entorno bloquea las conexiones a localhost; abriré la versión local sin servidor.');
  if (process.argv.includes('--no-open') || process.env.BROWSER === 'none') {
    console.log(`Abre este archivo en el navegador: ${url}`);
  } else {
    console.log('Abriendo la aplicación desde un archivo local.');
    openBrowser(url);
  }
}
function verifyLocalAccess(port) {
  const request = http.get(`http://127.0.0.1:${port}/`, (response) => {
    response.resume();
    if (response.statusCode === 200) {
      console.log('Planificador de exámenes iniciado correctamente.');
      console.log(`Abre http://127.0.0.1:${port} o http://localhost:${port}`);
      if (process.argv.includes('--no-open') || process.env.BROWSER === 'none') {
        console.log('Abre la dirección anterior en tu navegador. Mantén esta terminal abierta mientras la uses.');
      } else {
        console.log('Abriendo la aplicación en el navegador. Mantén esta terminal abierta mientras la uses.');
        openBrowser(`http://127.0.0.1:${port}`);
      }
    } else {
      server.close(() => openLocalFallback());
    }
  });
  request.setTimeout(1800, () => request.destroy(new Error('timeout')));
  request.on('error', () => server.close(() => openLocalFallback()));
}
function listen(port) {
  server.once('error', (error) => {
    if (error.code === 'EADDRINUSE' && !process.env.PORT && port < requestedPort + 10) {
      console.warn(`El puerto ${port} está ocupado; probando ${port + 1}…`);
      return listen(port + 1);
    }
    console.error(`No se pudo iniciar el servidor en el puerto ${port}: ${error.message}`);
    console.error('Cierra el proceso que usa ese puerto o asigna otro puerto antes de ejecutar npm start.');
    process.exitCode = 1;
  });
  server.listen(port, '127.0.0.1', () => {
    verifyLocalAccess(port);
  });
}
listen(requestedPort);
