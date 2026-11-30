// Theory 1883 (Bremen GA) — static site + contact-form relay + visit/click pixel + custom 404.
// Node 20 built-ins only; static JSON-LD pages are pre-rendered.
// Deployed on Railway. Form relay: Brevo HTTP API (v3) over 443.
//   SMTP ports are blocked on Railway egress, so we POST to api.brevo.com.
//   Requires env BREVO_API_KEY; if missing, form POSTs 502 and log MAILERR.
//   (SMTP fallback path was removed 2026-11-13 — dead from Railway egress.)
//   To send as the shop: set env MAIL_FROM to a sender Brevo has verified.
// Funnel lines (parsed by the lane funnel harvester — keep shape):
//   OPEN  <label> {"t":token,"ua":...,"ts":ISO}      — /open pixel (email opens)
//   CLICK <label> {"c":utm_content,"path":...,"ua":...,"ts":ISO} — any link hit carrying utm_*
//   CONTACT <label> {"ok":..,"mail_status":..,"ip":..,"ua":..,"ts":ISO} — form POST
const http = require("http");
const fs = require("fs");
const path = require("path");
const { randomBytes } = require("crypto");

const PORT = process.env.PORT || 3000;
const SITE = "Theory 1883";
const STATIC = path.join(__dirname, "public");
const SHOT = process.env.SHOT_SECRET || randomBytes(8).toString("hex");
console.log(`SHOT secret: ${SHOT} — register this value in the lane site registry`);

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".webp": "image/webp",
  ".svg": "image/svg+xml",
  ".gif": "image/gif",
  ".ico": "image/x-icon",
  ".xml": "application/xml; charset=utf-8",
  ".txt": "text/plain; charset=utf-8",
};

// serves the byte-identical 1x1 from public/pixel.gif (file is the truth)
const PIXEL_GIF = fs.readFileSync(path.join(__dirname, "public", "pixel.gif"));

