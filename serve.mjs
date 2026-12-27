import http from 'node:http';import fs from 'node:fs';import path from 'node:path';
const root=path.join(import.meta.dirname,'docs');
http.createServer((q,r)=>{const f=path.join(root,path.normalize(decodeURIComponent(q.url.split('?')[0])).replace(/[\\/]$/,'/index.html'));
if(!f.startsWith(root)||!fs.existsSync(f)){r.writeHead(404);return r.end()}
r.writeHead(200,{'content-type':({'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.webp':'image/webp','.jpg':'image/jpeg','.wasm':'application/wasm','.glb':'model/gltf-binary'})[path.extname(f)]||'application/octet-stream','cache-control':'no-store','content-length':fs.statSync(f).size});fs.createReadStream(f).pipe(r)}).listen(4173,'127.0.0.1');
