import { Router, type IRouter } from "express";
import { spawn, type ChildProcess } from "child_process";
import path from "path";
import {
  GetMeasurementStatusResponse,
  GetMeasurementJobResponse,
  GetFrequencyResponseResponse,
  DesignFilterBody,
  DesignFilterResponse,
  GetCorrectedResponseResponse,
  ExportCamillaDspResponse,
  StartMeasurementResponse,
} from "@workspace/api-zod";

const router: IRouter = Router();

const HELPER = path.resolve(
  process.cwd(),
  "../../room-correction/ui/api_helper.py",
);

let activeJob: ChildProcess | null = null;
let jobLog = "";
let jobExitCode: number | null = null;
let jobRunning = false;

function runHelper(args: string[]): Promise<string> {
  return new Promise((resolve, reject) => {
    const proc = spawn("python3", [HELPER, ...args]);
    let stdout = "";
    let stderr = "";
    proc.stdout.on("data", (d: Buffer) => (stdout += d.toString()));
    proc.stderr.on("data", (d: Buffer) => (stderr += d.toString()));
    proc.on("close", (code) => {
      if (code === 0) resolve(stdout.trim());
      else reject(new Error(stderr.trim() || `exit code ${code}`));
    });
  });
}

router.get("/measurement/status", async (req, res): Promise<void> => {
  try {
    const raw = await runHelper(["status"]);
    const parsed = GetMeasurementStatusResponse.safeParse({
      ...JSON.parse(raw),
      isMeasuring: jobRunning,
    });
    if (!parsed.success) {
      res.status(500).json({ error: "Invalid response from helper" });
      return;
    }
    res.json(parsed.data);
  } catch (err) {
    req.log.error({ err }, "measurement status failed");
    res.status(500).json({ error: String(err) });
  }
});

router.post("/measurement/start", async (req, res): Promise<void> => {
  if (jobRunning) {
    res.status(409).json({ error: "Measurement already running" });
    return;
  }
  jobLog = "";
  jobExitCode = null;
  jobRunning = true;
  activeJob = spawn("python3", [HELPER, "measure"]);
  activeJob.stdout!.on("data", (d: Buffer) => (jobLog += d.toString()));
  activeJob.stderr!.on("data", (d: Buffer) => (jobLog += d.toString()));
  activeJob.on("close", (code) => {
    jobExitCode = code ?? 1;
    jobRunning = false;
    activeJob = null;
  });
  const result = StartMeasurementResponse.parse({
    running: true,
    exitCode: null,
    log: "",
  });
  res.status(202).json(result);
});

router.get("/measurement/job", (_req, res): void => {
  const result = GetMeasurementJobResponse.parse({
    running: jobRunning,
    exitCode: jobExitCode,
    log: jobLog,
  });
  res.json(result);
});

router.get("/measurement/frequency-response", async (req, res): Promise<void> => {
  try {
    const raw = await runHelper(["frequency-response"]);
    const parsed = GetFrequencyResponseResponse.safeParse(JSON.parse(raw));
    if (!parsed.success) {
      res.status(500).json({ error: "Invalid response from helper" });
      return;
    }
    res.json(parsed.data);
  } catch (err) {
    req.log.warn({ err }, "no measurement available");
    res.status(404).json({ error: "No measurement available" });
  }
});

router.post("/measurement/filter/design", async (req, res): Promise<void> => {
  const body = DesignFilterBody.safeParse(req.body);
  if (!body.success) {
    res.status(400).json({ error: body.error.message });
    return;
  }
  const { numTaps = 4095, targetStyle = "flat", maxBoostDb = 12 } = body.data;
  try {
    const raw = await runHelper([
      "design-filter",
      String(Math.round(numTaps)),
      targetStyle,
      String(maxBoostDb),
    ]);
    const parsed = DesignFilterResponse.safeParse(JSON.parse(raw));
    if (!parsed.success) {
      res.status(500).json({ error: "Invalid response from helper" });
      return;
    }
    res.json(parsed.data);
  } catch (err) {
    req.log.warn({ err }, "filter design failed");
    res.status(404).json({ error: "No measurement available" });
  }
});

router.get(
  "/measurement/filter/corrected-response",
  async (req, res): Promise<void> => {
    try {
      const raw = await runHelper(["corrected-response"]);
      const parsed = GetCorrectedResponseResponse.safeParse(JSON.parse(raw));
      if (!parsed.success) {
        res.status(500).json({ error: "Invalid response from helper" });
        return;
      }
      res.json(parsed.data);
    } catch (err) {
      req.log.warn({ err }, "no filter available");
      res.status(404).json({ error: "No filter available" });
    }
  },
);

router.post("/measurement/export", async (req, res): Promise<void> => {
  try {
    const raw = await runHelper(["export"]);
    const parsed = ExportCamillaDspResponse.safeParse(JSON.parse(raw));
    if (!parsed.success) {
      res.status(500).json({ error: "Invalid response from helper" });
      return;
    }
    res.json(parsed.data);
  } catch (err) {
    req.log.warn({ err }, "export failed");
    res.status(404).json({ error: "No filter available" });
  }
});

export default router;
