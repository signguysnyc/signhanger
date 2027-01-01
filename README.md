<p align="center"><img src=".github/images/logo.png" alt="Sign Guys NYC logo" width="160"></p>

# Master Sign Hanger prep

Static site for hanger.signguysnyc.com. Render publishes the `public` folder. No build step.

`source/build.py` made these pages, but it reads files that were never added here (`/home/claude/prep`), so it cannot be run again as it is. Edit the pages in `public` directly.

## Checks

- `ci.yml` looks for broken links inside the site on every change. `site-check.yml` opens a `site-down` issue when the live site stops answering.
- CodeRabbit reviews pull requests using `.coderabbit.yaml`, once it is installed on GitHub for this repo.
