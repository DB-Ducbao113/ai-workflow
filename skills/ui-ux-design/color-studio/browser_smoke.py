#!/usr/bin/env python3
"""Single-process Chrome smoke: interactive controls + screenshots, no CDN.

Runs an isolated Chrome profile with one page/session, then closes it.
Evidence is written to the project's ignored tasks folder, not the plugin.
"""
import argparse
import base64
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import functools
import json
import os
from pathlib import Path
import shutil
import socket
import struct
import subprocess
import tempfile
import threading
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CHROME = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


class CDP:
    def __init__(self, port, route):
        self.sock = socket.create_connection(("127.0.0.1", int(port)), timeout=25)
        self.sock.settimeout(25)
        key = base64.b64encode(os.urandom(16)).decode()
        request = (
            f"GET {route} HTTP/1.1\r\n"
            f"Host: 127.0.0.1:{port}\r\n"
            "Upgrade: websocket\r\nConnection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n"
            "Origin: http://localhost\r\n\r\n"
        )
        self.sock.sendall(request.encode())
        headers = b""
        while b"\r\n\r\n" not in headers:
            headers += self.sock.recv(4096)
            if len(headers) > 12000:
                raise RuntimeError("Unexpected WebSocket header size")
        if b" 101 " not in headers.split(b"\r\n", 1)[0]:
            raise RuntimeError("Chrome rejected DevTools socket")
        self.identifier = 0

    def read(self, length):
        buffer = bytearray()
        while len(buffer) < length:
            data = self.sock.recv(length-len(buffer))
            if not data:
                raise EOFError("Chrome disconnected")
            buffer.extend(data)
        return bytes(buffer)

    def recv(self):
        a, b = self.read(2)
        size = b & 127
        if size == 126:
            size = struct.unpack(">H", self.read(2))[0]
        elif size == 127:
            size = struct.unpack(">Q", self.read(8))[0]
        mask = self.read(4) if b & 128 else None
        data = self.read(size)
        if mask:
            data = bytes(val ^ mask[i % 4] for i, val in enumerate(data))
        if (a & 15) == 8:
            raise EOFError("CDP connection closed")
        return json.loads(data)

    def send(self, method, params=None, session=None):
        self.identifier += 1
        value = {"id": self.identifier, "method": method, "params": params or {}}
        if session:
            value["sessionId"] = session
        data = json.dumps(value).encode()
        header = bytearray([0x81])
        if len(data) < 126:
            header.append(128 | len(data))
        elif len(data) < 65536:
            header.append(128 | 126)
            header += struct.pack(">H", len(data))
        else:
            header.append(128 | 127)
            header += struct.pack(">Q", len(data))
        mask = os.urandom(4)
        self.sock.sendall(header + mask +
                          bytes(val ^ mask[i % 4] for i, val in enumerate(data)))
        while True:
            response = self.recv()
            if response.get("id") != self.identifier:
                continue
            if "error" in response:
                raise RuntimeError(f"{method}: {response['error']}")
            return response.get("result", {})

    def close(self):
        self.sock.close()