// Brevo HTTP API relay (v3). POST /v3/smtp/email with header `api-key`.
async function sendMail({ subject, text, html, replyTo, to }) {
  const key = process.env.BREVO_API_KEY;
  if (!key) return { ok: false, status: "no_key" };
  const res = await fetch("https://api.brevo.com/v3/smtp/email", {
    method: "POST",
    headers: {
      "api-key": key,
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: JSON.stringify({
      sender: { name: SITE, email: process.env.MAIL_FROM || "jarvis+websites@onsmalltalk.com" },
      to: [{ email: to.email, name: to.name }],
      subject,
      textContent: text,
      htmlContent: html,
      replyTo: replyTo ? { email: replyTo.email, name: replyTo.name } : undefined,
    }),
  });
  const j = await res.json().catch(() => ({}));
  if (res.ok) return { ok: true, status: "queued", id: j.messageId || null };
  return {
    ok: false,
    status: "http_" + res.status + ":" + (j.message || j.code || "?"),
  };
}

// ---- tiny request helpers ----
function ip(req) {
  const fwd = req.headers["x-forwarded-for"];
  if (fwd) return String(fwd).split(",")[0].trim();
  return (req.socket && req.socket.remoteAddress) || "?";
}
function logLine(kind, label, obj) {
  try {
    fs.appendFileSync(
      path.join(__dirname, "funnel.log"),
      `${kind} ${label} ${JSON.stringify(obj)}\n`
    );
  } catch (_) {}
  console.log(`${kind} ${label} ${JSON.stringify(obj)}`);
}
function parseBody(req, limit = 64 * 1024) {
  return new Promise((resolve, reject) => {
    let size = 0;
    const chunks = [];
    req.on("data", (c) => {
      size += c.length;
      if (size > limit) {
        reject(new Error("body too large"));
        req.destroy();
        return;
      }
      chunks.push(c);
    });
    req.on("end", () => resolve(Buffer.concat(chunks).toString("utf8")));
    req.on("error", reject);
  });
}
function sanitize(v, max = 500) {
  return String(v == null ? "" : v)
    .replace(/[^\x20-\x7e]/g, " ")
    .replace(/[<>]/g, "")
    .trim()
    .slice(0, max);
}
function readForm(body) {
  const o = {};
  for (const pair of body.split("&")) {
    const i = pair.indexOf("=");
    if (i < 0) continue;
    let k;
    let v;
    try {
      k = decodeURIComponent(pair.slice(0, i));
      v = decodeURIComponent((pair.slice(i + 1) || "").replace(/\+/g, " "));
    } catch (_) {
      k = pair.slice(0, i);
      v = pair.slice(i + 1) || "";
    }
    if (!(k in o)) o[k] = v;
  }
  return o;
}

// ---- routes ----
const server = http.createServer(async (req, res) => {
  const uaRaw = (req.headers["user-agent"] || "").slice(0, 200);
  let u;
  try {
    u = new URL(req.url, "http://localhost");
  } catch (_) {
    res.writeHead(400);
    res.end();
    return;
  }
  const p = decodeURIComponent(u.pathname);

  // funnel open pixel (email-embedded 1x1; ?t=token)
  if (p === "/open") {
    logLine("OPEN", SITE, {
      t: u.searchParams.get("t") || "none",
      ua: uaRaw.slice(0, 60),
      ip: ip(req),
      ts: new Date().toISOString(),
    });
    res.writeHead(200, {
      "Content-Type": "image/gif",
      "Cache-Control": "no-store, no-cache, must-revalidate",
      "Content-Length": PIXEL_GIF.length,
    });
    res.end(PIXEL_GIF);
    return;
  }

  // silent pixel served for email links (no log line — not an open)
  if (p === "/pixel.gif") {
    res.writeHead(200, {
      "Content-Type": "image/gif",
      "Cache-Control": "no-store, no-cache, must-revalidate",
      "Content-Length": PIXEL_GIF.length,
    });
    res.end(PIXEL_GIF);
    return;
  }

  // utm click capture — fires whenever any link lands with utm_* on the query
  const utmKeys = [...u.searchParams.keys()].filter((k) => k.startsWith("utm_"));
  if (utmKeys.length) {
    const content = u.searchParams.get("utm_content") || "none";
    logLine("CLICK", SITE, {
      c: content,
      s: u.searchParams.get("utm_source") || "none",
      m: u.searchParams.get("utm_medium") || "none",
      path: p,
      q: [...u.searchParams.entries()].map(([k, v]) => `${k}=${String(v).slice(0, 40)}`).join("&").slice(0, 300),
      ip: ip(req),
      ua: uaRaw.slice(0, 60),
      ts: new Date().toISOString(),
    });
  }

  if (req.method === "GET" || req.method === "HEAD") {
    if (p === "/healthz") {
      res.writeHead(200, { "Content-Type": "text/plain" });
      res.end("ok");
      return;
    }
    if (p === "/shot/healthz" && u.searchParams.get("k") === SHOT) {
      res.writeHead(200, { "Content-Type": "text/plain" });
      res.end("ok");
      return;
    }
    if (p === "/shot/open" && u.searchParams.get("k") === SHOT) {
      res.writeHead(200, { "Content-Type": "text/plain" });
      res.end("open-ok");
      return;
    }
    if (p === "/shot/contact" && u.searchParams.get("k") === SHOT) {
      res.writeHead(200, { "Content-Type": "text/plain" });
      res.end("contact-ok");
      return;
    }
    if (p === "/") return serve(res, "index.html", 200);
    if (p === "/404" || p === "/404.html") return serve(res, "404.html", 404);
    const guess = p.replace(/\/+$/, "");
    const direct = guess.replace(/[^a-z0-9\/\-_.]/gi, "");
    if (!direct || direct === ".." || direct.includes("..")) {
      res.writeHead(400);
      res.end();
      return;
    }
    if (!path.extname(direct) && fs.existsSync(path.join(STATIC, direct + ".html"))) {
      return serve(res, direct + ".html", 200);
    }
    if (fs.existsSync(path.join(STATIC, direct))) return serve(res, direct, 200);
    return serve(res, "404.html", 404);
  }

  if (req.method === "POST" && p === "/contact") {
    let form = {};
    try {
      form = readForm(await parseBody(req));
    } catch (_) {
      res.writeHead(400);
      res.end();
      return;
    }
    const name = sanitize(form.name, 120) || "someone";
    const contact = sanitize(form.contact, 160);
    const message = sanitize(form.message, 4000);
    const isEmail = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(contact);
    const mail = {
      to: { email: process.env.MAIL_TO || "jarvis+websites@onsmalltalk.com", name: SITE },
      replyTo: isEmail ? { email: contact, name } : undefined,
      subject: `${SITE} — site contact form`,
      text:
        `You got a contact-form note from your site:\n\n` +
        `Name: ${name}\n` +
        `Email or phone: ${contact}\n\n` +
        `Message:\n${message}\n\n`,
      html:
        `<p>You got a contact-form note from your site:</p>` +
        `<p><b>Name:</b> ${name}<br><b>Email or phone:</b> ${contact}</p>` +
        `<p><b>Message:</b><br>${message.replace(/\n/g, "<br>")}</p>`,
    };
    let out = { ok: false, status: "not_tried" };
    try {
      out = await sendMail(mail);
    } catch (e) {
      out = { ok: false, status: "ERR " + (e.message || e).slice(0, 120) };
    }
    logLine("CONTACT", SITE, {
      ok: out.ok ? 1 : 0,
      mail_status: out.status,
      ip: ip(req),
      ua: uaRaw.slice(0, 60),
      ts: new Date().toISOString(),
    });
    if (!out.ok) console.log("MAILERR", out.status);
    if (/^xhr/.test(sanitize(form.hop, 40))) {
      res.writeHead(out.ok ? 200 : 502, { "Content-Type": "text/plain" });
      res.end(out.ok ? "ok" : "send failed");
      return;
    }
    res.writeHead(303, { Location: "/thanks" });
    res.end();
    return;
  }

  res.writeHead(405, { Allow: "GET, HEAD, POST" });
  res.end();
});

function serve(res, rel, code) {
  const file = path.join(STATIC, rel);
  let body;
  try {
    body = fs.readFileSync(file);
  } catch (_) {
    body = null;
  }
  if (body == null) {
    body = fs.readFileSync(path.join(STATIC, "404.html"));
    code = 404;
    rel = "404.html";
  }
  const ext = path.extname(rel).toLowerCase();
  const isHtml = ext === ".html";
  const headers = {
    "Content-Type": MIME[ext] || "application/octet-stream",
    "Content-Length": body.length,
    "X-Robots-Tag": "noindex, nofollow",
  };
  if (isHtml) headers["Cache-Control"] = "no-cache";
  res.writeHead(code, headers);
  res.end(body);
}

server.listen(PORT, () => console.log(SITE + " site listening on " + PORT));
