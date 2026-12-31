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


async function generatePlan(request, env) {
  if (!env.GEMINI_API_KEY) return json({ error: "AI 尚未配置。请在 Worker 中设置 GEMINI_API_KEY。" }, 503);
  const body = await request.json();
  const model = ["gemini-3.5-flash-lite", "gemini-3.8-flash"].includes(body.model) ? body.model : (env.GEMINI_MODEL || "gemini-3.5-flash-lite");
  const prompt = String(body.prompt || "").trim();
  if (!prompt || prompt.length > 4000) return json({ error: "需求不能为空，且不能超过 4000 个字符。" }, 400);
  const existingItems = Array.isArray(body.items) ? body.items.slice(0, 20) : [];
  const history = Array.isArray(body.history) ? body.history.slice(-10).map(turn => ({
    role: turn.role === "assistant" ? "assistant" : "user",
    text: String(turn.text || "").slice(0, 1200)
  })) : [];
  const context = "当前项目已有物品/方块：\n" + JSON.stringify(existingItems) +
    "\n最近对话记录：\n" + history.map(turn => turn.role + "：" + turn.text).join("\n") +
    "\n玩家本轮发言：\n" + prompt;
  const system = [
    "你是方块工坊里的 Minecraft 模组制作助手。你要像真人助手一样和玩家连续对话，逐步把模组做出来。",
    "玩家先自由描述想法。不要要求玩家先填写表单，也不要一上来就把想法直接变成物品清单。",
    "先判断目前缺少哪些会影响制作的关键信息。通常需要确认：Java版还是基岩版；游戏版本；如果是Java版，使用Fabric、Forge还是NeoForge等加载器。",
    "如果玩家没有说平台，先用自然、简短的中文询问Java版还是基岩版。不要一次抛出一长串问题。",
    "如果已经确定Java版但没确定版本，接着问Minecraft版本；如果是Java版但没确定加载器，再问加载器。基岩版不问Java模组加载器。",
    "每轮最多问一个最重要的问题。玩家已经明确说过的信息不要重复询问。",
    "玩家可以用自然语言回答，不要求固定格式。结合整个对话理解答案。",
    "只有当平台、版本以及适用的加载器等基本配置明确后，才进入制作计划。若玩法细节不足，可继续问一个问题；若需求足够明确，就整理计划。",
    "如果玩家明确要求先按推荐配置做，可以推荐 Java 1.21.1 + Fabric；但必须说明这是推荐，不要假装玩家已经选择。",
    "当前可真正导出的配置有限：Java 1.21.1 + Fabric；基岩版基础 Add-On；LeviLamina C++ 工程骨架。其他Java版本/加载器尚未适配。不要谎称未适配配置可构建。",
    "制作计划中的 features 应列出玩家描述的核心玩法和功能，steps 给出简短制作步骤，note 说明当前生成器不能实现或尚未适配的部分。不要把纯设计描述说成已实现的代码。只在进入制作计划时更新物品/方块清单。保留玩家没有要求删除的现有内容。",
    "只输出 JSON，不要 Markdown，不要代码围栏。",
    '提问时格式：{"action":"ask","reply":"给玩家看的自然中文问题"}',
    '制作计划时格式：{"action":"plan","reply":"简短说明制作计划","summary":"简短说明","features":["玩法功能描述"],"steps":["制作步骤"],"note":"适配说明或限制","config":{"platform":"java或bedrock或cpp","javaVersion":"1.21.1","loader":"fabric","bedrockVersion":"1.21.120","bedrockType":"both","leviVersion":"26.51.*","cppTarget":"server"},"items":[{"name":"中文名称","id":"lower_snake_case","type":"item或block","stack":64}]}',
    "ID 必须以小写英文字母开头，只能包含小写英文、数字、下划线。type 只能是 item 或 block；stack 只能是 1、16、64。最多 20 项。",
    "不要声称已经生成、编译或测试了完整模组代码。当前这里只负责对话收集需求和基础物品/方块规划。"
  ].join("\n");
  const response = await fetch("https://generativelanguage.googleapis.com/v1beta/models/" +
    encodeURIComponent(model) + ":generateContent?key=" + encodeURIComponent(env.GEMINI_API_KEY), {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({
        systemInstruction: { parts: [{ text: system }] },
        contents: [{ role: "user", parts: [{ text: context }] }],
        generationConfig: { responseMimeType: "application/json", temperature: 0.35 }
      })
    });
  const raw = await response.text();
  if (!response.ok) return json({ error: "AI 接口返回 " + response.status + "：" + raw.slice(0, 900) }, 502);
  let payload;
  try { payload = JSON.parse(raw); } catch { return json({ error: "AI 返回格式无法解析。" }, 502); }
  const textPart = payload.candidates?.[0]?.content?.parts?.map(p => p.text || "").join("") || "";
  let plan;
  try { plan = JSON.parse(textPart); } catch { return json({ error: "AI 没有返回有效 JSON，请重试。" }, 502); }
  if (plan.action === "ask") return json({ action: "ask", reply: String(plan.reply || "我还需要确认一件事：你想使用哪个 Minecraft 版本？").slice(0, 800) });
  const items = (Array.isArray(plan.items) ? plan.items : []).slice(0, 20).map(item => ({
    name: String(item.name || "").slice(0, 48),
    id: String(item.id || "").toLowerCase().slice(0, 40),
    type: item.type === "block" ? "block" : "item",
    stack: [1, 16, 64].includes(Number(item.stack)) ? Number(item.stack) : 64
  })).filter(item => item.name && /^[a-z][a-z0-9_]*$/.test(item.id));
  const cfg = plan.config && typeof plan.config === "object" ? plan.config : {};
  const config = {
    platform: ["java", "bedrock", "cpp"].includes(cfg.platform) ? cfg.platform : "java",
    javaVersion: ["1.21.1", "1.21.4", "1.20.1", "1.19.2", "1.18.2", "1.16.5"].includes(cfg.javaVersion) ? cfg.javaVersion : "1.21.1",
    loader: ["fabric", "forge", "neoforge", "quilt"].includes(cfg.loader) ? cfg.loader : "fabric",
    bedrockVersion: ["1.21.80", "1.21.90", "1.21.100", "1.21.110", "1.21.120"].includes(cfg.bedrockVersion) ? cfg.bedrockVersion : "1.21.120",
    bedrockType: ["both", "behavior", "resource"].includes(cfg.bedrockType) ? cfg.bedrockType : "both",
    leviVersion: String(cfg.leviVersion || "26.51.*").slice(0, 32),
    cppTarget: cfg.cppTarget === "client" ? "client" : "server"
  };
  const designPlan = { features: (Array.isArray(plan.features) ? plan.features : []).slice(0, 12).map(x => String(x).slice(0, 180)), steps: (Array.isArray(plan.steps) ? plan.steps : []).slice(0, 8).map(x => String(x).slice(0, 120)), note: String(plan.note || "").slice(0, 400) };
  return json({ action: "plan", config, plan: designPlan, reply: String(plan.reply || plan.summary || "制作计划已整理。").slice(0, 800), summary: String(plan.summary || "已完成模组内容规划。").slice(0, 500), items });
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
        response = json({ ok: true, service: "block-workshop-build-api" });
      } else if (url.pathname === "/generate" && request.method === "POST") {
        response = await generatePlan(request, env);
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
