import http from "node:http";
import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(__dirname, "..");
const HOST = "127.0.0.1";
const PORT = Number(process.env.PORT) || 4173;
const PLAN_FILE = path.join(__dirname, "plan.json");
const MAX_BODY_BYTES = 1024 * 1024; // 1 MiB

const STATIC_FILES = {
  "/": { file: path.join(__dirname, "index.html"), type: "text/html; charset=utf-8" },
  "/index.html": { file: path.join(__dirname, "index.html"), type: "text/html; charset=utf-8" },
  "/playground": { file: path.join(__dirname, "playground.html"), type: "text/html; charset=utf-8" },
  "/playground.html": { file: path.join(__dirname, "playground.html"), type: "text/html; charset=utf-8" },
  "/cad": { file: path.join(__dirname, "cad-viewer.html"), type: "text/html; charset=utf-8" },
  "/cad-viewer.html": { file: path.join(__dirname, "cad-viewer.html"), type: "text/html; charset=utf-8" },
  "/styles.css": { file: path.join(__dirname, "styles.css"), type: "text/css; charset=utf-8" },
  "/icon.svg": { file: path.join(__dirname, "icon.svg"), type: "image/svg+xml" },
  "/plan.json": { file: path.join(__dirname, "plan.json"), type: "application/json; charset=utf-8" }
};

