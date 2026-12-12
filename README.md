# GONZY FORTRESS website

Website of Samuel Kofi Frimpong (Prestea, Ghana). Plain HTML, CSS and JavaScript with no build step.

| File | Page |
|---|---|
| `index.html` | **Home: personal website (opens first)** |
| `portfolio.html` | GONZY FORTRESS business and portfolio |
| `blog.html` | Blog, with admin panel |
| `posts.json` | Blog articles (edited by the admin panel) |
| `assets/` | CV (`Samuel_K_Frimpong_CV.pdf`), blog cover images and the GONZY FORTRESS favicon |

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

Security notes: the fine-grained GitHub token is stored in browser local storage on the device you connect from. Use a token scoped to this repository with only Contents read/write permission and a short expiry. Disconnect on shared devices and revoke the token if it may have been exposed. For stronger protection, replace the static admin panel with a server-side authenticated publishing flow.

The portfolio enquiry form prepares a message in WhatsApp; visitors must review and send it there. Enquiries are not stored by this static website.

## Editing other content
Contact details, services and projects are in the data block at the top of the script in `index.html` and `portfolio.html`. Keep project status and service availability accurate; add testimonials or performance figures only when they are verified and approved for publication.
