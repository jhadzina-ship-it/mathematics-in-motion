"""Build the public copy of the site in a temp folder and deploy it to Cloudflare Pages.

    python tools/deploy.py            # build dist/ and deploy
    python tools/deploy.py --build    # only build the folder

Only the files a visitor needs are published: the HTML pages, assets/ and content/.
The Supabase sources, the build tools and this README stay in the repository.
Needs a one-time `npx wrangler login` on this machine.
"""
import os, shutil, subprocess, sys, pathlib, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
# Built outside the OneDrive folder, which locks files and blocks a clean rebuild.
DIST = pathlib.Path(tempfile.gettempdir()) / "mathematics-in-motion-dist"
PROJECT = "mathematics-in-motion"
ACCOUNT_ID = "0c02d48a7a450e7006595bd19ec39808"  # Kudzai's Cloudflare account (the login has more than one)

PUBLISH_DIRS = ["assets", "content"]
SKIP_FILES = {"lessons.json"}  # the editable source; the site reads the generated lessons.js


def build():
    if DIST.exists():
        shutil.rmtree(DIST, ignore_errors=True)
    DIST.mkdir(parents=True, exist_ok=True)
    for page in ROOT.glob("*.html"):
        shutil.copy2(page, DIST / page.name)
    for d in PUBLISH_DIRS:
        shutil.copytree(ROOT / d, DIST / d, ignore=shutil.ignore_patterns(*SKIP_FILES), dirs_exist_ok=True)
    # Cloudflare Pages reads these two files from the output folder.
    (DIST / "_headers").write_text(
        "/assets/*\n  Cache-Control: public, max-age=3600\n"
        "/*.html\n  Cache-Control: public, max-age=300\n",
        encoding="utf-8",
    )
    n = sum(1 for _ in DIST.rglob("*") if _.is_file())
    print(f"{DIST}: {n} files")


def deploy():
    cmd = ["npx", "--yes", "wrangler@4", "pages", "deploy", str(DIST), "--project-name", PROJECT, "--commit-dirty=true"]
    print(" ".join(cmd))
    env = dict(os.environ, CLOUDFLARE_ACCOUNT_ID=ACCOUNT_ID)
    subprocess.run(cmd, check=True, shell=(os.name == "nt"), env=env)


if __name__ == "__main__":
    build()
    if "--build" not in sys.argv:
        deploy()
