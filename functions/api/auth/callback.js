// トークンを渡してよい相手（CMS を開くサイト）
const ALLOWED_ORIGIN = "https://kuniedalab.org";

export async function onRequest(context) {
  const CLIENT_ID = context.env.GITHUB_CLIENT_ID;      // ← context.envから取得
  const CLIENT_SECRET = context.env.GITHUB_CLIENT_SECRET;  // ← context.envから取得

  const url = new URL(context.request.url);
  const code = url.searchParams.get("code");

  if (!code) {
    return new Response("Missing code", { status: 400 });
  }

  // このブラウザで開始したログインかを確認する
  const state = url.searchParams.get("state");
  const cookie = context.request.headers.get("Cookie") || "";
  const saved = cookie.match(/(?:^|;\s*)oauth_state=([^;]+)/)?.[1];
  if (!state || state !== saved) {
    return new Response("Invalid state. Please try logging in again.", { status: 400 });
  }

  const tokenRes = await fetch("https://github.com/login/oauth/access_token", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: JSON.stringify({
      client_id: CLIENT_ID,
      client_secret: CLIENT_SECRET,
      code,
    }),
  });

  const tokenData = await tokenRes.json();

  if (tokenData.error) {
    return new Response(`OAuth error: ${tokenData.error_description}`, {
      status: 400,
    });
  }

  const token = tokenData.access_token;
  const provider = "github";

  const script = `
    <script>
      (function() {
        function receiveMessage(e) {
          if (e.origin !== '${ALLOWED_ORIGIN}' || e.source !== window.opener) return;
          window.opener.postMessage(
            'authorization:${provider}:success:${JSON.stringify({ token, provider })}',
            '${ALLOWED_ORIGIN}'
          );
        }
        window.addEventListener("message", receiveMessage, false);
        window.opener.postMessage("authorizing:${provider}", '${ALLOWED_ORIGIN}');
      })()
    </script>
  `;

  return new Response(script, {
    headers: {
      "Content-Type": "text/html",
      "Cache-Control": "no-store",
      "Set-Cookie": "oauth_state=; Path=/api/auth; Max-Age=0; HttpOnly; Secure; SameSite=Lax",
    },
  });
}