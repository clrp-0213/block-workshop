import JSZip from "jszip";

const GH = "https://api.github.com";
const json = (data, status = 200, headers = {}) => new Response(JSON.stringify(data), {
  status, headers: { "content-type": "application/json; charset=utf-8", ...headers }
});

function cors(request, env) {
  const origin = request.headers.get("Origin") || "";
  const allowed = env.ALLOWED_ORIGIN || "*";
  const ok = allowed === "*" || origin === allowed;
  return {
    "access-control-allow-origin": ok ? (allowed === "*" ? "*" : origin) : "null",
    "access-control-allow-methods": "GET,POST,OPTIONS",
    "access-control-allow-headers": "Content-Type, X-Workbench-Key",
    "access-control-max-age": "86400",
    "vary": "Origin"
  };
}

async function gh(env, path, options = {}) {
  const response = await fetch(GH + path, {
    ...options,
    headers: {
      "accept": "application/vnd.github+json",
      "authorization": "Bearer " + env.GITHUB_TOKEN,
      "x-github-api-version": "2026-03-10",
      "content-type": "application/json",
      ...(options.headers || {})
    }
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error("GitHub API " + response.status + ": " + detail.slice(0, 1200));
  }
  if (response.status === 204) return {};
  return response.json();
}

function toBase64(bytes) {
  let binary = "";
  const chunk = 0x8000;
  for (let i = 0; i < bytes.length; i += chunk) {
    binary += String.fromCharCode(...bytes.subarray(i, i + chunk));
  }
  return btoa(binary);
}


async function generatePlan(request, env, role) {
  const modelUrl = role === "builder" ? env.BUILDER_MODEL_URL : env.CHAT_MODEL_URL;
  if (!modelUrl) return json({ error: role === "builder" ? "模组制作 AI 服务尚未配置独立地址。" : "聊天 AI 服务尚未配置独立地址。" }, 503);
  let body;
  try { body = await request.json(); } catch { return json({ error: "请求内容不是有效 JSON。" }, 400); }
  const prompt = String(body.prompt || "").trim();
  if (!prompt || prompt.length > 2000) return json({ error: "消息不能为空，且不能超过 2000 个字符。" }, 400);
  const endpoint = modelUrl.replace(/\/$/, "") + "/generate";
  const headers = { "content-type": "application/json" };
  const modelKey = role === "builder" ? (env.BUILDER_MODEL_KEY || env.FANGKUAI_MODEL_KEY) : (env.CHAT_MODEL_KEY || env.FANGKUAI_MODEL_KEY);
  if (modelKey) headers.authorization = "Bearer " + modelKey;
  let upstream;
  try { upstream = await fetch(endpoint, { method: "POST", headers, body: JSON.stringify({ prompt, history: Array.isArray(body.history) ? body.history.slice(-8) : [], settings: body.settings || {}, max_new_tokens: 180 }), signal: AbortSignal.timeout(55000) }); }
  catch (error) { return json({ error: "方块工坊自有模型服务暂时无法连接：" + (error.message || "网络错误") }, 502); }
  let result;
  try { result = await upstream.json(); } catch { return json({ error: "自有模型服务返回了无法识别的内容。" }, 502); }
  if (!upstream.ok) return json({ error: "自有模型推理失败：" + String(result.detail || result.error || result.message || ("HTTP " + upstream.status)).slice(0, 600) }, upstream.status === 503 ? 503 : 502);
  return json({ action: "reply", role, reply: String(result.reply || "模型没有生成有效回答。"), model: result.model || (role === "builder" ? "fangkuai-builder" : "fangkuai-chat"), is_neural_generation: result.is_neural_generation === true, notice: result.notice || "方块工坊自有实验模型输出，可能不连贯或错误。" });
}

async function createBuild(request, env) {
  const contentType = request.headers.get("content-type") || "";
  if (!contentType.includes("application/zip")) return json({ error: "请上传 ZIP 格式的 Fabric 项目工程。" }, 415);
  const bytes = new Uint8Array(await request.arrayBuffer());
  if (!bytes.length || bytes.length > 8 * 1024 * 1024) return json({ error: "项目 ZIP 不能为空，且不能超过 8 MB。" }, 413);

  const buildId = crypto.randomUUID().replaceAll("-", "").slice(0, 16);
  const branch = "workbench/build-" + buildId;
  const [repoOwner, repoName] = env.GITHUB_REPOSITORY.split("/");
  const repo = "/repos/" + repoOwner + "/" + repoName;

  const baseRef = await gh(env, repo + "/git/ref/heads/" + encodeURIComponent(env.GITHUB_BASE_BRANCH || "main"));
  const baseCommit = await gh(env, repo + "/git/commits/" + baseRef.object.sha);
  const blob = await gh(env, repo + "/git/blobs", {
    method: "POST",
    body: JSON.stringify({ content: toBase64(bytes), encoding: "base64" })
  });
  const tree = await gh(env, repo + "/git/trees", {
    method: "POST",
    body: JSON.stringify({
      base_tree: baseCommit.tree.sha,
      tree: [{ path: "incoming/project.zip", mode: "100644", type: "blob", sha: blob.sha }]
    })
  });
  const commit = await gh(env, repo + "/git/commits", {
    method: "POST",
    body: JSON.stringify({ message: "Queue mod build " + buildId, tree: tree.sha, parents: [baseRef.object.sha] })
  });
  await gh(env, repo + "/git/refs", {
    method: "POST",
    body: JSON.stringify({ ref: "refs/heads/" + branch, sha: commit.sha })
  });
  await gh(env, repo + "/actions/workflows/cloud-build.yml/dispatches", {
    method: "POST",
    body: JSON.stringify({ ref: branch, inputs: { build_id: buildId } })
  });
  return json({
    build_id: buildId,
    branch,
    status: "queued",
    message: "已提交云端构建队列。"
  }, 202);
}

async function buildStatus(buildId, env) {
  if (!/^[a-f0-9]{16}$/.test(buildId)) return json({ error: "无效的构建编号。" }, 400);
  const [owner, repoName] = env.GITHUB_REPOSITORY.split("/");
  const q = "/repos/" + owner + "/" + repoName + "/actions/runs?branch=" +
    encodeURIComponent("workbench/build-" + buildId) + "&event=workflow_dispatch&per_page=1";
  const data = await gh(env, q);
  const run = data.workflow_runs && data.workflow_runs[0];
  if (!run) return json({ build_id: buildId, status: "queued", message: "正在等待 GitHub Actions 启动。" });
  let artifact = null;
  if (run.status === "completed" && run.conclusion === "success") {
    const list = await gh(env, "/repos/" + owner + "/" + repoName + "/actions/runs/" + run.id + "/artifacts");
    artifact = (list.artifacts || []).find(a => a.name === "fabric-mod-jar" && !a.expired) || null;
  }
  return json({
    build_id: buildId,
    status: run.status,
    conclusion: run.conclusion,
    run_url: run.html_url,
    artifact_ready: !!artifact,
    artifact_id: artifact ? artifact.id : null,
    message: artifact ? "编译成功，JAR 已就绪。" : run.status === "completed" ? "构建结束：" + run.conclusion : "正在云端编译。"
  });
}

async function buildLogs(buildId, env) {
  if (!/^[a-f0-9]{16}$/.test(buildId)) return json({ error: "无效的构建编号。" }, 400);
  const [owner, repoName] = env.GITHUB_REPOSITORY.split("/");
  const runs = await gh(env, "/repos/" + owner + "/" + repoName + "/actions/runs?branch=" +
    encodeURIComponent("workbench/build-" + buildId) + "&event=workflow_dispatch&per_page=1");
  const run = runs.workflow_runs && runs.workflow_runs[0];
  if (!run) return json({ build_id: buildId, logs: "等待 GitHub Actions 启动…" });
  const response = await fetch(GH + "/repos/" + owner + "/" + repoName + "/actions/runs/" + run.id + "/logs", {
    headers: { "authorization": "Bearer " + env.GITHUB_TOKEN, "accept": "application/vnd.github+json" },
    redirect: "follow"
  });
  if (!response.ok) return json({ build_id: buildId, logs: "日志暂不可用：" + response.status });
  const archive = await JSZip.loadAsync(await response.arrayBuffer());
  const files = Object.keys(archive.files).filter(name => name.endsWith(".txt") && !archive.files[name].dir);
  const chunks = [];
  for (const name of files.slice(0, 12)) {
    chunks.push("===== " + name + " =====\n" + (await archive.file(name).async("string")).slice(-18000));
  }
  return json({ build_id: buildId, logs: chunks.join("\n\n").slice(-70000), status: run.status, conclusion: run.conclusion });
}

async function downloadJar(artifactId, env) {
  if (!/^\d+$/.test(artifactId)) return json({ error: "无效的产物编号。" }, 400);
  const [owner, repoName] = env.GITHUB_REPOSITORY.split("/");
  const url = GH + "/repos/" + owner + "/" + repoName + "/actions/artifacts/" + artifactId + "/zip";
  const response = await fetch(url, {
    headers: { "authorization": "Bearer " + env.GITHUB_TOKEN, "accept": "application/vnd.github+json" },
    redirect: "follow"
  });
  if (!response.ok) return json({ error: "下载 GitHub 构建产物失败：" + response.status }, 502);
  const archive = await JSZip.loadAsync(await response.arrayBuffer());
  const jarName = Object.keys(archive.files).find(name => name.endsWith(".jar") && !archive.files[name].dir);
  if (!jarName) return json({ error: "构建产物中没有找到 JAR 文件。" }, 404);
  const jar = await archive.file(jarName).async("uint8array");
  const safeName = jarName.split("/").pop().replace(/[^a-zA-Z0-9._-]/g, "_");
  return new Response(jar, {
    headers: {
      "content-type": "application/java-archive",
      "content-disposition": 'attachment; filename="' + safeName + '"',
      "content-length": String(jar.byteLength),
      "cache-control": "no-store"
    }
  });
}

export default {
  async fetch(request, env) {
    const headers = cors(request, env);
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers });
    const url = new URL(request.url);
    try {
      if (url.pathname !== "/health") {
        if (!env.WORKBENCH_ACCESS_KEY || request.headers.get("X-Workbench-Key") !== env.WORKBENCH_ACCESS_KEY) {
          return json({ error: "访问密码错误，或 Worker 尚未设置 WORKBENCH_ACCESS_KEY。" }, 401, headers);
        }
      }
      let response;
      if (url.pathname === "/health" && request.method === "GET") {
        response = json({ ok: true, service: "block-workshop-build-api", chat_model_configured: !!env.CHAT_MODEL_URL, builder_model_configured: !!env.BUILDER_MODEL_URL });
      } else if ((url.pathname === "/chat/generate" || url.pathname === "/generate") && request.method === "POST") {
        response = await generatePlan(request, env, "chat");
      } else if (url.pathname === "/builder/generate" && request.method === "POST") {
        response = await generatePlan(request, env, "builder");
      } else if (url.pathname === "/build" && request.method === "POST") {
        response = await createBuild(request, env);
      } else if (url.pathname.startsWith("/status/") && request.method === "GET") {
        response = await buildStatus(url.pathname.split("/").pop(), env);
      } else if (url.pathname.startsWith("/logs/") && request.method === "GET") {
        response = await buildLogs(url.pathname.split("/").pop(), env);
      } else if (url.pathname.startsWith("/download/") && request.method === "GET") {
        response = await downloadJar(url.pathname.split("/").pop(), env);
      } else {
        response = json({ error: "Not found" }, 404);
      }
      const outHeaders = new Headers(response.headers);
      Object.entries(headers).forEach(([k, v]) => outHeaders.set(k, v));
      return new Response(response.body, { status: response.status, headers: outHeaders });
    } catch (error) {
      return json({ error: error.message || "服务器内部错误" }, 500, headers);
    }
  }
};