SCRIPT = r"""(() => {
 const engine = window.ColorEngine, studio = window.ColorStudio;
 const assertion = (condition, message) => {
   if (!condition) throw new Error(message);
 };
 const result = [];
 assertion(engine && studio && window.ColorStudioPresets.length === 5,
   "Library or color engine was not initialized");
 assertion(document.querySelectorAll("#token-list .token-item").length === 21,
   "Expected exactly 21 semantic token choices");
 result.push("preset library, engine, 21 tokens");
 const initial = studio.getState();
 assertion(initial.audit.passes === 18,"Initial preset contrasts failed");
 const initialHue = initial.settings.hue;
 const hue = document.getElementById("hue-slider");
 hue.value = "45";
 hue.dispatchEvent(new Event("input", {bubbles:true}));
 assertion(studio.getState().settings.hue === 45,"Hue slider did not update");
 assertion(studio.getState().roles.action !== initial.roles.action,
   "Dragged hue did not update actual CTA");
 result.push("hue slider updates real CTA and token system");
 const wheel = document.getElementById("wheel");
 wheel.dispatchEvent(new KeyboardEvent("keydown", {key:"ArrowRight",bubbles:true}));
 assertion(studio.getState().settings.hue === 46,"Wheel keyboard controls failed");
 result.push("keyboard-accessible color wheel");
 document.querySelector('[data-harmony="triadic"]').click();
 assertion(studio.getState().settings.harmony === "triadic",
   "Harmony mode was not applied");
 result.push("triadic harmony selection");
 document.getElementById("theme-dark").click();
 assertion(studio.getState().settings.theme === "dark","Dark mode not applied");
 document.getElementById("theme-light").click();
 result.push("light/dark dynamic theme");
 document.querySelector('[data-view="components"]').click();
 assertion(!document.getElementById("components-view").hidden,
   "Components preview not visible");
 document.querySelector('[data-view="gradient"]').click();
 assertion(!document.getElementById("gradient-view").hidden,
   "Gradient preview not visible");
 result.push("preview tab switching");
 const mix = document.getElementById("mix-slider");
 mix.value="73";mix.dispatchEvent(new Event("input",{bubbles:true}));
 assertion(document.getElementById("mix-value").textContent==="73%",
   "Mixer slider did not update");
 document.getElementById("mix-accent").click();
 const blend = studio.getState().roles.accent;
 assertion(/^#[0-9A-F]{6}$/.test(blend),"Mixer result is not a valid HEX");
 result.push("OKLab mixer apply to Accent 1");
 const frozen=studio.getState().roles.accent;
 hue.value="240";hue.dispatchEvent(new Event("input",{bubbles:true}));
 assertion(studio.getState().roles.accent===frozen,
   "Locked accent was mutated by hue slider");
 result.push("role lock preserves custom mix");
 studio.editRole("onAction",studio.getState().roles.action);
 assertion(studio.getState().audit.passes < 18,
   "Invalid contrast did not produce a warning");
 document.getElementById("auto-repair").click();
 assertion(studio.getState().audit.passes===18,
   "Auto repair did not restore role contrast");
 result.push("failing text contrast and auto-repair");
 const exhaustive=[];
 for(const theme of ["light","dark"])
  for(const mode of Object.keys(engine.harmonyOffsets))
   for(const hue of [0,55,145,250,335])
    for(const brightness of [16,35,54,75]) {
      const p=engine.generate({theme,harmony:mode,hue,saturation:60,pastel:85,brightness});
      const bad=engine.audit(p).filter(x=>!x.pass);
      if(bad.length)exhaustive.push({theme,mode,hue,brightness,
        bad:bad.map(x=>x.foreground+"/"+x.background+":"+x.ratio.toFixed(2))});
    }
 assertion(exhaustive.length===0,
   "Generated palettes failed 18-pair audit: "+JSON.stringify(exhaustive.slice(0,8)));
 result.push("240 generated harmonies AA");
 assertion(engine.contrast("#FFFFFF","#000000")>20.99,
   "WCAG engine white-black failed");
 assertion(engine.mix("#FF0000","#0000FF",0)==="#FF0000","Mixer endpoint A failed");
 assertion(engine.mix("#FF0000","#0000FF",100)==="#0000FF","Mixer endpoint B failed");
 result.push("WCAG arithmetic and mixer endpoints");
 const token = "action";
 const manual = "#264A72";
 document.querySelector('[data-token="action"]').click();
 const field = document.getElementById("selected-hex-input");
 field.value = manual;
 document.getElementById("apply-hex").click();
 assertion(studio.getState().roles.action===manual,
   "Manual HEX editor did not apply the selected token");
 assertion(studio.getState().lockedRoles.includes(token),
   "Manual edits must explicitly preserve a locked token");
 result.push("manual HEX editing and locking");
 const tone=document.querySelector("#tone-ramp [data-tone]");
 const toneHex=tone.dataset.tone;
 tone.click();
 assertion(studio.getState().roles.action===toneHex,
   "Tone ramp failed to apply the chosen shade");
 result.push("tone ramp selection");
 const exported = studio.getState();
 assertion(exported.audit.required===18 &&
   exported.audit.pairs.length===18 &&
   exported.roles.action===toneHex &&
   exported.lockedRoles.includes("action"),
   "Export data did not include semantic tokens and audit evidence");
 const css=engine.css(exported.roles);
 assertion(css.includes("--color-action: "+toneHex) &&
   css.includes("--color-on-action: "),
   "CSS serializer did not include role tokens");
 result.push("export JSON schema and CSS variable serialization");
 studio.applyPreset("lavender-apricot");
 document.querySelector('[data-view="dashboard"]').click();
 assertion(studio.getState().audit.passes===18,"Reset preset contrast failed");
 const w=document.querySelector(".chart-bars .bar-running").getBoundingClientRect();
 assertion(w.height>25,"Bar chart was invisible");
 result.push("reset, dashboard visual bar geometry");
 assertion(document.querySelectorAll(".ux-step[href]").length===3 &&
   document.getElementById("preview-panel") &&
   document.getElementById("palette-start"),
   "Three-step first-use guidance is missing or has dead anchors");
 result.push("recognizable three-step navigation with real targets");
 assertion(document.querySelectorAll(".ui-chevron").length===2 &&
   !document.querySelector(".chart-card").textContent.includes(String.fromCharCode(0x2304)),
   "Shared SVG chevrons missing or legacy glyph remains");
 for (const control of ["preset-select","chart-period-select"]) {
   const select=document.getElementById(control);
   const icon=select.parentElement.querySelector(".ui-chevron");
   assertion(getComputedStyle(select).appearance==="none",
     control+" still shows a platform-native double arrow");
   assertion(icon && getComputedStyle(icon).pointerEvents==="none",
     control+" icon intercepts select interaction");
   assertion(select.getBoundingClientRect().height>=44,
     control+" target height below 44px");
 }
 result.push("aligned custom chevrons and native select semantics");
 const period=document.getElementById("chart-period-select");
 const summary=document.getElementById("chart-data-summary");
 const bar=document.querySelector(".chart-bars .bar-running");
 const firstHeight=bar.style.getPropertyValue("--bar-size");
 period.value="previous";period.dispatchEvent(new Event("change",{bubbles:true}));
 assertion(summary.textContent.includes("36.0 km") &&
   bar.style.getPropertyValue("--bar-size")!==firstHeight,
   "The period dropdown still has fake/no-op interaction");
 period.value="current";period.dispatchEvent(new Event("change",{bubbles:true}));
 assertion(summary.textContent.includes("42.6 km"),
   "The current synthetic chart total is inconsistent");
 result.push("period select updates true synthetic preview data");
 assertion(getComputedStyle(document.querySelector(".bar-cycling")).backgroundImage==="none" &&
   getComputedStyle(document.querySelector(".bar-walking")).backgroundImage==="none",
   "Cycling or walking still uses full-height busy texture");
 assertion(getComputedStyle(document.querySelector(".bar-cycling"),"::after").content!=="none" &&
   getComputedStyle(document.querySelector(".bar-walking"),"::after").content!=="none",
   "Top category markers were not rendered");
 result.push("solid bars and restrained matching category markers");
 const feedback=document.getElementById("demo-feedback");
 assertion(feedback.hidden,"Fake workout action showed feedback before use");
 document.getElementById("demo-workout").click();
 assertion(!feedback.hidden && feedback.textContent.length>20,
   "Demo workout button did not explain that it cannot record");
 result.push("synthetic UI action gives honest feedback");
 const hex=document.getElementById("selected-hex-input");
 hex.value="#broken";document.getElementById("apply-hex").click();
 assertion(hex.getAttribute("aria-invalid")==="true" &&
   !document.getElementById("hex-error").hidden,
   "Invalid HEX input has no visible recovery guidance");
 hex.value="#375A83";document.getElementById("apply-hex").click();
 assertion(!hex.hasAttribute("aria-invalid") &&
   studio.getState().roles.action==="#375A83",
   "Corrected HEX value was not accepted / error not cleared");
 document.getElementById("undo-btn").click();
 assertion(studio.getState().roles.action!=="#375A83",
   "Undo did not restore the previous color choice");
 result.push("inline HEX error, recovery and actual undo");
 const tabs=document.querySelector(".preview-switch");
 document.getElementById("tab-dashboard").focus();
 tabs.dispatchEvent(new KeyboardEvent("keydown",{key:"ArrowRight",bubbles:true}));
 assertion(document.getElementById("tab-components").getAttribute("aria-selected")==="true",
   "Arrow navigation through preview tabs failed");
 document.getElementById("tab-dashboard").click();
 result.push("keyboard-accessible preview tab navigation");
 return {checks:result,passed:result.length,generatedCases:240,
  initialHue, currentContrast:studio.getState().audit.passes,
  tokenCount:document.querySelectorAll("#token-list .token-item").length};
})()"""

