"""Render every post visual from its content spec.

usage: python3 tools/build.py [name ...]   (name "motion" renders the post 5 clip)
needs: pip install playwright && playwright install chromium; ffmpeg for the clip.
Output goes to build/out/ at 1080 x 1350. Copy a file into posts/ under its dated name.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).parent))
import cards as M  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CARDS = ROOT / "build" / "html"
OUT = ROOT / "build" / "out"
CARDS.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

SPECS = {
    # Post 1 (published), kept for brand-assets
    "p01-comeback-releasecard": lambda: M.release_card(
        "Release log, 2021–2026",
        "Seven Fedora releases. Zero posts about them. Fixing that.",
        [
            {"label": "2021", "note": "joined Red Hat, OpenShift GitOps", "lane": "side"},
            {"label": "Fedora 39", "note": "joined release engineering", "lane": "main"},
            {"label": "Fedora 40", "note": "", "lane": "main"},
            {"label": "Fedora 41", "note": "release engineering lead", "lane": "main", "focus": True},
            {"label": "Fedora 42", "note": "", "lane": "main"},
            {"label": "Fedora 43", "note": "", "lane": "main"},
            {"label": "Fedora 44", "note": "", "lane": "main"},
            {"label": "Fedora 45", "note": "latest, Go", "lane": "main"},
            {"label": "Rawhide", "note": "", "lane": "future"},
        ],
        "Senior Software Engineer since 2025. Fedora Mindshare Committee."),

    # Post 2
    "p02-branching-status": lambda: M.status_card(
        "Branch day status",
        "Branch day went from 8 hours of babysitting to 3–4 unattended.",
        [("Packages", "~23K tagged in Koji", None),
         ("Before", "one after another", None),
         ("Runtime", "~8 h, watched in `tmux`", None),
         ("Ends", "around 1 AM", None),
         ("After", "parallel, with Ansible", "strong"),
         ("Runtime", "3–4 h, unattended", "strong"),
         ("Why slow", "habit, not necessity", None),
         ("Status", "Go", "go")],
        "The bottleneck wasn't where I expected. Measuring was faster than guessing."),

    # Post 3 and blog cover release-path
    "p03-release-diagram": lambda: M.diagram_card(
        "How it works",
        "What happens between Rawhide and a Fedora release",
        [("Mass rebuild", ["every package rebuilt", "with the new toolchain"]),
         ("Branch from Rawhide", ["Fxx gets its own branch"]),
         ("Beta freeze, then Beta", []),
         ("Final freeze", ["only blocker and FE fixes land"]),
         ("Go / No-Go", ["Open blockers mean No-Go:", "slip a week, repeat"]),
         ("GA", ["signed, mirrored, announced"])],
        4),

    # Post 4
    "p04-async-status": lambda: M.status_card(
        "How the team runs",
        "Most weeks, only 3 or 4 of ~20 tickets need a meeting.",
        [("Tickets", "~20", None),
         ("Ops", "12", None),
         ("Changes", "6–7", None),
         ("Dev", "2", None),
         ("Blocked", "3–4, weekly call", "strong"),
         ("The rest", "daily write-up", None),
         ("Team", "Americas, Europe, India, Australia", None),
         ("Status", "Go", "go")],
        "Everything else is written down, not talked about. That is how a team spread across four regions "
        "ships a distribution."),

    # Post 5 and blog cover compose-phases
    "p05-compose-diagram": lambda: M.diagram_card(
        "How it works",
        "How a pile of packages becomes Fedora",
        [("Koji tag", ["the builds that are", "allowed in"]),
         ("Package set", ["Pungi reads the tag", "and the comps groups"]),
         ("Gather", ["what each edition", "actually needs"]),
         ("Repositories", ["`createrepo`: what `dnf`", "talks to"]),
         ("Installer + images", ["Lorax, Kiwi:", "ISOs, cloud, live"]),
         ("Checks + checksums", ["one compose, e.g.", "`Fedora-Rawhide-...n.0`"])],
        4),

    # Post 7 and blog cover package-journey
    "p07-journey-diagram": lambda: M.diagram_card(
        "One package's journey",
        "Built? Ready? Shipped? Three tools, three questions",
        [("dist-git", ["maintainer pushes", "the change"]),
         ("Koji: built?", ["clean buildroot,", "lands in a tag"]),
         ("Signing", ["`robosignatory` and", "`sigul`, automatically"]),
         ("Bodhi: ready?", ["updates-testing, karma,", "days in testing, gating"]),
         ("Pungi: shipped?", ["repos and images", "for the mirrors"]),
         ("Your `dnf upgrade`", ["via the mirrors"])],
        3),

    # Post 9
    "p09-human-time-status": lambda: M.status_card(
        "Mass rebuild status",
        "An 8-hour job you babysit is worse than a 5-hour one that runs alone.",
        [("Packages", "~23K, one build tag", None),
         ("Risk", "breaks at midnight", None),
         ("Hits", "QE, infra, downstream", None),
         ("Retries", "flaky failures, no human", "strong"),
         ("Dry runs", "obvious mistakes first", "strong"),
         ("Logs", "which package, and why", "strong"),
         ("Goal", "safe to go to sleep", None)],
        "Retries, dry runs and honest logs don't make the machine faster. They let the person stop watching."),

    # Post 10
    "p10-docs-status": lambda: M.status_card(
        "Documentation",
        "One old comment explaining why beat every doc we had that night.",
        [("Comment", "`# why: we changed this because...`", "strong"),
         ("Owner", "a named person, not \"the team\"", None),
         ("Write", "the why, not only the what", None),
         ("SOP", "followable at 2 AM", None),
         ("Include", "server, permissions, command", None),
         ("Review", "every release", None)],
        "Docs owned by everyone are owned by no one."),

    # Post 11
    "p11-judgment-diagram": lambda: M.diagram_card(
        "Release engineering for the AI era",
        "Automate what you can check. Own the judgment calls",
        [("A change enters", ["code, more of it", "machine-assisted"]),
         ("Review gates", ["automated, before", "the pipeline"]),
         ("Builds + logs", ["say which package", "failed, and why"]),
         ("Signing + provenance", ["what went in, who built", "it, which key signed"]),
         ("Judgment", ["too risky this late?", "slip, or ship?"]),
         ("Release", ["and how we tell", "the community"])],
        4, box_w=210),
}


def render_png(name, browser):
    html_path = CARDS / f"{name}.html"
    html_path.write_text(SPECS[name]())
    pg = browser.new_page(viewport={"width": 540, "height": 675}, device_scale_factor=2)
    pg.goto(f"file://{html_path}")
    pg.wait_for_timeout(300)
    out = OUT / f"{name}.png"
    pg.locator(".card").screenshot(path=str(out))
    pg.close()
    return out


MOTION_JS = """
window.__setup = () => {
  const steps = [...document.querySelectorAll('.card svg g.step')];
  window.__steps = steps.map(g => {
    const rect = g.querySelector('rect.box');
    const L = 2 * (Number(rect.getAttribute('width')) + Number(rect.getAttribute('height')));
    rect.style.strokeDasharray = L;
    const focus = g.dataset.focus === '1';
    const arrow = g.querySelector('g.arrow');
    let AL = 0;
    if (arrow) { const ln = arrow.querySelector('line'); AL = Number(ln.getAttribute('y2')) - Number(ln.getAttribute('y1'));
      ln.style.strokeDasharray = AL; }
    return {g, rect, L, focus, lbl: g.querySelector('text.lbl'), notes: [...g.querySelectorAll('text.note')], arrow, AL};
  });
  window.__steps.forEach(s => { if (s.focus) { s.rect.setAttribute('fill', '#f2f2f2'); s.rect.setAttribute('stroke', '#111111'); } });
  const end = document.createElement('div');
  end.innerHTML = END_HTML;
  document.querySelector('.card').appendChild(end.firstChild);
};
window.__render = (t, c) => {
  const ease = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 - Math.pow(1 - x, 3);
  const lin = x => x <= 0 ? 0 : x >= 1 ? 1 : x;
  const focusIdx = window.__steps.findIndex(s => s.focus);
  window.__steps.forEach((s, i) => {
    const order = s.focus ? window.__steps.length - 1 : (i < focusIdx ? i : i - 1);
    const t0 = c.start + order * c.step;
    const p = ease((t - t0) / 0.6);
    s.g.style.opacity = t < t0 ? 0 : 1;
    s.rect.style.strokeDashoffset = s.L * (1 - p);
    const tp = ease((t - t0 - 0.5) / 0.25);
    s.notes.forEach(n => n.style.opacity = tp);
    if (s.focus) {
      const w = lin((t - t0 - 0.6) / 0.3);
      s.rect.setAttribute('fill', w >= 1 ? '#111111' : '#f2f2f2');
      s.rect.style.fillOpacity = 1;
      const clip = s.g.querySelector('rect.wipe');
      if (clip) clip.setAttribute('width', w * Number(s.rect.getAttribute('width')));
      s.lbl.style.opacity = w >= 1 ? 1 : 0;
    } else {
      s.lbl.style.opacity = tp;
    }
    if (s.arrow) {
      const ap = ease((t - c.start - (i < focusIdx ? i : i) * c.step - 0.7) / 0.35);
      s.arrow.querySelector('line').style.strokeDashoffset = s.AL * (1 - ap);
      s.arrow.querySelector('path').style.opacity = ap > 0.95 ? 1 : 0;
    }
  });
  document.getElementById('endcard').style.opacity = ease((t - c.endAt) / 0.35);
};
"""


def render_motion(name, out_name, browser, fps=30, step=1.1, start=0.6, hold=3.5, end=2.0):
    html_path = CARDS / f"{name}.html"
    html_path.write_text(SPECS[name]())
    work = Path(tempfile.mkdtemp())
    pg = browser.new_page(viewport={"width": 540, "height": 675}, device_scale_factor=2)
    pg.goto(f"file://{html_path}")
    pg.wait_for_timeout(300)
    js = MOTION_JS.replace("END_HTML", repr(M.end_card_html()))
    pg.add_script_tag(content=js)
    pg.evaluate("window.__setup()")
    # wipe rect for the focus box: a black rect growing left to right
    pg.evaluate("""() => { const s = window.__steps.find(s => s.focus); if (!s) return;
      const r = s.rect; const w = document.createElementNS('http://www.w3.org/2000/svg','rect');
      w.setAttribute('class','wipe'); w.setAttribute('x', r.getAttribute('x')); w.setAttribute('y', r.getAttribute('y'));
      w.setAttribute('height', r.getAttribute('height')); w.setAttribute('width', 0); w.setAttribute('fill', '#111111');
      r.after(w); }""")
    n = pg.evaluate("window.__steps.length")
    end_at = start + n * step + hold
    total = end_at + end
    card = pg.locator(".card")
    frames = int(total * fps)
    for f in range(frames):
        pg.evaluate("([t,c]) => window.__render(t,c)", [f / fps, {"start": start, "step": step, "endAt": end_at}])
        card.screenshot(path=str(work / f"f{f:05d}.png"))
    pg.close()
    out = OUT / out_name
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(work / "f%05d.png"),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", str(out)], check=True)
    return out, total


if __name__ == "__main__":
    only = sys.argv[1:]
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--allow-file-access-from-files"])
        for name in SPECS:
            if only and name not in only and not (name == "p05-compose-diagram" and "motion" in only):
                continue
            if "motion" not in only or name != "p05-compose-diagram" or len(only) > 1:
                print(render_png(name, b))
        if not only or "motion" in only:
            print(render_motion("p05-compose-diagram", "p05-compose-motion.mp4", b))
        b.close()
