(function(){
  "use strict";
  var args=new URLSearchParams(location.search);
  var reduced=matchMedia("(prefers-reduced-motion: reduce)").matches;
  var qa=args.get("qa")==="1", capture=args.get("capture"), pct=Number(args.get("progress")||.5);
  var shape=document.getElementById("shape"),title=document.getElementById("title"),
      grid=document.getElementById("grid"),card=document.getElementById("shared-card"),
      toggle=document.getElementById("toggle"),status=document.getElementById("status"),
      scrollBall=document.getElementById("scroll-ball"),report=document.getElementById("report");
  var intro=null,flipping=null,scroll=null;

  function value(el,prop){return Number(gsap.getProperty(el,prop));}
  function pause(t){return new Promise(function(resolve){setTimeout(resolve,t);});}
  function flip(open){
    if(flipping){flipping.kill();flipping=null;}
    var state=reduced?null:Flip.getState(card,{props:"borderRadius,backgroundColor"});
    grid.classList.toggle("detail",open);
    toggle.setAttribute("aria-pressed",String(open));
    toggle.textContent=open?"Close card detail":"Open card detail";
    if(reduced){status.textContent="Reduced motion: instant navigation";return null;}
    flipping=Flip.from(state,{duration:.58,ease:"power2.inOut",scale:false,
      onComplete:function(){status.textContent=open?"Detail open":"Overview restored";}});
    return flipping;
  }
  function renderReport(object){
    report.textContent=JSON.stringify(object,null,2);
    report.dataset.status=object.status;
    document.getElementById("flag").textContent=(object.status||"RUN")+" / CHROME";
    document.body.dataset.qa=object.status;
  }
  function check(arr,name,pass,info){arr.push({name:name,pass:!!pass,info:info});}
  if(!window.gsap || !window.Flip || !window.ScrollTrigger){
    renderReport({status:"FAIL",reason:"Animation libraries missing"});return;
  }
  gsap.registerPlugin(Flip,ScrollTrigger);
  if(reduced){
    gsap.set([shape,title,"#kicker","#description","#grid .card"],{clearProps:"transform,opacity"});
    status.textContent="Reduced Motion on — spatial animation skipped";
  }else{
    intro=gsap.timeline({paused:true,defaults:{ease:"power2.out"}});
    intro.fromTo(shape,{x:-145,autoAlpha:0},{x:0,autoAlpha:1,duration:.65},0);
    intro.fromTo(title,{y:48,autoAlpha:0},{y:0,autoAlpha:1,duration:.6},.06);
    intro.fromTo(["#kicker","#description"],{y:22,autoAlpha:0},
                 {y:0,autoAlpha:1,duration:.48,stagger:.1},.15);
    intro.fromTo("#grid .card",{y:40,autoAlpha:0},
                 {y:0,autoAlpha:1,duration:.46,stagger:.08},.23);
    if(!qa && !capture)intro.play(0);
    scroll=ScrollTrigger.create({
      trigger:"#story",start:"top 90%",end:"bottom 90%",scrub:true,
      onUpdate:function(self){
        gsap.set(scrollBall,{x:125*self.progress,rotation:25*self.progress});
        document.getElementById("scroll-percent").textContent=
          Math.round(self.progress*100)+"% scroll progress";
      }});
  }
  document.getElementById("replay").onclick=function(){
    if(reduced){status.textContent="Reduced Motion: no entrance movement";return;}
    intro.restart(0);status.textContent="Sequence replayed";
  };
  toggle.onclick=function(){flip(!grid.classList.contains("detail"));};
  document.getElementById("reverse").onclick=function(){
    if(flipping&&!reduced)flipping.reverse();else flip(!grid.classList.contains("detail"));
    status.textContent="Interrupted / reversed";
  };
  window.motionLab={gsapVersion:gsap.version,reducedMotion:reduced,intro:intro,flip:flip,scroll:scroll};
  async function runTests(){
    var tests=[],data={status:"RUNNING",engine:"GSAP + Flip + ScrollTrigger",
      gsap:gsap.version,reduced:reduced,tests:tests};
    try{
      check(tests,"plugins-available",
        typeof Flip.getState==="function"&&typeof ScrollTrigger.create==="function",gsap.version);
      if(!reduced){
        var samples=[];
        [0,.25,.5,.75,1].forEach(function(p){
          intro.progress(p).pause();
          samples.push({p:p,x:value(shape,"x"),alpha:value(shape,"opacity"),y:value(title,"y")});
        });
        data.keyframes=samples;
        check(tests,"5-real-dom-progress-checkpoints",
          samples[0].x< -120&&Math.abs(samples[4].x)<1&&
          samples.every(function(x,i){return i===0||x.x>=samples[i-1].x-.1;}),samples);
        var frames=0,active=true;
        function frame(){if(active){frames++;requestAnimationFrame(frame);}}
        requestAnimationFrame(frame);
        intro.restart(0);
        await pause(130);var start=value(shape,"x");
        await pause(180);var middle=value(shape,"x");
        await pause(470);var end=value(shape,"x");
        active=false;
        data.livePlayback={frames:frames,xAt130ms:start,xAt310ms:middle,xAt780ms:end};
        check(tests,"live-requestAnimationFrame-playback",
          frames>=4&&start<middle&&middle<=end+1&&Math.abs(end)<1,data.livePlayback);
        intro.progress(1).pause();
        var rectBefore=card.getBoundingClientRect();
        var open=flip(true);open.progress(.5).pause();
        var rectMid=card.getBoundingClientRect();
        open.progress(1).pause();
        var rectOpen=card.getBoundingClientRect();
        data.flipGeometry={before:{w:rectBefore.width,h:rectBefore.height},
          middle:{w:rectMid.width,h:rectMid.height},open:{w:rectOpen.width,h:rectOpen.height}};
        // Desktop spans the row; compact/mobile uses a taller single-column card.
        var layoutExpanded=(rectOpen.width>rectBefore.width+80)||
                           (rectOpen.height>rectBefore.height+45);
        check(tests,"flip-shared-element-transition",
          layoutExpanded&&toggle.getAttribute("aria-pressed")==="true",
          data.flipGeometry);
        var close=flip(false);close.progress(1).pause();
        var recovered=card.getBoundingClientRect();
        data.flipRestored={w:recovered.width,h:recovered.height,
          transform:getComputedStyle(card).transform};
        check(tests,"flip-reversible",
          !grid.classList.contains("detail")&&toggle.getAttribute("aria-pressed")==="false"&&
          Math.abs(recovered.width-rectBefore.width)<3&&
          Math.abs(recovered.height-rectBefore.height)<3,
          data.flipRestored);
        var interrupted=flip(true);interrupted.progress(.32).pause();
        var reversed=flip(false);reversed.progress(1).pause();
        check(tests,"interrupt-close-recovery",
          !grid.classList.contains("detail")&&toggle.getAttribute("aria-pressed")==="false",
          {active:gsap.isTweening(card),aria:toggle.getAttribute("aria-pressed")});
        // Trigger the actual DOM button listeners, not only the programmatic API.
        toggle.click();
        if(flipping)flipping.progress(1).pause();
        var clickedOpen=toggle.getAttribute("aria-pressed")==="true";
        toggle.click();
        if(flipping)flipping.progress(1).pause();
        check(tests,"real-user-button-event-state",
          clickedOpen&&toggle.getAttribute("aria-pressed")==="false"&&
          !grid.classList.contains("detail"),
          {opened:clickedOpen,restored:!grid.classList.contains("detail")});
        document.getElementById("replay").click();
        var replayStarted=intro.progress()<.12;
        intro.progress(1).pause();
        check(tests,"real-replay-button-event",replayStarted,{started:replayStarted});
        scroll.refresh();
        window.scrollTo(0,Math.round(scroll.start+(scroll.end-scroll.start)*.53));
        ScrollTrigger.update();
        await pause(65);
        data.scroll={start:scroll.start,end:scroll.end,scrollY:window.scrollY,progress:scroll.progress};
        check(tests,"actual-native-scrolltrigger-progress",
          scroll.progress>.33&&scroll.progress<.75,data.scroll);
        var docMax=Math.max(0,document.documentElement.scrollHeight-window.innerHeight);
        window.scrollTo(0,docMax);ScrollTrigger.update();
        await pause(65);
        data.scrollEnd={scrollY:window.scrollY,max:docMax,
          progress:scroll.progress,label:document.getElementById("scroll-percent").textContent};
        check(tests,"scroll-completes-at-page-end",
          docMax>0&&Math.abs(window.scrollY-docMax)<2&&scroll.progress>=.99&&
          data.scrollEnd.label.indexOf("100%")===0,data.scrollEnd);
        window.scrollTo(0,0);ScrollTrigger.update();
      }else{
        check(tests,"reduced-motion-skips-animation",
          intro===null&&scroll===null&&Math.abs(value(shape,"x"))<.1,
          {intro:intro,scroll:scroll});
        toggle.click();var opened=grid.classList.contains("detail");
        toggle.click();
        check(tests,"reduced-motion-click-handler",opened&&!grid.classList.contains("detail"),
          {opened:opened,restored:!grid.classList.contains("detail")});
        check(tests,"reduced-motion-preserves-route-state",
          !grid.classList.contains("detail")&&toggle.getAttribute("aria-pressed")==="false",
          {aria:toggle.getAttribute("aria-pressed")});
      }
      data.width=window.innerWidth;
      data.documentWidth=document.documentElement.scrollWidth;
      check(tests,"no-responsive-horizontal-overflow",data.documentWidth<=data.width+1,
        {viewport:data.width,documentWidth:data.documentWidth});
      data.status=tests.every(function(x){return x.pass;})?"PASS":"FAIL";
    }catch(error){
      data.status="FAIL";data.error=String(error.stack||error);
    }
    renderReport(data);
  }
  if(qa)runTests();
  else if(capture){
    if(intro)intro.progress(Math.max(0,Math.min(1,pct))).pause();
    if(capture==="detail"){var t=flip(true);if(t)t.progress(pct).pause();}
    renderReport({status:"CAPTURE",scene:capture,progress:pct,
      x:value(shape,"x"),heroY:value(title,"y"),reduced:reduced,gsap:gsap.version});
  }
})();
