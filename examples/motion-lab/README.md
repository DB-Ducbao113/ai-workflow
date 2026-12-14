# Motion Lab — HTML design and browser screenshots

An interactive HTML/CSS/JavaScript demonstration of the motion and transition skills available in the AI Workflow Web pack. This is a reference page for motion verification, not a complete product UI.

## Open the HTML

Open [index.html](index.html) from this folder after cloning or downloading the repository. The three GSAP JavaScript files under [vendor/](vendor/) are included so the demo can run without a CDN. To execute the page's instrumented browser checks, append `?qa=1` to its URL.

Buttons demonstrate timeline replay, a reversible shared-element card layout and interruption. Scrolling operates a ScrollTrigger-controlled element, and the page responds to the operating system's reduced-motion setting.

## Screenshots captured in Chrome

### Desktop design

![Desktop: hero, controls and card layout](screenshots/timeline-100.png)

### Mobile design

<img src="screenshots/mobile-after-tests.png" width="390" alt="Mobile: stacked motion cards and controls" />

### Card expansion during a Flip transition

![Transition at 50 percent progress](screenshots/flip-mid-transition.png)

### Scroll and timeline checkpoints

![Desktop scroll checkpoints](screenshots/desktop-scroll-contact.png)

![Mobile scroll checkpoints](screenshots/mobile-scroll-contact.png)

![Timeline checkpoints](screenshots/timeline-contact.png)

The [screenshots/](screenshots/) folder also contains individual images at 0%, 25%, 50%, 75%, and 100% for the timeline and for desktop/mobile scroll. These were captured from Chrome during the local QA run, before the demo's header/footer publication wording was updated.

## Verified scope and dependencies

The local run used GSAP 3.15.1 with Flip and ScrollTrigger. It passed desktop and 500px mobile browser checks for timeline playback, card expansion/reversal, button interactions, document scrolling (including 100% progress at the page end) and reduced-motion behavior. Separate-agent visual review could not be completed in that run, and this example does not imply Safari/Firefox or production integration verification.

The bundled GSAP runtime is subject to the [GreenSock Standard License](https://gsap.com/standard-license/), which is distinct from the MIT-licensed agent skill documents. Copyright/license headers are retained in the minified JavaScript files. The skills themselves are distributed separately from this executable example.

GitHub renders this page's source and images; cloning/downloading the folder and opening `index.html` runs the interactions. Publishing source files does not automatically enable GitHub Pages hosting.
