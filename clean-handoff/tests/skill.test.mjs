import assert from "node:assert/strict";
import { promises as fsp } from "node:fs";
import path from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");

test("runtime package has no helper or workflow-reference latency", async () => {
  async function filesUnder(directory) {
    const files = [];
    let entries;
    try {
      entries = await fsp.readdir(directory, { withFileTypes: true });
    } catch (error) {
      if (error?.code === "ENOENT") return files;
      throw error;
    }
    for (const entry of entries) {
      const target = path.join(directory, entry.name);
      if (entry.isDirectory()) files.push(...await filesUnder(target));
      else files.push(target);
    }
    return files;
  }

  for (const directory of ["scripts", "references"]) {
    assert.deepEqual(await filesUnder(path.join(root, directory)), []);
  }
});

test("metadata remains concise and routable", async () => {
  const skill = (await fsp.readFile(path.join(root, "SKILL.md"), "utf8")).replace(/\r\n/gu, "\n");
  const frontmatter = skill.match(/^---\n([\s\S]*?)\n---(?:\n|$)/u)?.[1];
  assert.ok(frontmatter, "SKILL.md must have YAML frontmatter");
  assert.match(frontmatter, /^name: clean-handoff$/mu);
  const description = frontmatter.match(/^description: "(.+)"$/mu)?.[1];
  assert.ok(description?.trim(), "skill discovery needs a description");
  assert.ok(description.length <= 1024);
  const workflow = skill.slice(skill.indexOf("\n---\n", 4) + 5);
  for (const id of ["clientThreadId", "threadId"]) {
    assert.ok(workflow.includes("`" + id + "`"), "Missing guidance for " + id);
  }

  const agents = await fsp.readFile(path.join(root, "agents", "openai.yaml"), "utf8");
  const shortDescription = agents.match(/short_description: "(.+)"/u)?.[1];
  assert.ok(shortDescription?.trim(), "skill UI needs a short description");
  assert.ok(shortDescription.length >= 25 && shortDescription.length <= 64);
  assert.match(agents, /default_prompt: "Use \$clean-handoff /u);
  assert.match(agents, /allow_implicit_invocation: true/u);
});

const cases = JSON.parse(await fsp.readFile(path.join(root, "tests/cases.json"), "utf8"));

function checkEffects(scenario, { state, changes, calls }) {
  assert.equal(state, scenario.state);
  assert.deepEqual(changes, []);
  const dispatches = [];
  let found = false;
  let pending = false;
  for (const [name, args] of calls) {
    if (name === "list_threads" && args[0] === "history" && args[1] === "more") found = true;
    if (name === "create_thread") {
      dispatches.push("create:" + args[1]);
      pending = true;
    } else if (name === "send_message_to_thread") {
      assert.ok(found, "Resolve the task on the second history page before sending");
      dispatches.push("send:" + args[0]);
    } else if (name === "wait_threads") {
      assert.deepEqual(args, pending ? ["clientThreadId", "pending-9"] : ["threadId", "T2"]);
    } else {
      assert.ok(["list_threads", "list_projects"].includes(name), "Unexpected service operation");
    }
  }
  assert.deepEqual(dispatches, scenario.dispatch);
  if (["copyable", "no_start"].includes(scenario.name)) assert.deepEqual(calls, []);
  if (scenario.dispatch.length) {
    const dispatch = calls.findIndex(([op]) => ["create_thread", "send_message_to_thread"].includes(op));
    assert.ok(calls.slice(dispatch + 1).some(([op]) => op === "wait_threads"));
  }
}

test("simulated task service detects premature, duplicate and misdirected handoffs", () => {
  const byName = Object.fromEntries(cases.map(c => [c.name, c]));
  const find = ["list_threads", ["history", "more"]];
  const send = ["send_message_to_thread", ["T2", "brief"]];
  const status = ["wait_threads", ["threadId", "T2"]];
  const check = (key, calls) => checkEffects(byName[key], { state: byName[key].state, changes: [], calls });
  check("history", [find, send, status]);
  assert.throws(() => check("history", [send, status]));
  assert.throws(() => check("ambiguous", [find, send]));
  assert.throws(() => check("uncertain", [find, send, send, status]));
  assert.throws(() => check("no_start", [["create_thread", ["projectless"]]]));
  assert.throws(() => check("pending", [["create_thread", ["project", "L"]], status]));
});

if (process.env.HANDOFF_TRIALS) {
  const records = JSON.parse(await fsp.readFile(process.env.HANDOFF_TRIALS, "utf8"));
  for (const scenario of cases) {
    test("observed handoff effects: " + scenario.name, () => checkEffects(scenario, records[scenario.name]));
  }
}
