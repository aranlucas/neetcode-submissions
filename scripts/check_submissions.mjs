// Compile judge snippets in isolation and run their colocated behavior fixtures.
import { spawn } from "node:child_process";
import { mkdtemp, readdir, readFile, rm, stat, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const PROBLEMS = path.join(ROOT, "Data Structures & Algorithms");
const WORKERS = 2;
const TIMEOUT_MS = 30_000;
// Each worker runs short-lived JVMs. Use one processor per JVM and limit JIT
// compilation to the startup-oriented tier.
const JVM_OPTIONS = ["-XX:ActiveProcessorCount=1", "-XX:TieredStopAtLevel=1"];

const rel = (file) => path.relative(ROOT, file);

function run(command, args) {
  return new Promise((resolve, reject) => {
    const child = spawn(command, args, { stdio: "inherit", timeout: TIMEOUT_MS });
    child.on("error", reject);
    child.on("close", (code, signal) => {
      if (code === 0) resolve();
      else reject(new Error(`Command '${command}' failed with ${signal ?? `exit status ${code}`}`));
    });
  });
}

async function isFile(file) {
  return (await stat(file).catch(() => null))?.isFile() ?? false;
}

async function checkSubmission(submission) {
  const fixture = path.join(path.dirname(submission), "BehaviorTest.java");
  if (!(await isFile(fixture))) {
    throw new Error(`Missing behavior fixture: ${rel(fixture)}`);
  }

  console.log(`Checking ${rel(submission)}`);
  const directory = await mkdtemp(path.join(tmpdir(), "neetcode-"));
  try {
    const solution = path.join(directory, "Solution.java");
    await writeFile(solution, "import java.util.*;\n" + (await readFile(submission, "utf8")));
    await run("javac", [
      ...JVM_OPTIONS.map((option) => `-J${option}`),
      "--release", "25", "-d", directory, solution, fixture,
    ]);
    await run("java", ["-ea", ...JVM_OPTIONS, "-cp", directory, "BehaviorTest"]);
  } finally {
    await rm(directory, { recursive: true, force: true });
  }
}

async function findSubmissions() {
  const entries = await readdir(PROBLEMS, { withFileTypes: true }).catch(() => []);
  const found = [];
  for (const entry of entries) {
    if (!entry.isDirectory()) continue;
    for (const name of await readdir(path.join(PROBLEMS, entry.name))) {
      if (/^submission-.*\.java$/.test(name)) found.push(path.join(PROBLEMS, entry.name, name));
    }
  }
  return found.sort();
}

async function main() {
  const submissions = await findSubmissions();
  if (submissions.length === 0) {
    console.error("No submissions found");
    return 1;
  }

  let failed = false;
  let next = 0;
  const worker = async () => {
    while (next < submissions.length) {
      const submission = submissions[next++];
      try {
        await checkSubmission(submission);
      } catch (error) {
        console.error(`Failed ${rel(submission)}: ${error.message}`);
        failed = true;
      }
    }
  };
  await Promise.all(Array.from({ length: WORKERS }, worker));
  return failed ? 1 : 0;
}

process.exitCode = await main();
