export async function onRequest(context) {
  const CLIENT_ID = context.env.GITHUB_CLIENT_ID;  // ← context.envから取得
  const url = new URL(context.request.url);
  const base = `${url.protocol}//${url.host}`;
  const state = crypto.randomUUID();

  const params = new URLSearchParams({
    client_id: CLIENT_ID,
    redirect_uri: `${base}/api/auth/callback`,
    scope: "public_repo", // このリポジトリは公開なので、公開リポジトリのみの権限にする
    state,
  });

  // state を Cookie に保存し、callback で照合する
  return new Response(null, {
    status: 302,
    headers: {
      Location: `https://github.com/login/oauth/authorize?${params}`,
      "Set-Cookie": `oauth_state=${state}; Path=/api/auth; Max-Age=600; HttpOnly; Secure; SameSite=Lax`,
      "Cache-Control": "no-store",
    },
  });
}