const STL_FILES = {
  "01_R0_TopRow_x12.stl": path.join(REPO_ROOT, "cad/keycaps/9sweep-lame-v1/01_R0_TopRow_x12.stl"),
  "02_R1_HomeRow_x10.stl": path.join(REPO_ROOT, "cad/keycaps/9sweep-lame-v1/02_R1_HomeRow_x10.stl"),
  "03_R1_Homing_FJ_x2.stl": path.join(REPO_ROOT, "cad/keycaps/9sweep-lame-v1/03_R1_Homing_FJ_x2.stl"),
  "04_R2_BotRow_x10.stl": path.join(REPO_ROOT, "cad/keycaps/9sweep-lame-v1/04_R2_BotRow_x10.stl"),
  "05_Thumb_Outer_x4.stl": path.join(REPO_ROOT, "cad/keycaps/9sweep-lame-v1/05_Thumb_Outer_x4.stl"),
  "06_Thumb_Main_Chevron_x2.stl": path.join(REPO_ROOT, "cad/keycaps/9sweep-lame-v1/06_Thumb_Main_Chevron_x2.stl"),
  "v2_alpha_LEFT.stl": path.join(REPO_ROOT, "cad/keycaps/9sweep-v2/01_Alpha_Bowl_14_LEFT.stl"),
  "v2_alpha_RIGHT.stl": path.join(REPO_ROOT, "cad/keycaps/9sweep-v2/02_Alpha_Bowl_14_RIGHT.stl"),
  "v2_accent_LEFT.stl": path.join(REPO_ROOT, "cad/keycaps/9sweep-v2/03_Accent_FJ_Thumb_4_LEFT.stl"),
  "v2_accent_RIGHT.stl": path.join(REPO_ROOT, "cad/keycaps/9sweep-v2/04_Accent_FJ_Thumb_4_RIGHT.stl"),
  "v2_clean_alpha_LEFT.stl": path.join(REPO_ROOT, "cad/keycaps/9sweep-v2/variants/clean/01_Alpha_Bowl_14_LEFT.stl"),
  "v2_clean_alpha_RIGHT.stl": path.join(REPO_ROOT, "cad/keycaps/9sweep-v2/variants/clean/02_Alpha_Bowl_14_RIGHT.stl"),
  "v2_clean_accent_LEFT.stl": path.join(REPO_ROOT, "cad/keycaps/9sweep-v2/variants/clean/03_Accent_FJ_Thumb_4_LEFT.stl"),
  "v2_clean_accent_RIGHT.stl": path.join(REPO_ROOT, "cad/keycaps/9sweep-v2/variants/clean/04_Accent_FJ_Thumb_4_RIGHT.stl"),
  "v2_tactile_accent_LEFT.stl": path.join(REPO_ROOT, "cad/keycaps/9sweep-v2/variants/tactile/03_Accent_FJ_Thumb_4_LEFT.stl"),
  "v2_tactile_accent_RIGHT.stl": path.join(REPO_ROOT, "cad/keycaps/9sweep-v2/variants/tactile/04_Accent_FJ_Thumb_4_RIGHT.stl"),
  "9sweep_assembly_closed_LEFT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v2/9sweep_assembly_closed_LEFT.stl"),
  "9sweep_assembly_open_L1_LEFT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v2/9sweep_assembly_open_L1_LEFT.stl"),
  "9sweep_assembly_open_L2_LEFT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v2/9sweep_assembly_open_L2_LEFT.stl"),
  "9sweep_bottom_LEFT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v2/9sweep_bottom_LEFT.stl"),
  "9sweep_bottom_RIGHT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v2/9sweep_bottom_RIGHT.stl"),
  "9sweep_top_LEFT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v2/9sweep_top_LEFT.stl"),
  "9sweep_top_RIGHT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v2/9sweep_top_RIGHT.stl"),
  "9sweep_top_wireless_LEFT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v2/9sweep_top_wireless_LEFT.stl"),
  "9sweep_top_wireless_RIGHT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v2/9sweep_top_wireless_RIGHT.stl"),
  "9sweep_foot_L1_short.stl": path.join(REPO_ROOT, "cad/9sweep-case-v2/9sweep_foot_L1_short.stl"),
  "9sweep_foot_L2_tall.stl": path.join(REPO_ROOT, "cad/9sweep-case-v2/9sweep_foot_L2_tall.stl"),
  "9sweep_mcu_cover_LEFT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v2/9sweep_mcu_cover_LEFT.stl"),
  "9sweep_mcu_cover_RIGHT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v2/9sweep_mcu_cover_RIGHT.stl"),
  "9sweep_mcu_cover_wireless_LEFT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v2/9sweep_mcu_cover_wireless_LEFT.stl"),
  "9sweep_mcu_cover_wireless_RIGHT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v2/9sweep_mcu_cover_wireless_RIGHT.stl"),
  "9sweep_mcu_cover_oled_LEFT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v2/9sweep_mcu_cover_oled_LEFT.stl"),
  "9sweep_mcu_cover_oled_RIGHT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v2/9sweep_mcu_cover_oled_RIGHT.stl"),
  "orig_Saddle.stl": path.join(REPO_ROOT, "cad/keycaps/klp-lame/Choc_Stem_Choc_Size_Saddle.stl"),
  "orig_Saddle_Tilted.stl": path.join(REPO_ROOT, "cad/keycaps/klp-lame/Choc_Stem_Choc_Size_Saddle_Tilted.stl"),
  "case_top.stl": path.join(REPO_ROOT, "cad/chocofi/top.stl"),
  "case_bottom.stl": path.join(REPO_ROOT, "cad/chocofi/bottom.stl"),
  "v3mx_assembly_closed_LEFT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx/9sweep_v3_mx_assembly_closed_LEFT.stl"),
  "v3mx_bottom_LEFT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx/9sweep_v3_mx_bottom_LEFT.stl"),
  "v3mx_bottom_RIGHT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx/9sweep_v3_mx_bottom_RIGHT.stl"),
  "v3mx_battery_shield.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx/9sweep_v3_mx_battery_shield.stl"),
  "v3mx_plate_LEFT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx/9sweep_v3_mx_plate_LEFT.stl"),
  "v3mx_plate_RIGHT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx/9sweep_v3_mx_plate_RIGHT.stl"),
  "v3mx_visor_LEFT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx/9sweep_v3_mx_visor_LEFT.stl"),
  "v3mx_visor_RIGHT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx/9sweep_v3_mx_visor_RIGHT.stl"),
  "v3mx_visor_blank_LEFT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx/9sweep_v3_mx_visor_blank_LEFT.stl"),
  "v3mx_visor_blank_RIGHT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx/9sweep_v3_mx_visor_blank_RIGHT.stl"),
  "v3mx_mcu_cover_LEFT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx/9sweep_v3_mx_mcu_cover_LEFT.stl"),
  "v3mx_mcu_cover_RIGHT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx/9sweep_v3_mx_mcu_cover_RIGHT.stl"),
  "v3mx_acc_cover_LEFT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx/9sweep_v3_mx_acc_cover_LEFT.stl"),
  "v3mx_acc_cover_RIGHT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx/9sweep_v3_mx_acc_cover_RIGHT.stl"),
  "v3mx_acc_cover_blank_LEFT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx/9sweep_v3_mx_acc_cover_blank_LEFT.stl"),
  "v3mx_acc_cover_blank_RIGHT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx/9sweep_v3_mx_acc_cover_blank_RIGHT.stl"),
  "v3mxw_assembly_desk_LEFT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx-wedge/9sweep_v3_mx_wedge_assembly_desk_LEFT.stl"),
  "v3mxw_bottom_LEFT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx-wedge/9sweep_v3_mx_wedge_bottom_LEFT.stl"),
  "v3mxw_bottom_RIGHT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx-wedge/9sweep_v3_mx_wedge_bottom_RIGHT.stl"),
  "v3mxw_battery_shield.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx-wedge/9sweep_v3_mx_wedge_battery_shield.stl"),
  "v3mxw_plate_LEFT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx-wedge/9sweep_v3_mx_wedge_plate_LEFT.stl"),
  "v3mxw_plate_RIGHT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx-wedge/9sweep_v3_mx_wedge_plate_RIGHT.stl"),
  "v3mxw_mcu_cover_LEFT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx-wedge/9sweep_v3_mx_wedge_mcu_cover_LEFT.stl"),
  "v3mxw_mcu_cover_RIGHT.stl": path.join(REPO_ROOT, "cad/9sweep-case-v3-mx-wedge/9sweep_v3_mx_wedge_mcu_cover_RIGHT.stl")
};

