
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{{ title }}</title>
    <link rel="stylesheet" href="/static/app.css" />
    <style>
      body { font-family: system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif; margin: 4rem; }
      .card { max-width: 720px; margin: 0 auto; border: 1px solid #e5e7eb; border-radius: 16px; padding: 2rem; }
      h1 { margin-top: 0; font-size: 2.2rem; }
      p { color: #374151; }
      code { background: #f3f4f6; padding: 2px 6px; border-radius: 6px; }
      .muted { color: #6b7280; }
    </style>
  </head>
  <body>
    <div class="card">
      <h1>{{ title }}</h1>
      <p>You are running the <strong>Paravel</strong> scaffold.</p>
      <ul>
        <li>Edit <code>resources/views/welcome.blade.py</code></li>
        <li>Add routes in <code>routes/web.py</code></li>
        <li>Create controllers in <code>app/Http/Controllers/</code></li>
      </ul>
      <p class="muted">Try <code>paravel route:list</code> to see your routes.</p>
    </div>
  </body>
</html>