MOTION_SCRIPT = r"""(async () => {
 const check=(value,message)=>{if(!value)throw new Error(message)};
 const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
 const results=[];
 check(!matchMedia("(prefers-reduced-motion: reduce)").matches,
   "Motion test requires the default animation preference");
 const track=document.querySelector(".preview-switch");
 const before=document.getElementById("tab-dashboard");
 const oldLeft=Number.parseFloat(getComputedStyle(track,"::before").left);
 check(Math.abs(oldLeft-before.offsetLeft)<=1,"Tab indicator not aligned initially");
 document.getElementById("tab-gradient").click();
 const active=document.getElementById("gradient-view");
 const panelAnimation=active.getAnimations().find(a=>
   a.effect && a.effect.getTiming().duration>=250);
 check(panelAnimation && panelAnimation.playState==="running",
   "Tab switch should run a spatial WAAPI entrance animation");
 check(document.getElementById("live-preview").getAnimations().some(a=>
   a.effect && a.effect.getTiming().duration>=380),
   "Switching panel heights should animate rather than jump");
 check(document.getElementById("dashboard-view").hidden,
   "Old tab panel must be hidden during new panel entrance");
 await wait(90);
 const newLeft=Number.parseFloat(getComputedStyle(track,"::before").left);
 check(newLeft>oldLeft,"Tab indicator did not slide");
 await wait(310);
 check(!active.hidden && document.getElementById("tab-gradient").getAttribute("aria-selected")==="true",
   "Tab animation did not settle on correct content");
 document.getElementById("tab-components").click();
 document.getElementById("tab-dashboard").click();
 check(!document.getElementById("dashboard-view").hidden &&
   document.getElementById("components-view").hidden,
   "Rapid tab switching left a stale panel visible");
 results.push("tab sliding indicator and cancelable 300ms panel entrance");
 await wait(340);

 const details=document.getElementById("advanced-controls");
 const summary=details.querySelector("summary");
 check(!details.open,"Advanced controls should start collapsed on mobile");
 summary.click();
 check(details.open && details.querySelector(".advanced-inner").getAnimations().length>0,
   "Accordion did not animate open");
 summary.click();
 summary.click();
 await wait(390);
 check(details.open,"Rapid accordion toggles left the content collapsed");
 summary.click();
 check(details.open && details.querySelector(".advanced-inner").getAnimations().length>0,
   "Accordion closed without a meaningful exit transition");
 await wait(390);
 check(!details.open,"Accordion failed to close after exit animation");
 results.push("mobile advanced-controls 340ms enter/exit");

 const chip=document.querySelector("#preset-strip>span");
 const sameChip=chip;
 const previousChip=getComputedStyle(chip).backgroundColor;
 const select=document.getElementById("preset-select");
 select.value="sage-blush";select.dispatchEvent(new Event("change",{bubbles:true}));
 check(chip===document.querySelector("#preset-strip>span"),
   "Swatch rerender replaced nodes and defeated CSS color interpolation");
 await wait(90);
 const halfway=getComputedStyle(chip).backgroundColor;
 const finalChip=chip.style.backgroundColor;
 check(previousChip!==finalChip && halfway!==previousChip && halfway!==finalChip,
   "Preset swatch color jumped instead of transitioning");
 const hero=document.getElementById("hero-gradient");
 check(hero.style.getPropertyValue("--studio-gradient-a").startsWith("#"),
   "Typed gradient color interpolation not configured");
 results.push("live palette CSS color interpolation and stable token nodes");
 await wait(400);
 const endChip=getComputedStyle(chip).backgroundColor;
 check(halfway!==endChip,"Preset swatch failed to interpolate to its final color");
 document.getElementById("tab-gradient").click();
 await wait(400);
 const initialGradient=getComputedStyle(hero).getPropertyValue("--studio-gradient-a").trim();
 select.value="lavender-apricot";
 select.dispatchEvent(new Event("change",{bubbles:true}));
 await wait(110);
 const midGradient=getComputedStyle(hero).getPropertyValue("--studio-gradient-a").trim();
 await wait(450);
 const finalGradient=getComputedStyle(hero).getPropertyValue("--studio-gradient-a").trim();
 check(initialGradient!==finalGradient && initialGradient!==midGradient &&
   midGradient!==finalGradient,
   "Gradient stops jumped instead of interpolating while the gradient panel is visible");
 results.push("typed CSS color stops visibly morph on palette change");
 document.getElementById("tab-dashboard").click();
 await wait(410);
 const bar=document.querySelector(".chart-bars .bar-cell>i");
 const first=bar.getBoundingClientRect().height;
 const period=document.getElementById("chart-period-select");
 period.value="previous";period.dispatchEvent(new Event("change",{bubbles:true}));
 await wait(90);
 const intermediate=bar.getBoundingClientRect().height;
 await wait(600);
 const target=bar.getBoundingClientRect().height;
 check(first>target+8 && intermediate<first-0.2 && intermediate>target+0.2,
   "Chart bar did not morph continuously between period values");
 results.push("540ms chart bar proportional height morph");
 return {checks:results,passed:results.length,bar:{first,intermediate,target},
   preset:{previousChip,halfway,finalChip}};
})()"""