function sendJson(res, status, payload) {
  const body = JSON.stringify(payload, null, 2);
  res.writeHead(status, {
    "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": "no-store"
  });
  res.end(body);
}

function readRequestBody(req) {
  return new Promise((resolve, reject) => {
    let size = 0;
    const chunks = [];
    req.on("data", (chunk) => {
      size += chunk.length;
      if (size > MAX_BODY_BYTES) {
        reject(Object.assign(new Error("Payload melebihi batas 1 MiB"), { status: 413 }));
        req.destroy();
        return;
      }
      chunks.push(chunk);
    });
    req.on("end", () => resolve(Buffer.concat(chunks).toString("utf8")));
    req.on("error", reject);
  });
}

async function writeAtomicJson(filePath, data) {
  const tmpPath = filePath + ".tmp";
  const content = JSON.stringify(data, null, 2) + "\n";
  await fs.writeFile(tmpPath, content, "utf8");
  await fs.rename(tmpPath, filePath);
}

const server = http.createServer(async (req, res) => {
  const reqUrl = new URL(req.url || "/", `http://${HOST}:${PORT}`);
  const pathname = reqUrl.pathname;

  if (pathname === "/api/plan") {
    if (req.method === "GET") {
      try {
        const raw = await fs.readFile(PLAN_FILE, "utf8");
        const parsed = JSON.parse(raw);
        sendJson(res, 200, { ok: true, file: "planner/plan.json", data: parsed });
      } catch (err) {
        if (err && err.code === "ENOENT") {
          sendJson(res, 404, { ok: false, error: "planner/plan.json belum dibuat" });
          return;
        }
        sendJson(res, 500, { ok: false, error: "Gagal membaca planner/plan.json" });
      }
      return;
    }

    if (req.method === "PUT" || req.method === "POST") {
      try {
        const raw = await readRequestBody(req);
        const parsed = JSON.parse(raw);
        if (!parsed || typeof parsed !== "object" || !Array.isArray(parsed.items)) {
          sendJson(res, 400, { ok: false, error: "Format plan harus objek JSON dengan array 'items'" });
          return;
        }
        await writeAtomicJson(PLAN_FILE, parsed);
        sendJson(res, 200, { ok: true, file: "planner/plan.json", savedAt: new Date().toISOString() });
      } catch (err) {
        const status = (err && err.status) || 400;
        sendJson(res, status, { ok: false, error: (err && err.message) || "JSON tidak valid" });
      }
      return;
    }

    sendJson(res, 405, { ok: false, error: "Method tidak diizinkan" });
    return;
  }

  if ((req.method === "GET" || req.method === "HEAD") && pathname.startsWith("/stl/")) {
    const key = decodeURIComponent(pathname.slice(5));
    const filePath = STL_FILES[key];
    if (!filePath) {
      res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
      res.end("STL tidak terdaftar");
      return;
    }
    try {
      const content = await fs.readFile(filePath);
      res.writeHead(200, {
        "Content-Type": "model/stl",
        "Content-Length": content.length,
        "Cache-Control": "no-store"
      });
      res.end(req.method === "HEAD" ? undefined : content);
    } catch {
      res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
      res.end("File STL tidak ditemukan");
    }
    return;
  }

  if (req.method === "GET" || req.method === "HEAD") {
    const entry = STATIC_FILES[pathname];
    if (!entry) {
      res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
      res.end("Not found");
      return;
    }
    try {
      const content = await fs.readFile(entry.file);
      res.writeHead(200, {
        "Content-Type": entry.type,
        "Cache-Control": "no-store"
      });
      res.end(req.method === "HEAD" ? undefined : content);
    } catch {
      res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
      res.end("File belum tersedia");
    }
    return;
  }

  res.writeHead(405, { "Content-Type": "text/plain; charset=utf-8" });
  res.end("Method not allowed");
});

server.listen(PORT, HOST, () => {
  console.log(`9sweep Planner    : http://${HOST}:${PORT}/`);
  console.log(`9sweep Playground : http://${HOST}:${PORT}/playground`);
  console.log(`9sweep CAD Viewer : http://${HOST}:${PORT}/cad`);
  console.log(`Auto-save aktif ke ${PLAN_FILE}`);
});
