// WD-01 browser evidence. Business actions in prototypes are not functional tests.
import fs from "node:fs/promises";
import path from "node:path";
import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";
import { spawn } from "node:child_process";
const out = process.env.WD_OUT;
const logs = path.join(out, "03-testes");
await fs.mkdir(logs, { recursive: true });
const req = createRequire(path.join(process.env.WD_BROWSER, "package.json"));
const mode = process.argv[2];
const sizes = [[1920,1080],[1440,900],[1366,768],[768,1024],[390,844]];
const themes = ["light","dark"];
const variants = ["blue","neutral","teal"];
const screens = ["navigation","library","editor","review","analytics"];
const routes = ["/","/revisar","/questoes","/revisao-interna","/catalogos","/analise-provas","/documento"];
const labels = {navigation:"Área de trabalho",library:"Banco de questões",editor:"Revisar digitalização",review:"Revisão interna",analytics:"Análise de provas"};
const save = async (name, value) => fs.writeFile(path.join(logs,name),JSON.stringify(value,null,2)+"\n");
const report = {mode,sha:process.env.GITHUB_SHA,baseline:process.env.WD_BASE,status:"NOT_RUN",cases:[]};
let browser, server;
const failures = [];
async function capture(page, relative) {
  const full = path.join(out,relative);
  await fs.mkdir(path.dirname(full),{recursive:true});
  await page.screenshot({path:full,animations:"disabled",fullPage:false});
  return relative;
}
async function measure(page) {
  return page.evaluate(() => ({
    viewport: innerWidth,
    documentWidth: document.documentElement.scrollWidth,
    horizontalOverflow: document.documentElement.scrollWidth > innerWidth+1,
    heading: document.querySelector("h1")?.textContent?.trim() ?? "",
    zoom: devicePixelRatio,
    scrollX,scrollY
  }));
}
async function waitServer(url) {
  for (let n=0;n<90;n++) {
    try { if ((await fetch(url,{signal:AbortSignal.timeout(2000)})).status<500) return; } catch {}
    await new Promise(r=>setTimeout(r,1000));
  }
  throw new Error("Local server did not become available");
}
try {
  const {chromium} = req("playwright");
  browser = await chromium.launch({headless:true});
  report.browser = browser.version();
  report.status = "RUNNING";
  if (mode === "prototypes") {
    const proto = path.resolve("docs/design/prototipos/index.html");
    const url = pathToFileURL(proto).href;
    for (const variant of variants) for (const theme of themes) for (const screen of screens) for (const [width,height] of sizes) {
      const row = {variant,theme,screen,width,height,fixture:"synthetic prototype",status:"FAIL",checks:{},errors:[],externalRequests:[]};
      const context = await browser.newContext({viewport:{width,height},deviceScaleFactor:1,reducedMotion:"reduce"});
      const page = await context.newPage();
      page.on("pageerror", e=>row.errors.push(String(e)));
      await page.route("**/*", async route=>{
        const target=route.request().url();
        if (target===url||target.startsWith("data:")) await route.continue();
        else {row.externalRequests.push(new URL(target).protocol);await route.abort();}
      });
      try {
        await page.goto(url,{waitUntil:"load"});
        await page.locator("#variant").selectOption(variant);
        await page.locator("#theme").selectOption(theme);
        await page.locator("#page").selectOption(screen);
        await page.locator("h1").waitFor();
        row.metrics=await measure(page);
        row.checks.heading=row.metrics.heading===labels[screen];
        row.checks.variant=await page.locator("#frame").getAttribute("data-variant")===variant;
        row.checks.theme=await page.locator("#frame").getAttribute("data-theme")===theme;
        row.checks.navigation=await page.locator('.navitem[aria-current="page"]').getAttribute("data-page")===screen;
        row.checks.reflow=!row.metrics.horizontalOverflow;
        row.screenshot=await capture(page,path.join("06-prototipos",variant,theme,screen+"__"+width+"x"+height+".png"));
        // Verify real keyboard navigation of the selector and the demo navigation.
        await page.locator("#variant").focus();
        row.checks.focus=await page.evaluate(()=>document.activeElement?.id==="variant" && getComputedStyle(document.activeElement).outlineStyle!=="none");
        await page.keyboard.press("Tab");
        row.checks.keyboard=await page.evaluate(()=>document.activeElement?.id==="theme");
        const other=screens[(screens.indexOf(screen)+1)%screens.length];
        await page.locator('.navitem[data-page="'+other+'"]').click();
        row.checks.navClick=await page.locator("#page").inputValue()===other;
        await page.locator("#page").selectOption(screen);
        if (width===1440) {
          await page.addScriptTag({path:req.resolve("axe-core/axe.min.js")});
          const axe=await page.evaluate(async()=>window.axe.run(document,{runOnly:{type:"tag",values:["wcag2a","wcag2aa","wcag21a","wcag21aa","wcag22aa"]}}));
          row.accessibility={version:axe.testEngine.version,violations:axe.violations.map(v=>({id:v.id,impact:v.impact,description:v.description,nodes:v.nodes.map(n=>({target:n.target,summary:n.failureSummary}))})),incomplete:axe.incomplete.map(v=>({id:v.id,nodes:v.nodes.length}))};
        }
        row.checks.noJsErrors=row.errors.length===0;
        row.checks.noExternalRequests=row.externalRequests.length===0;
        row.status=Object.values(row.checks).every(Boolean)?"PASS":"FAIL";
      } catch(e) {row.errors.push(String(e));}
      finally {await context.close();report.cases.push(row);await save("prototype-audit.json",report);}
    }
    report.status=report.cases.every(c=>c.status==="PASS")?"PASS":"FAIL";
  } else if (mode === "gate") {
    // Only boot the genuine baseline without credentials, on an OS-isolated loopback network.
    // No mock auth, no fake production keys, no real database requests.
    const cwd=path.join(process.env.WD_CHECKOUTS,"baseline");
    const url="http://127.0.0.1:4173";
    const stream=await fs.open(path.join(logs,"app-dev-baseline.txt"),"w");
    server=spawn("bun",["run","dev","--host","127.0.0.1","--port","4173","--strictPort"],{cwd,stdio:["ignore",stream.fd,stream.fd],detached:true,env:process.env});
    server.on("error", e=>failures.push(String(e)));
    await waitServer(url);
    for (const route of routes) for (const theme of themes) for (const [width,height] of sizes) {
      const row={route,theme,width,height,fixture:"no database configured",status:"BLOCKED",reason:"External database configuration unavailable; no module data tested.",errors:[]};
      const context=await browser.newContext({viewport:{width,height},deviceScaleFactor:1,serviceWorkers:"block"});
      const page=await context.newPage();
      page.on("pageerror",e=>row.errors.push(String(e)));
      await page.route("**/*",r=>r.request().url().startsWith(url+"/")?r.continue():r.abort());
      await page.addInitScript(t=>localStorage.setItem("digitalizador.theme",t),theme);
      try {
        await page.goto(url+route,{waitUntil:"domcontentloaded",timeout:25000});
        await page.getByRole("heading",{name:"Banco externo indisponível",exact:true}).waitFor({timeout:15000});
        row.gateObserved=true;
        row.metrics=await measure(page);
        row.actualTheme=await page.evaluate(()=>document.documentElement.classList.contains("dark")?"dark":"light");
        row.screenshot=await capture(page,path.join("02-evidencias-visuais","gate-sem-banco",(route==="/"?"digitalizar":route.slice(1))+"__"+theme+"__"+width+"x"+height+".png"));
      } catch(e) {row.errors.push(String(e));row.gateObserved=false;}
      finally {await context.close();report.cases.push(row);await save("gate-audit.json",report);}
    }
    report.status="BLOCKED";
    report.gateObservedCount=report.cases.filter(c=>c.gateObserved).length;
    report.note="Gate screenshots are real startup evidence, not module baseline captures or functional validation.";
  } else throw new Error("Unknown validation mode");
} catch(e) {report.status="BLOCKED";report.error=String(e);}
finally {
  if(server?.pid) {try{process.kill(-server.pid,"SIGTERM");}catch{}}
  if(browser) await browser.close();
  report.processErrors=failures;
  await save(mode==="gate"?"gate-audit.json":"prototype-audit.json",report);
}
if(mode==="prototypes" && report.status!=="PASS") process.exitCode=1;
if(mode==="gate" && !report.gateObservedCount) process.exitCode=1;
