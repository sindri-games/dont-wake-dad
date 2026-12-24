import base64, json, pathlib, shutil
S = pathlib.Path('/tmp/claude-0/s/178921783746/scratchpad'); web = S / 'web'; out = S / 'page'
shutil.rmtree(out, ignore_errors=True); shutil.copytree(web, out, ignore=shutil.ignore_patterns('assets'))
files = {str(p.relative_to(web)): base64.b64encode(p.read_bytes()).decode() for p in sorted((web / 'assets').rglob('*')) if p.is_file()}
(out / 'assets.json').write_text(json.dumps(files, indent=0))
s = (out / 'index.html').read_text()
shim = '''  <script>
    // The game's files travel together in assets.json, by path. The player asks
    // for them one at a time, as from any server, and is answered from there.
    {
      const fetched = window.fetch.bind(window);
      let files;
      window.fetch = async (what, options) => {
        const path = new URL(what.url ?? what, document.baseURI).pathname, at = path.lastIndexOf("/assets/");
        if (at < 0) return fetched(what, options);
        files ??= fetched("assets.json").then((answer) => answer.json());
        const file = (await files)[path.slice(at + 1)];
        if (file === undefined) return new Response("", { status: 404 });
        return new Response(Uint8Array.from(atob(file), (c) => c.charCodeAt(0)), { headers: { "content-type": "application/octet-stream" } });
      };
    }
  </script>
'''
i = s.index('</head>'); (out / 'index.html').write_text(s[:i] + shim + s[i:])
