# GONZY FORTRESS website

Website of Samuel Kofi Frimpong (Prestea, Ghana). Plain HTML, CSS and JavaScript with no build step.

| File | Page |
|---|---|
| `index.html` | **Home: personal website (opens first)** |
| `portfolio.html` | GONZY FORTRESS business and portfolio |
| `blog.html` | Blog, with admin panel |
| `posts.json` | Blog articles (edited by the admin panel) |
| `assets/` | CV (`Samuel_K_Frimpong_CV.pdf`) and blog cover images |

All links between the pages open in the same tab.

## Publish on GitHub Pages
1. Create a public repository, for example `gonzy-fortress`, without a README, .gitignore or licence.
2. Upload every file and folder from this project, including `.nojekyll`, `posts.json` and `assets`.
3. Open **Settings > Pages**, set Source to *Deploy from a branch*, choose **main** and **/ (root)**, then Save.
4. The site opens at `https://YOUR-USERNAME.github.io/gonzy-fortress/`.

## Blog admin panel (add, edit and delete articles)
1. Open `blog.html` and click **Admin** in the footer (or visit `blog.html#admin`).
2. Create a GitHub token: **Settings > Developer settings > Personal access tokens > Fine-grained tokens > Generate new token**. Set *Repository access* to **Only select repositories** and pick this repository. Under *Repository permissions* set **Contents** to **Read and write**. Set an expiry of 90 days.
3. Enter your GitHub username, the repository name, the branch (`main`) and paste the token, then press Connect.
4. Write the article and press Publish. The panel saves `posts.json` and cover images to the repository. GitHub Pages shows the change after about a minute.

Security notes: the token is stored only in the browser you connect from. Use it only on your own devices, press Disconnect when finished on a shared device, and never put the token in the repository. Visitors cannot change anything without a valid token.

## Editing other content
Contact details, stats, testimonials, services and projects are in the data block at the top of the script in `index.html` and `portfolio.html`. Testimonials and stats are samples until replaced with real ones.