REDUCED_MOTION_SCRIPT = r"""(() => {
 const check=(value,message)=>{if(!value)throw new Error(message)};
 check(matchMedia("(prefers-reduced-motion: reduce)").matches,
   "Reduced-motion browser emulation was not enabled");
 const tab=document.getElementById("tab-dashboard");
 tab.click();
 check(!document.getElementById("dashboard-view").hidden &&
   document.getElementById("dashboard-view").getAnimations().length===0,
   "Reduced-motion tab switch still produced animation");
 const bar=document.querySelector(".chart-bars .bar-cell>i");
 check(getComputedStyle(bar).transitionDuration.split(",").every(t=>parseFloat(t)===0),
   "Bar transition is not disabled in reduced-motion");
 const details=document.getElementById("advanced-controls");
 const summary=details.querySelector("summary");
 details.open=false;
 summary.click();
 check(details.open && details.querySelector(".advanced-inner").getAnimations().length===0,
   "Reduced-motion accordion should open instantly");
 check(getComputedStyle(document.querySelector(".ux-step")).animationName==="none",
   "Reduced-motion still has decorative entry animation");
 return {reduced:true,tabImmediate:true,chartInstant:true,accordionInstant:true};
})()"""


def run(out, file_mode=False):
    if not CHROME.is_file():
        raise FileNotFoundError("Google Chrome is not installed")
    out.mkdir(parents=True, exist_ok=True)
    server=ThreadingHTTPServer(("127.0.0.1",0),
        functools.partial(QuietHandler,directory=str(HERE)))
    thread=threading.Thread(target=server.serve_forever,daemon=True)
    thread.start()
    try:
        with tempfile.TemporaryDirectory(prefix="aco-color-studio-") as tmp:
            profile=Path(tmp)/"profile"
            chrome=subprocess.Popen([
                str(CHROME),"--headless=new","--no-first-run","--no-default-browser-check",
                "--disable-gpu","--remote-debugging-port=0",
                "--remote-allow-origins=http://localhost",
                "--user-data-dir="+str(profile),"about:blank"
            ],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            try:
                portfile=profile/"DevToolsActivePort"
                for _ in range(110):
                    if portfile.is_file():break
                    if chrome.poll() is not None:
                        raise RuntimeError("Chrome exited before DevTools startup")
                    time.sleep(.1)
                else:raise TimeoutError("Chrome startup timeout")
                port,route=portfile.read_text().splitlines()[:2]
                cdp=CDP(port,route)
                try:
                    tab=cdp.send("Target.createTarget",{"url":"about:blank"})["targetId"]
                    session=cdp.send("Target.attachToTarget",
                        {"targetId":tab,"flatten":True})["sessionId"]
                    cdp.send("Page.enable",session=session)
                    cdp.send("Runtime.enable",session=session)
                    cdp.send("Page.addScriptToEvaluateOnNewDocument",{
                        "source":"window.__studioErrors=[];window.addEventListener('error',"
                        "(e)=>window.__studioErrors.push(e.message));"
                    },session)
                    page=(HERE/"index.html").as_uri() if file_mode else (
                        f"http://127.0.0.1:{server.server_port}/index.html")
                    cdp.send("Page.navigate",{"url":page},session)
                    time.sleep(1.5)

                    def js(expression):
                        response=cdp.send("Runtime.evaluate",{
                            "expression":expression,"returnByValue":True,
                            "awaitPromise":True
                        },session)
                        if response.get("exceptionDetails"):
                            exception=response["exceptionDetails"]
                            raise RuntimeError("JS "+str(exception.get("text"))+
                                " "+str(exception.get("exception",{}).get("description",""))[:1200])
                        return response.get("result",{}).get("value",{})

                    tests=js(SCRIPT)
                    print("INTERACTION_TESTS_PASS",tests["passed"],
                          "GENERATED_CASES",tests["generatedCases"],flush=True)
                    wheel=js("""(() => {
                      const element=document.getElementById("wheel");
                      element.scrollIntoView({block:"center",behavior:"instant"});
                      const rect=element.getBoundingClientRect();
                      return {cx:rect.left+rect.width/2,cy:rect.top+rect.height/2,
                        radius:rect.width/2-17,windowHeight:innerHeight,
                        element:document.elementFromPoint(rect.left+rect.width-17,
                            rect.top+rect.height/2)?.id||"unnamed"};
                    })()""")
                    for kind,x,y in [
                        ("mousePressed",wheel["cx"]+wheel["radius"],wheel["cy"]),
                        ("mouseMoved",wheel["cx"]-wheel["radius"],wheel["cy"]),
                        ("mouseReleased",wheel["cx"]-wheel["radius"],wheel["cy"]),
                    ]:
                        cdp.send("Input.dispatchMouseEvent",{
                            "type":kind,"x":x,"y":y,
                            "button":"left","buttons":0 if kind=="mouseReleased" else 1,
                            "clickCount":1
                        },session)
                    real_hue=js("ColorStudio.getState().settings.hue")
                    if not 80 <= real_hue <= 100:
                        raise AssertionError("Real pointer drag failed to update the color wheel: "+
                            str(real_hue)+"; geometry="+str(wheel))
                    tests["checks"].append("real mouse drag on hue wheel")
                    tests["passed"]+=1
                    tests["dragHue"]=real_hue
                    print("DRAG_WHEEL_PASS",round(real_hue),flush=True)
                    js("localStorage.removeItem('aco-color-studio-v1')")
                    cdp.send("Browser.setDownloadBehavior",{
                        "behavior":"allow","downloadPath":str(out)
                    })
                    js("""(() => {
                      document.getElementById("export-json-btn").click();
                      return document.getElementById("toast").textContent;
                    })()""")
                    exported=out/"chroma-lavender-apricot-light.json"
                    for _ in range(30):
                        if exported.is_file() and exported.stat().st_size>200:
                            break
                        time.sleep(.1)
                    else:
                        raise AssertionError("Export JSON did not produce a downloadable file")
                    exported_data=json.loads(exported.read_text())
                    if exported_data.get("audit",{}).get("passes")!=18 or len(
                            exported_data.get("roles",{}))!=21:
                        raise AssertionError("Downloaded color-system JSON is incomplete")
                    tests["checks"].append("real JSON export/download with 21 tokens")
                    tests["passed"]+=1
                    print("JSON_EXPORT_PASS",exported.stat().st_size,"bytes",flush=True)
                    browser=[]
                    for width,height,mobile in [
                        (1440,950,False),(390,844,True),(320,780,True)
                    ]:
                        cdp.send("Emulation.setDeviceMetricsOverride",{
                            "width":width,"height":height,"deviceScaleFactor":1,
                            "mobile":mobile
                        },session)
                        cdp.send("Page.navigate",{"url":page},session)
                        time.sleep(1)
                        measurements=js("""({
                          width:innerWidth,scrollWidth:document.documentElement.scrollWidth,
                          height:document.documentElement.scrollHeight,
                          cards:document.querySelectorAll(".stat-card").length,
                          roles:document.querySelectorAll("#token-list .token-item").length,
                          passes:ColorStudio.getState().audit.passes,
                          title:document.title,
                          errors:window.__studioErrors||[],
                          chartHeight:document.querySelector(".chart-bars .bar-running").getBoundingClientRect().height,
                          advancedOpen:document.getElementById("advanced-controls").open,
                          paletteTop:document.getElementById("palette-start").getBoundingClientRect().top,
                          previewTop:document.getElementById("preview-panel").getBoundingClientRect().top,
                          selectors:[...document.querySelectorAll(".ui-chevron")].map(x=>({
                            centerY:x.getBoundingClientRect().top+x.getBoundingClientRect().height/2,
                            controlCenterY:x.parentElement.querySelector("select").getBoundingClientRect().top+
                              x.parentElement.querySelector("select").getBoundingClientRect().height/2
                          }))
                        })""")
                        if measurements["scrollWidth"]>measurements["width"]+1:
                            raise AssertionError("Horizontal overflow at "+str(width))
                        if measurements["roles"]!=21 or measurements["passes"]!=18:
                            raise AssertionError("Palette UI not initialized at "+str(width))
                        if measurements["errors"]:
                            raise AssertionError("Browser JS errors "+str(measurements["errors"]))
                        if measurements["chartHeight"]<20:
                            raise AssertionError("Visible chart bars missing at "+str(width))
                        if any(abs(x["centerY"]-x["controlCenterY"])>1
                               for x in measurements["selectors"]):
                            raise AssertionError("Chevron center is misaligned at "+str(width))
                        if width<=390 and (measurements["advancedOpen"] or
                                measurements["paletteTop"]>=measurements["previewTop"]):
                            raise AssertionError("Mobile progressive disclosure / step order failed")
                        capture=cdp.send("Page.captureScreenshot",{
                            "format":"png","captureBeyondViewport":True
                        },session)
                        png=base64.b64decode(capture["data"])
                        path=out/("color-studio-"+str(width)+".png")
                        path.write_bytes(png)
                        browser.append(measurements)
                        print("SCREENSHOT_PASS",width,
                              len(png),"bytes",measurements["height"],"px high",flush=True)
                    cdp.send("Emulation.setDeviceMetricsOverride",{
                        "width":390,"height":844,"deviceScaleFactor":1,"mobile":True
                    },session)
                    cdp.send("Page.navigate",{"url":page},session)
                    time.sleep(1)
                    motion_results=js(MOTION_SCRIPT)
                    print("MOTION_TRANSITIONS_PASS",motion_results["passed"],flush=True)
                    js("document.getElementById('tab-gradient').click()")
                    time.sleep(.12)
                    capture=cdp.send("Page.captureScreenshot",{
                        "format":"png","captureBeyondViewport":True
                    },session)
                    (out/"tab-transition-mid-390.png").write_bytes(
                        base64.b64decode(capture["data"]))
                    time.sleep(.4)
                    cdp.send("Emulation.setEmulatedMedia",{
                        "media":"screen","features":[
                            {"name":"prefers-reduced-motion","value":"reduce"}
                        ]
                    },session)
                    reduced_results=js(REDUCED_MOTION_SCRIPT)
                    print("REDUCED_MOTION_PASS",flush=True)
                    cdp.send("Emulation.setEmulatedMedia",{
                        "media":"screen","features":[]
                    },session)
                    with tempfile.TemporaryDirectory(prefix="aco-studio-missing-js-") as broken:
                        fallback=Path(broken)
                        shutil.copy2(HERE/"index.html",fallback/"index.html")
                        shutil.copy2(HERE/"studio.css",fallback/"studio.css")
                        cdp.send("Emulation.setDeviceMetricsOverride",{
                            "width":390,"height":844,"deviceScaleFactor":1,"mobile":True
                        },session)
                        cdp.send("Page.navigate",{
                            "url":(fallback/"index.html").as_uri()
                        },session)
                        time.sleep(.8)
                        missing_assets=js("""({
                          errorVisible:!document.getElementById("boot-error").hidden,
                          message:document.getElementById("boot-error-detail").textContent.trim(),
                          pageVisible:document.querySelector("h1")?.textContent.trim(),
                          shellInert:document.querySelector(".app-shell").inert,
                          documentWidth:document.documentElement.scrollWidth,
                          viewport:innerWidth
                        })""")
                        if (not missing_assets["errorVisible"] or
                                len(missing_assets["message"])<30 or
                                len(missing_assets["pageVisible"])<12 or
                                not missing_assets["shellInert"] or
                                missing_assets["documentWidth"]>390):
                            raise AssertionError("Missing-JS recovery is blank or inaccessible: "+
                                                 str(missing_assets))
                        capture=cdp.send("Page.captureScreenshot",{
                            "format":"png","captureBeyondViewport":True
                        },session)
                        (out/"startup-error-390.png").write_bytes(
                            base64.b64decode(capture["data"]))
                        print("BOOTSTRAP_FAILURE_RECOVERY_PASS",flush=True)
                        shutil.copy2(HERE/"color-engine.js",fallback/"color-engine.js")
                        shutil.copy2(HERE/"studio.js",fallback/"studio.js")
                        (fallback/"presets.js").write_text(
                            "globalThis.ColorStudioPresets = [];\n")
                        cdp.send("Page.navigate",{
                            "url":(fallback/"index.html").as_uri()
                        },session)
                        time.sleep(.8)
                        empty_palette=js("""({
                          errorVisible:!document.getElementById("boot-error").hidden,
                          message:document.getElementById("boot-error-detail").textContent.trim(),
                          shellInert:document.querySelector(".app-shell").inert
                        })""")
                        if (not empty_palette["errorVisible"] or
                                not empty_palette["shellInert"] or
                                len(empty_palette["message"]) < 30):
                            raise AssertionError("No-presets empty state was not recoverable: "+
                                                 str(empty_palette))
                        capture=cdp.send("Page.captureScreenshot",{
                            "format":"png","captureBeyondViewport":True
                        },session)
                        (out/"empty-palette-390.png").write_bytes(
                            base64.b64decode(capture["data"]))
                        print("EMPTY_PALETTE_RECOVERY_PASS",flush=True)
                    (out/"smoke-report.json").write_text(json.dumps({
                        "interactive":tests,"screens":browser,
                        "motion":motion_results,"reducedMotion":reduced_results,
                        "missingJsRecovery":missing_assets,
                        "emptyPaletteRecovery":empty_palette,
                        "method":"Chrome DevTools; one isolated browser; "+
                            ("local file URL" if file_mode else "local HTTP")+
                            "; no external assets"
                    },indent=2)+"\n")
                    try:cdp.send("Browser.close")
                    except (EOFError,OSError):pass
                finally:cdp.close()
            finally:
                if chrome.poll() is None:
                    chrome.terminate()
                    try:chrome.wait(timeout=6)
                    except subprocess.TimeoutExpired:chrome.kill()
    finally:
        server.shutdown();server.server_close()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=ROOT/"tasks/2026-12-10-color-studio-smoke")
    parser.add_argument("--file-url",action="store_true",
                        help="Open index.html directly via file://, without using the local HTTP endpoint")
    args=parser.parse_args()
    run(args.out.resolve(),file_mode=args.file_url)
